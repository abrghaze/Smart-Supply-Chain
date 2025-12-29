#!/usr/bin/env python3
"""
Train LSTM and Prophet models
Complete ML pipeline: data prep → training → validation → saving
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime
import logging

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from utils.odoo_connector import OdooConnector
from utils.data_preprocessor import DataPreprocessor
from models.lstm.lstm_model import LSTMForecastModel
from models.prophet.prophet_model import ProphetForecastModel

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def train_pipeline(
    days_back: int = 365,
    lookback_days: int = 30,
    forecast_days: int = 7
):
    """
    Complete ML training pipeline
    
    Args:
        days_back: Historical data to use
        lookback_days: LSTM lookback period
        forecast_days: Forecast horizon
    """
    logger.info("="*70)
    logger.info("🚀 STARTING COMPLETE ML TRAINING PIPELINE")
    logger.info("="*70)
    
    # Step 1: Extract data from Odoo
    logger.info("\n📥 STEP 1: Extracting sales data from Odoo...")
    try:
        connector = OdooConnector()
        df = connector.get_sales_data(days_back=days_back)
    except:
        logger.warning("Could not connect to Odoo, using synthetic data...")
        from scripts.extract_sales import generate_synthetic_data
        data = generate_synthetic_data(days_back)
        # Convert list to DataFrame if needed
        if isinstance(data, list):
            df = pd.DataFrame(data)
        else:
            df = data
    
    # Ensure df is a DataFrame
    if isinstance(df, list):
        df = pd.DataFrame(df)
    
    logger.info(f"✅ Extracted {len(df)} records")
    
    # Step 2: Data preprocessing
    logger.info("\n🔄 STEP 2: Preprocessing data...")
    preprocessor = DataPreprocessor(lookback_days=lookback_days)
    processed_data = preprocessor.prepare_data(
        df,
        target_col='total',
        date_col='date',
        group_by='product_id'
    )
    logger.info(f"✅ Prepared data for {len(processed_data)} products")
    
    # Step 3: Train LSTM models
    logger.info("\n🧠 STEP 3: Training LSTM models...")
    lstm_models = {}
    lstm_metrics = {}
    
    for product_id, product_df in list(processed_data.items())[:10]:  # Train first 10
        logger.info(f"   Training LSTM for product {product_id}...")
        
        try:
            # Prepare sequences
            data = product_df[['total', 'ma_7', 'ma_14', 'ma_30', 'day_of_week', 'month']].values
            X_train, y_train = preprocessor.create_sequences(data, lookback_days)
            
            if len(X_train) < 10:
                logger.warning(f"   ⚠️ Insufficient data for product {product_id}")
                continue
            
            # Build and train model
            lstm_model = LSTMForecastModel(
                lookback=lookback_days,
                forecast_steps=forecast_days
            )
            lstm_model.build_model((X_train.shape[1], X_train.shape[2]))
            
            lstm_model.train(
                X_train, y_train,
                epochs=50,
                batch_size=32,
                validation_split=0.2,
                checkpoint_path=os.path.join(
                    BASE_DIR, 'models', 'checkpoints',
                    f'lstm_product_{product_id}.h5'
                )
            )
            
            lstm_models[product_id] = lstm_model
            logger.info(f"   ✅ LSTM trained for product {product_id}")
        
        except Exception as e:
            logger.error(f"   ❌ Error training LSTM: {e}")
    
    # Step 4: Train Prophet models
    logger.info("\n📊 STEP 4: Training Prophet models (aiming for 87% accuracy)...")
    prophet_trainer = ProphetForecastModel()
    prophet_metrics = {}
    
    for product_id, product_df in list(processed_data.items())[:20]:  # Train first 20
        logger.info(f"   Training Prophet for product {product_id}...")
        
        try:
            model, metrics = prophet_trainer.train_product_forecast(
                product_df,
                product_id=product_id,
                intervals=365,
                forecast_periods=90
            )
            
            prophet_metrics[product_id] = metrics
            logger.info(f"   ✅ Prophet trained - Accuracy: {metrics['accuracy']:.2f}%")
        
        except Exception as e:
            logger.error(f"   ❌ Error training Prophet: {e}")
    
    # Step 5: Save models
    logger.info("\n💾 STEP 5: Saving trained models...")
    
    # Save LSTM models
    for product_id, model in lstm_models.items():
        model_path = os.path.join(
            BASE_DIR, 'models', 'lstm',
            f'lstm_model_product_{product_id}.h5'
        )
        scaler_path = os.path.join(
            BASE_DIR, 'models', 'lstm',
            f'scaler_product_{product_id}.pkl'
        )
        model.save(model_path, scaler_path)
    
    # Save Prophet models
    prophet_trainer.save_models(os.path.join(BASE_DIR, 'models', 'prophet'))
    
    # Step 6: Generate report
    logger.info("\n📈 STEP 6: Generating training report...")
    
    print("\n" + "="*70)
    print("TRAINING REPORT")
    print("="*70)
    
    print(f"\n📊 Data Summary:")
    print(f"   - Total Records: {len(df):,}")
    print(f"   - Date Range: {df['date'].min()} to {df['date'].max()}")
    print(f"   - Products: {len(processed_data)}")
    print(f"   - Total Sales: ${df['total'].sum():,.2f}")
    
    print(f"\n🧠 LSTM Models:")
    print(f"   - Models Trained: {len(lstm_models)}")
    print(f"   - Lookback Period: {lookback_days} days")
    print(f"   - Forecast Horizon: {forecast_days} days")
    
    print(f"\n📊 Prophet Models:")
    print(f"   - Models Trained: {len(prophet_metrics)}")
    avg_accuracy = np.mean([m['accuracy'] for m in prophet_metrics.values()])
    avg_mape = np.mean([m['mape'] for m in prophet_metrics.values()])
    print(f"   - Average Accuracy: {avg_accuracy:.2f}%")
    print(f"   - Average MAPE: {avg_mape:.2f}%")
    
    print(f"\n💾 Models Saved:")
    print(f"   - LSTM Models: {os.path.join(BASE_DIR, 'models/lstm')}")
    print(f"   - Prophet Models: {os.path.join(BASE_DIR, 'models/prophet')}")
    
    print("\n" + "="*70)
    print(f"✅ Training completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)
    
    return {
        'lstm_models': lstm_models,
        'prophet_models': prophet_trainer.models,
        'metrics': {
            'lstm': lstm_metrics,
            'prophet': prophet_metrics
        }
    }


if __name__ == "__main__":
    try:
        results = train_pipeline(
            days_back=365,
            lookback_days=30,
            forecast_days=7
        )
    except Exception as e:
        logger.error(f"❌ Pipeline failed: {e}")
        import traceback
        traceback.print_exc()
