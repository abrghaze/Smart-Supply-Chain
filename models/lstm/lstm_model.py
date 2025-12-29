"""
LSTM Model for Sales Forecasting
"""

import numpy as np
import pandas as pd
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.optimizers import Adam
from sklearn.preprocessing import MinMaxScaler
import logging
from typing import Tuple
import joblib
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LSTMForecastModel:
    """LSTM model for time series sales forecasting"""

    def __init__(self, lookback: int = 30, forecast_steps: int = 7):
        """
        Initialize LSTM model
        
        Args:
            lookback: Number of past timesteps to use
            forecast_steps: Number of days to forecast
        """
        self.lookback = lookback
        self.forecast_steps = forecast_steps
        self.model = None
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.history = None

    def build_model(self, input_shape: Tuple[int, int]) -> Sequential:
        """
        Build LSTM architecture
        
        Args:
            input_shape: (lookback, num_features)
            
        Returns:
            Compiled Keras model
        """
        self.model = Sequential([
            LSTM(units=128, return_sequences=True, input_shape=input_shape),
            Dropout(0.2),
            LSTM(units=64, return_sequences=True),
            Dropout(0.2),
            LSTM(units=32, return_sequences=False),
            Dropout(0.2),
            Dense(units=16, activation='relu'),
            Dense(units=self.forecast_steps)
        ])

        self.model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )

        logger.info(f"✅ LSTM model built with input shape {input_shape}")
        self.model.summary()
        return self.model

    def prepare_sequences(
        self,
        data: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare training sequences
        
        Args:
            data: 1D array of values to forecast
            
        Returns:
            X_train, y_train
        """
        # Normalize data
        scaled_data = self.scaler.fit_transform(data.reshape(-1, 1))
        
        X_train, y_train = [], []
        for i in range(len(scaled_data) - self.lookback - self.forecast_steps):
            X_train.append(scaled_data[i:i+self.lookback])
            y_train.append(scaled_data[i+self.lookback:i+self.lookback+self.forecast_steps].flatten())
        
        return np.array(X_train), np.array(y_train)

    def train(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        epochs: int = 50,
        batch_size: int = 32,
        validation_split: float = 0.2,
        checkpoint_path: str = None
    ):
        """
        Train the model
        
        Args:
            X_train: Training sequences
            y_train: Training targets
            epochs: Number of epochs
            batch_size: Batch size
            validation_split: Train/validation split
            checkpoint_path: Path to save best model
        """
        callbacks = []
        
        if checkpoint_path:
            from tensorflow.keras.callbacks import ModelCheckpoint
            os.makedirs(os.path.dirname(checkpoint_path), exist_ok=True)
            callbacks.append(
                ModelCheckpoint(
                    checkpoint_path,
                    monitor='val_loss',
                    save_best_only=True,
                    verbose=1
                )
            )

        self.history = self.model.fit(
            X_train, y_train,
            epochs=epochs,
            batch_size=batch_size,
            validation_split=validation_split,
            callbacks=callbacks,
            verbose=1
        )

        logger.info(f"✅ Model trained successfully")
        return self.history

    def forecast(self, last_sequence: np.ndarray) -> np.ndarray:
        """
        Generate forecast for next steps
        
        Args:
            last_sequence: Last lookback period data (lookback, features)
            
        Returns:
            Forecast values (unscaled)
        """
        if last_sequence.shape[0] != self.lookback:
            raise ValueError(f"Expected sequence length {self.lookback}, got {last_sequence.shape[0]}")
        
        # Ensure proper shape for model
        X = np.array([last_sequence])
        
        # Predict
        forecast_scaled = self.model.predict(X, verbose=0)[0]
        
        # Inverse transform to original scale
        forecast = self.scaler.inverse_transform(forecast_scaled.reshape(-1, 1)).flatten()
        
        return forecast

    def save(self, model_path: str, scaler_path: str):
        """Save model and scaler"""
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        self.model.save(model_path)
        joblib.dump(self.scaler, scaler_path)
        logger.info(f"✅ Model saved to {model_path}")

    def load(self, model_path: str, scaler_path: str):
        """Load model and scaler"""
        from tensorflow.keras.models import load_model
        self.model = load_model(model_path)
        self.scaler = joblib.load(scaler_path)
        logger.info(f"✅ Model loaded from {model_path}")
