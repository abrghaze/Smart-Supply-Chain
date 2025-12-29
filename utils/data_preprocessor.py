"""
Data Preparation Module
Handles data cleaning, preprocessing, and feature engineering for ML models
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from typing import Tuple, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataPreprocessor:
    """Preprocessing for time series forecasting"""

    def __init__(self, lookback_days: int = 30):
        self.lookback_days = lookback_days
        self.scaler = None

    def prepare_data(
        self,
        df: pd.DataFrame,
        target_col: str = "total",
        date_col: str = "date",
        group_by: str = "product_id"
    ) -> Dict[str, pd.DataFrame]:
        """
        Prepare data for LSTM and Prophet models
        
        Args:
            df: Raw sales dataframe
            target_col: Column to forecast
            date_col: Date column name
            group_by: Group by product_id or customer
            
        Returns:
            Dictionary with processed data for each product
        """
        df[date_col] = pd.to_datetime(df[date_col])
        df = df.sort_values(date_col)

        # Remove duplicates and outliers
        df = self._remove_outliers(df, target_col)
        
        # Aggregate daily sales
        daily_agg = df.groupby([date_col, group_by]).agg({
            target_col: "sum",
            "quantity": "sum"
        }).reset_index()

        processed_data = {}
        for product_id in daily_agg[group_by].unique():
            product_data = daily_agg[daily_agg[group_by] == product_id].copy()
            product_data = product_data.sort_values(date_col)
            
            # Ensure continuous timeline
            product_data = self._fill_missing_dates(product_data, date_col, target_col)
            
            # Add features
            product_data = self._add_features(product_data, target_col, date_col)
            
            processed_data[product_id] = product_data

        logger.info(f"✅ Prepared data for {len(processed_data)} products")
        return processed_data

    def _remove_outliers(self, df: pd.DataFrame, col: str, threshold: float = 3.0) -> pd.DataFrame:
        """Remove outliers using IQR method"""
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - threshold * IQR
        upper_bound = Q3 + threshold * IQR
        
        df_clean = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]
        removed = len(df) - len(df_clean)
        logger.info(f"🧹 Removed {removed} outliers")
        return df_clean

    def _fill_missing_dates(
        self,
        df: pd.DataFrame,
        date_col: str,
        target_col: str
    ) -> pd.DataFrame:
        """Fill missing dates with interpolation"""
        df = df.set_index(date_col)
        df = df.reindex(
            pd.date_range(df.index.min(), df.index.max(), freq='D'),
            fill_value=0
        )
        df[target_col] = df[target_col].interpolate(method='linear')
        return df.reset_index().rename(columns={"index": date_col})

    def _add_features(
        self,
        df: pd.DataFrame,
        target_col: str,
        date_col: str
    ) -> pd.DataFrame:
        """Add temporal and rolling features"""
        df = df.copy()
        df[date_col] = pd.to_datetime(df[date_col])
        
        # Temporal features
        df['day_of_week'] = df[date_col].dt.dayofweek
        df['month'] = df[date_col].dt.month
        df['quarter'] = df[date_col].dt.quarter
        df['day_of_year'] = df[date_col].dt.dayofyear
        
        # Rolling statistics
        df['ma_7'] = df[target_col].rolling(window=7, min_periods=1).mean()
        df['ma_14'] = df[target_col].rolling(window=14, min_periods=1).mean()
        df['ma_30'] = df[target_col].rolling(window=30, min_periods=1).mean()
        
        df['std_7'] = df[target_col].rolling(window=7, min_periods=1).std()
        df['std_30'] = df[target_col].rolling(window=30, min_periods=1).std()
        
        # Lag features
        for lag in [1, 7, 14, 30]:
            df[f'lag_{lag}'] = df[target_col].shift(lag)
        
        df = df.fillna(0)
        logger.info(f"✅ Added temporal and rolling features")
        return df

    def create_sequences(
        self,
        data: np.ndarray,
        lookback: int = 30
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create sequences for LSTM
        
        Args:
            data: 2D array with shape (time_steps, features)
            lookback: Number of previous timesteps to use as input
            
        Returns:
            X, y sequences
        """
        X, y = [], []
        for i in range(len(data) - lookback):
            X.append(data[i:(i + lookback)])
            y.append(data[i + lookback, 0])  # Predict first column
        
        return np.array(X), np.array(y)
