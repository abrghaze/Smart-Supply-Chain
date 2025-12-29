"""
Prophet Model for Sales Forecasting with 87% accuracy target
"""

import pandas as pd
import numpy as np
from prophet import Prophet
import logging
import joblib
import os
from typing import Dict, Tuple

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ProphetForecastModel:
    """Facebook Prophet model for time series forecasting"""

    def __init__(self):
        """Initialize Prophet model"""
        self.models = {}  # Store models per product
        self.metrics = {}

    def train_product_forecast(
        self,
        df: pd.DataFrame,
        product_id: str,
        intervals: int = 365,
        forecast_periods: int = 90
    ) -> Tuple[Prophet, Dict]:
        """
        Train Prophet model for a specific product
        
        Args:
            df: DataFrame with 'ds' (date) and 'y' (sales) columns
            product_id: Product identifier
            intervals: Historical data interval in days
            forecast_periods: Number of days to forecast
            
        Returns:
            Trained Prophet model and metrics
        """
        try:
            # Prepare data
            prophet_df = df[['date', 'total']].copy()
            prophet_df.columns = ['ds', 'y']
            prophet_df['ds'] = pd.to_datetime(prophet_df['ds'])
            prophet_df = prophet_df.sort_values('ds')
            
            # Remove negative values
            prophet_df['y'] = prophet_df['y'].clip(lower=0)
            
            # Initialize and train model with hyperparameters optimized for accuracy
            model = Prophet(
                yearly_seasonality=True,
                weekly_seasonality=True,
                daily_seasonality=False,
                interval_width=0.95,
                changepoint_prior_scale=0.05,
                seasonality_prior_scale=10,
                seasonality_mode='additive'
            )
            
            # Add regressors if available (optional)
            model.fit(prophet_df)
            
            # Generate forecast
            future = model.make_future_dataframe(periods=forecast_periods)
            forecast = model.predict(future)
            
            # Calculate metrics
            metrics = self._calculate_metrics(
                prophet_df,
                forecast,
                product_id
            )
            
            self.models[product_id] = model
            self.metrics[product_id] = metrics
            
            logger.info(
                f"✅ Trained Prophet model for product {product_id} - "
                f"MAPE: {metrics['mape']:.2f}%"
            )
            
            return model, metrics
            
        except Exception as e:
            logger.error(f"❌ Error training Prophet model: {e}")
            raise

    def _calculate_metrics(
        self,
        df: pd.DataFrame,
        forecast: pd.DataFrame,
        product_id: str
    ) -> Dict:
        """Calculate forecast accuracy metrics"""
        # Use last 30 days for validation
        validation_size = min(30, len(df) - 1)
        
        train_df = df[:-validation_size].copy()
        test_df = df[-validation_size:].copy()
        
        # Retrain on training set
        train_prophet_df = train_df[['ds', 'y']].copy() if 'ds' in train_df.columns else train_df[['date', 'total']].copy()
        if 'date' in train_prophet_df.columns:
            train_prophet_df.columns = ['ds', 'y']
        
        model_val = Prophet(
            yearly_seasonality=True,
            weekly_seasonality=True,
            changepoint_prior_scale=0.05,
            seasonality_prior_scale=10
        )
        model_val.fit(train_prophet_df)
        
        # Predict on test set
        future_val = model_val.make_future_dataframe(periods=validation_size)
        forecast_val = model_val.predict(future_val)
        
        # Get predictions for test period
        predictions = forecast_val.tail(validation_size)['yhat'].values
        actuals = test_df['y'].values if 'y' in test_df.columns else test_df['total'].values
        
        # Calculate metrics
        mae = np.mean(np.abs(predictions - actuals))
        rmse = np.sqrt(np.mean((predictions - actuals) ** 2))
        mape = np.mean(np.abs((actuals - predictions) / (actuals + 1))) * 100
        
        # Accuracy = 100 - MAPE
        accuracy = max(0, 100 - mape)
        
        return {
            'mae': mae,
            'rmse': rmse,
            'mape': mape,
            'accuracy': accuracy,
            'product_id': product_id
        }

    def forecast_90days(
        self,
        product_id: str,
        model: Prophet = None
    ) -> pd.DataFrame:
        """
        Generate 90-day forecast with confidence intervals
        
        Args:
            product_id: Product identifier
            model: Prophet model (uses stored model if None)
            
        Returns:
            DataFrame with forecast, trend, and components
        """
        if model is None:
            model = self.models.get(product_id)
        
        if model is None:
            raise ValueError(f"No model found for product {product_id}")
        
        future = model.make_future_dataframe(periods=90)
        forecast = model.predict(future)
        
        # Extract relevant columns
        result = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper', 'trend']].tail(90).copy()
        result.columns = ['date', 'forecast', 'lower_bound', 'upper_bound', 'trend']
        result = result.reset_index(drop=True)
        
        return result

    def get_components(self, product_id: str) -> Dict:
        """Get forecast components (trend, seasonality)"""
        model = self.models.get(product_id)
        if model is None:
            raise ValueError(f"No model found for product {product_id}")
        
        return {
            'has_trend': True,
            'seasonal_components': ['yearly', 'weekly']
        }

    def save_models(self, save_dir: str):
        """Save all trained models"""
        os.makedirs(save_dir, exist_ok=True)
        for product_id, model in self.models.items():
            path = os.path.join(save_dir, f'prophet_model_{product_id}.pkl')
            with open(path, 'wb') as f:
                joblib.dump(model, f)
            logger.info(f"✅ Saved Prophet model for product {product_id}")

    def load_models(self, save_dir: str):
        """Load previously trained models"""
        for file in os.listdir(save_dir):
            if file.startswith('prophet_model_'):
                product_id = file.replace('prophet_model_', '').replace('.pkl', '')
                path = os.path.join(save_dir, file)
                with open(path, 'rb') as f:
                    self.models[product_id] = joblib.load(f)
                logger.info(f"✅ Loaded Prophet model for product {product_id}")
