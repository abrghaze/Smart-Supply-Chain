"""
Odoo 19.0 XML-RPC Connector
Handles all interactions with Odoo ERP system for data extraction and updates
"""

import xmlrpc.client
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import pandas as pd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OdooConnector:
    """XML-RPC connector for Odoo 19.0"""

    def __init__(
        self,
        url: str = "http://localhost:8069",
        db: str = "odoo",
        username: str = "admin",
        password: str = "admin"
    ):
        """
        Initialize Odoo connector
        
        Args:
            url: Odoo server URL
            db: Database name
            username: Odoo username
            password: Odoo password
        """
        self.url = url
        self.db = db
        self.username = username
        self.password = password
        self.uid = None
        self.common = None
        self.models = None
        self._authenticate()

    def _authenticate(self):
        """Authenticate with Odoo"""
        try:
            self.common = xmlrpc.client.ServerProxy(f"{self.url}/xmlrpc/2/common")
            self.uid = self.common.authenticate(
                self.db, self.username, self.password, {}
            )
            self.models = xmlrpc.client.ServerProxy(f"{self.url}/xmlrpc/2/object")
            logger.info(f"✅ Connected to Odoo database: {self.db}")
        except Exception as e:
            logger.error(f"❌ Failed to connect to Odoo: {e}")
            raise

    def get_sales_data(
        self,
        days_back: int = 365,
        limit: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Extract sales order data from Odoo
        
        Args:
            days_back: Number of days to look back
            limit: Maximum number of records to fetch
            
        Returns:
            DataFrame with sales data
        """
        try:
            start_date = (datetime.now() - timedelta(days=days_back)).isoformat()
            
            # Search for sale orders
            domain = [["date_order", ">=", start_date]]
            field_names = [
                "id", "name", "date_order", "partner_id", "amount_total",
                "state", "order_line"
            ]
            
            orders = self.models.execute_kw(
                self.db, self.uid, self.password,
                "sale.order", "search_read",
                [domain], {"fields": field_names, "limit": limit or 10000}
            )
            
            # Extract order lines with details
            sales_list = []
            for order in orders:
                for line_id in order["order_line"]:
                    line_details = self.models.execute_kw(
                        self.db, self.uid, self.password,
                        "sale.order.line", "read",
                        [line_id], {"fields": ["product_id", "product_uom_qty", "price_unit", "price_subtotal"]}
                    )
                    
                    for line in line_details:
                        sales_list.append({
                            "order_id": order["id"],
                            "order_name": order["name"],
                            "date": order["date_order"],
                            "customer": order["partner_id"][1] if order["partner_id"] else "Unknown",
                            "product_id": line["product_id"][0] if line["product_id"] else None,
                            "product_name": line["product_id"][1] if line["product_id"] else "Unknown",
                            "quantity": line["product_uom_qty"],
                            "unit_price": line["price_unit"],
                            "total": line["price_subtotal"],
                            "order_status": order["state"]
                        })
            
            df = pd.DataFrame(sales_list)
            df["date"] = pd.to_datetime(df["date"])
            
            logger.info(f"✅ Extracted {len(df)} sales records from Odoo")
            return df
            
        except Exception as e:
            logger.error(f"❌ Error extracting sales data: {e}")
            raise

    def get_products(self) -> pd.DataFrame:
        """Get all products from Odoo"""
        try:
            products = self.models.execute_kw(
                self.db, self.uid, self.password,
                "product.product", "search_read",
                [[]],
                {"fields": ["id", "name", "categ_id", "list_price", "standard_price", "qty_available"]}
            )
            
            df = pd.DataFrame(products)
            logger.info(f"✅ Extracted {len(df)} products from Odoo")
            return df
            
        except Exception as e:
            logger.error(f"❌ Error extracting products: {e}")
            raise

    def update_forecast(self, product_id: int, forecast_data: Dict[str, Any]) -> bool:
        """
        Update forecast data in Odoo (custom module)
        
        Args:
            product_id: Product ID in Odoo
            forecast_data: Dictionary with forecast information
            
        Returns:
            True if successful
        """
        try:
            # This assumes you have a custom module with a forecast model
            # You may need to create this in Odoo
            self.models.execute_kw(
                self.db, self.uid, self.password,
                "product.forecast", "create",
                [{
                    "product_id": product_id,
                    "forecast_7days": forecast_data.get("forecast_7days"),
                    "forecast_30days": forecast_data.get("forecast_30days"),
                    "forecast_90days": forecast_data.get("forecast_90days"),
                    "confidence_score": forecast_data.get("confidence"),
                    "date": datetime.now().isoformat()
                }]
            )
            logger.info(f"✅ Updated forecast for product {product_id}")
            return True
        except Exception as e:
            logger.warning(f"⚠️ Could not update forecast (custom module may not exist): {e}")
            return False

    def create_stock_warning(self, product_id: int, message: str) -> bool:
        """Create a stock warning note in Odoo"""
        try:
            self.models.execute_kw(
                self.db, self.uid, self.password,
                "mail.message", "create",
                [{
                    "body": message,
                    "message_type": "notification",
                    "model": "product.product",
                    "res_id": product_id
                }]
            )
            logger.info(f"✅ Created stock warning for product {product_id}")
            return True
        except Exception as e:
            logger.error(f"❌ Error creating stock warning: {e}")
            return False
