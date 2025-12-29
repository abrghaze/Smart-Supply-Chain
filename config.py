"""
Configuration for Smart Supply Chain Project
Odoo 19.0 Integration
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ==================== ODOO CONFIGURATION ====================
ODOO_URL = os.getenv('ODOO_URL', 'http://localhost:8069')
ODOO_DB = os.getenv('ODOO_DB', 'odoo')
ODOO_USERNAME = os.getenv('ODOO_USERNAME', 'admin')
ODOO_PASSWORD = os.getenv('ODOO_PASSWORD', 'admin')
ODOO_PORT = int(os.getenv('ODOO_PORT', 5432))

# ==================== ML MODEL CONFIGURATION ====================
# LSTM Configuration
LSTM_LOOKBACK_DAYS = 30          # Use 30 days of history
LSTM_FORECAST_DAYS = 7           # Forecast 7 days ahead
LSTM_BATCH_SIZE = 32
LSTM_EPOCHS = 50
LSTM_VALIDATION_SPLIT = 0.2

# Prophet Configuration
PROPHET_FORECAST_DAYS = 90       # 90-day forecast
PROPHET_SEASONALITY = 'additive'
PROPHET_INTERVAL_WIDTH = 0.95    # 95% confidence interval
PROPHET_TARGET_ACCURACY = 0.87   # 87% target accuracy

# ==================== FEATURE CONFIGURATION ====================
FEATURES_ROLLING_WINDOWS = [7, 14, 30]      # MA-7, MA-14, MA-30
FEATURES_LAG_STEPS = [1, 7, 14, 30]         # Lag features
TEMPORAL_FEATURES = True                     # Day of week, month, etc.

# ==================== API CONFIGURATION ====================
API_HOST = os.getenv('API_HOST', '0.0.0.0')
API_PORT = int(os.getenv('API_PORT', 8000))
API_WORKERS = 4
API_RELOAD = True

# ==================== DASHBOARD CONFIGURATION ====================
DASHBOARD_HOST = os.getenv('DASHBOARD_HOST', '0.0.0.0')
DASHBOARD_PORT = int(os.getenv('DASHBOARD_PORT', 8050))
DASHBOARD_DEBUG = True
DASHBOARD_REFRESH_INTERVAL = 300000  # 5 minutes in milliseconds

# ==================== STOCK OPTIMIZATION ====================
LEAD_TIME_DAYS = 7
SAFETY_STOCK_SERVICE_LEVEL = 0.95  # 95% = 1.65 sigma
MIN_REORDER_QUANTITY = 100
DAYS_SUPPLY_REORDER = 30           # Reorder 30 days of supply

# ==================== DATA PATHS ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
MODELS_DIR = os.path.join(BASE_DIR, 'models')
LOGS_DIR = os.path.join(BASE_DIR, 'logs')
NOTEBOOKS_DIR = os.path.join(BASE_DIR, 'notebooks')

# Create directories if they don't exist
for dir_path in [DATA_DIR, MODELS_DIR, LOGS_DIR, NOTEBOOKS_DIR]:
    os.makedirs(dir_path, exist_ok=True)

# ==================== DATA FILE PATHS ====================
RAW_DATA_FILE = os.path.join(DATA_DIR, 'sales_raw.csv')
PROCESSED_DATA_FILE = os.path.join(DATA_DIR, 'processed', 'sales_processed.csv')
LSTM_MODEL_PATH = os.path.join(MODELS_DIR, 'lstm')
PROPHET_MODEL_PATH = os.path.join(MODELS_DIR, 'prophet')
CHECKPOINTS_PATH = os.path.join(MODELS_DIR, 'checkpoints')

# ==================== LOGGING CONFIGURATION ====================
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILE = os.path.join(LOGS_DIR, 'app.log')

# ==================== DATABASE CONFIGURATION ====================
# If using PostgreSQL directly (optional, in addition to Odoo)
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = int(os.getenv('DB_PORT', 5432))
DB_NAME = os.getenv('DB_NAME', 'odoo')
DB_USER = os.getenv('DB_USER', 'odoo')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'odoo')

# ==================== PERFORMANCE SETTINGS ====================
MAX_PRODUCTS_PER_BATCH = 100      # For batch processing
MAX_TRANSACTIONS_PER_REQUEST = 50000  # Dashboard limit
CACHE_DURATION = 3600             # Cache predictions for 1 hour

print(f"✅ Configuration loaded")
print(f"   - Odoo: {ODOO_URL}/{ODOO_DB}")
print(f"   - LSTM: {LSTM_LOOKBACK_DAYS}d lookback, {LSTM_FORECAST_DAYS}d forecast")
print(f"   - Prophet: {PROPHET_FORECAST_DAYS}d forecast, {PROPHET_TARGET_ACCURACY*100:.0f}% target")
print(f"   - API: {API_HOST}:{API_PORT}")
print(f"   - Dashboard: {DASHBOARD_HOST}:{DASHBOARD_PORT}")