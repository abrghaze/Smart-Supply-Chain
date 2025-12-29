# 📊 Smart Supply Chain

**AI-Powered Sales Forecasting & Stock Optimization for Odoo**

A complete solution that connects to your Odoo ERP, extracts sales data, trains machine learning models (LSTM & Prophet), and provides a beautiful dashboard for sales forecasting and inventory management.

![Dashboard Preview](https://img.shields.io/badge/Dashboard-Plotly%20Dash-blue)
![ML Models](https://img.shields.io/badge/ML-LSTM%20%2B%20Prophet-green)
![Odoo](https://img.shields.io/badge/Odoo-19.0-purple)
![Python](https://img.shields.io/badge/Python-3.10%2B-yellow)

---

## ✨ Features

- 🔌 **Odoo Integration** - Connect to any Odoo instance via XML-RPC
- 🤖 **ML Forecasting** - LSTM neural networks + Facebook Prophet models
- 📈 **Interactive Dashboard** - Real-time charts and visualizations
- 📦 **Stock Optimization** - Smart reorder recommendations with urgency levels
- 🎯 **Clickable Filters** - Filter products by Critical/High/Medium/Low status
- 🌐 **REST API** - FastAPI backend for programmatic access

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/smart_supply_chain.git
cd smart_supply_chain
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Odoo Connection

Edit `config.py` with your Odoo credentials:

```python
ODOO_CONFIG = {
    'url': 'http://localhost:8069',    # Your Odoo URL
    'db': 'your_database',              # Your database name
    'username': 'admin',                # Your Odoo username
    'password': 'your_password'         # Your Odoo password
}
```

Or use environment variables by copying `.env.example` to `.env`:

```bash
cp .env.example .env
# Edit .env with your credentials
```

### 5. Extract Data from Odoo

```bash
python scripts/extract_sales.py
```

This will:
- Connect to your Odoo instance
- Extract sales order data
- Save to `data/sales_raw.csv`

> **Note**: If Odoo is not available, you can generate sample data:
> ```bash
> python scripts/prepare_dataset.py
> ```

### 6. Train ML Models

```bash
python scripts/train_model.py
```

This trains:
- **LSTM models** for time series prediction
- **Prophet models** for trend/seasonality analysis

Models are saved to `models/lstm/` and `models/prophet/`

### 7. Start the Dashboard

```bash
python dashboard/app.py
```

Open **http://localhost:8050** in your browser 🎉

---

## 📁 Project Structure

```
smart_supply_chain/
├── api/
│   ├── __init__.py
│   └── main.py              # FastAPI REST API
├── dashboard/
│   ├── __init__.py
│   └── app.py               # Plotly Dash dashboard
├── data/
│   └── sales_raw.csv        # Extracted sales data
├── models/
│   ├── lstm/                # Trained LSTM models (.h5, .pkl)
│   └── prophet/             # Trained Prophet models (.pkl)
├── scripts/
│   ├── extract_sales.py     # Extract data from Odoo
│   ├── generate_odoo_data.py # Generate test data in Odoo
│   ├── prepare_dataset.py   # Generate sample data locally
│   └── train_model.py       # Train ML models
├── utils/
│   ├── __init__.py
│   ├── data_preprocessor.py # Data preprocessing utilities
│   └── odoo_connector.py    # Odoo XML-RPC connection
├── .env.example             # Environment variables template
├── .gitignore
├── config.py                # Configuration settings
├── README.md
└── requirements.txt         # Python dependencies
```

---

## 🔧 Configuration

### config.py

```python
# Odoo Connection
ODOO_CONFIG = {
    'url': 'http://localhost:8069',
    'db': 'odoo',
    'username': 'admin',
    'password': 'admin'
}

# ML Model Settings
MODEL_CONFIG = {
    'lstm_epochs': 50,
    'lstm_batch_size': 32,
    'forecast_days': 90,
    'min_samples': 30
}

# API Settings
API_CONFIG = {
    'host': '0.0.0.0',
    'port': 8000
}

# Dashboard Settings
DASHBOARD_CONFIG = {
    'host': '0.0.0.0',
    'port': 8050,
    'debug': True
}
```

---

## 🖥️ Using the Dashboard

### Product Selection
- Select any product from the dropdown menu
- Products are loaded dynamically from your data

### Forecast Period
- Use the slider to choose forecast period: 7, 30, 60, or 90 days

### Metrics Cards
- **Total Sales**: Historical sales for selected product
- **Average Daily Sales**: Mean daily revenue
- **Predicted Sales**: ML-based forecast for selected period
- **Model Accuracy**: LSTM model accuracy percentage

### Charts
- **Sales Forecast**: Future predictions with 95% confidence interval
- **Historical Trend**: Past 60 days with trend line
- **Stock Levels**: Current inventory vs reorder points
- **Status Overview**: Distribution of products by urgency

### Stock Recommendations Table
- View all products sorted by sales volume
- **Click status buttons** to filter:
  - 🔴 **Critical** - Order immediately
  - 🟠 **High** - Order within 24h
  - 🟡 **Medium** - Plan to order
  - 🟢 **Low** - Stock OK
- Sort by any column by clicking headers

---

## 🔌 API Usage

Start the API server:

```bash
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
```

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API health check |
| GET | `/api/products` | List all products |
| GET | `/api/forecast/{product_id}` | Get sales forecast |
| GET | `/api/stock/{product_id}` | Get stock recommendations |
| GET | `/docs` | Interactive API documentation |

### Example

```bash
# Get forecast for product ID 1
curl http://localhost:8000/api/forecast/1?days=30
```

---

## 🚀 Running Both Services

### Option 1: Two Terminal Windows

```bash
# Terminal 1 - Dashboard
python dashboard/app.py

# Terminal 2 - API (optional)
python -m uvicorn api.main:app --port 8000
```

### Option 2: Using a Process Manager

```bash
# Install PM2 (Node.js required)
npm install -g pm2

# Start both services
pm2 start dashboard/app.py --name dashboard --interpreter python
pm2 start "uvicorn api.main:app --port 8000" --name api
```

---

## 🔄 Updating with New Data

1. **Extract fresh data from Odoo:**
   ```bash
   python scripts/extract_sales.py
   ```

2. **Retrain models with new data:**
   ```bash
   python scripts/train_model.py
   ```

3. **Restart the dashboard** to load new models

---

## 🐛 Troubleshooting

### "Cannot connect to Odoo"
- Check if Odoo is running at the configured URL
- Verify database name and credentials in `config.py`
- Ensure XML-RPC is enabled in Odoo

### "No module named 'tensorflow'"
```bash
pip install tensorflow==2.15.0
```

### "Dashboard not loading"
- Check if port 8050 is available
- Try: `python dashboard/app.py` and check for errors

### "No trained models found"
```bash
python scripts/train_model.py
```

---

## 📦 Requirements

- Python 3.10+
- Odoo 14.0+ (tested with 19.0)
- 4GB RAM minimum (8GB recommended for training)

### Main Dependencies

- `tensorflow` - LSTM neural networks
- `prophet` - Time series forecasting
- `dash` & `plotly` - Interactive dashboard
- `fastapi` & `uvicorn` - REST API
- `pandas` & `numpy` - Data processing
- `scikit-learn` - ML utilities

---

## 📄 License

MIT License - feel free to use for personal or commercial projects.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -m 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Open a Pull Request

---

## 📧 Support

For issues or questions, please open a GitHub issue.

---

**Made with ❤️ for smarter inventory management**
