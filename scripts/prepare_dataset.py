#!/usr/bin/env python3
"""
Generate realistic synthetic sales data with REAL product names
Matching Odoo product catalog for training ML models
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

# ============================================
# REAL PRODUCT CATALOG (matching Odoo)
# ============================================

PRODUCTS = [
    # Electronics (18 products)
    {"id": 1, "name": "Laptop Dell XPS 15", "category": "Electronics", "base_price": 1299.99},
    {"id": 2, "name": "Laptop HP Pavilion", "category": "Electronics", "base_price": 899.99},
    {"id": 3, "name": "Laptop Lenovo ThinkPad", "category": "Electronics", "base_price": 1199.99},
    {"id": 4, "name": "Laptop MacBook Pro 14", "category": "Electronics", "base_price": 1999.99},
    {"id": 5, "name": "Laptop ASUS ZenBook", "category": "Electronics", "base_price": 1099.99},
    {"id": 6, "name": "Monitor Samsung 27\"", "category": "Electronics", "base_price": 349.99},
    {"id": 7, "name": "Monitor LG UltraWide 34\"", "category": "Electronics", "base_price": 599.99},
    {"id": 8, "name": "Monitor Dell 24\"", "category": "Electronics", "base_price": 249.99},
    {"id": 9, "name": "Keyboard Mechanical RGB", "category": "Electronics", "base_price": 129.99},
    {"id": 10, "name": "Keyboard Wireless Logitech", "category": "Electronics", "base_price": 79.99},
    {"id": 11, "name": "Mouse Logitech MX Master", "category": "Electronics", "base_price": 99.99},
    {"id": 12, "name": "Mouse Gaming Razer", "category": "Electronics", "base_price": 79.99},
    {"id": 13, "name": "Headset Sony WH-1000XM4", "category": "Electronics", "base_price": 349.99},
    {"id": 14, "name": "Headset Bose QC45", "category": "Electronics", "base_price": 329.99},
    {"id": 15, "name": "Microphone Blue Yeti", "category": "Electronics", "base_price": 129.99},
    {"id": 16, "name": "Microsoft 365 Annual", "category": "Electronics", "base_price": 99.99},
    {"id": 17, "name": "Adobe Creative Cloud", "category": "Electronics", "base_price": 599.99},
    {"id": 18, "name": "Monitor Stand", "category": "Electronics", "base_price": 89.99},
    
    # Office Supplies (15 products)
    {"id": 19, "name": "Office Chair Ergonomic", "category": "Office", "base_price": 299.99},
    {"id": 20, "name": "Office Chair Executive", "category": "Office", "base_price": 449.99},
    {"id": 21, "name": "Desk Standing Adjustable", "category": "Office", "base_price": 549.99},
    {"id": 22, "name": "Desk Corner L-Shape", "category": "Office", "base_price": 399.99},
    {"id": 23, "name": "Notebook A4 Pack", "category": "Office", "base_price": 19.99},
    {"id": 24, "name": "Notebook Premium Leather", "category": "Office", "base_price": 39.99},
    {"id": 25, "name": "Pen Set Premium", "category": "Office", "base_price": 49.99},
    {"id": 26, "name": "Pen Fountain Parker", "category": "Office", "base_price": 129.99},
    {"id": 27, "name": "Paper Shredder", "category": "Office", "base_price": 159.99},
    {"id": 28, "name": "Filing Cabinet", "category": "Office", "base_price": 249.99},
    {"id": 29, "name": "Desk Organizer", "category": "Office", "base_price": 34.99},
    {"id": 30, "name": "Footrest Ergonomic", "category": "Office", "base_price": 59.99},
    {"id": 31, "name": "Whiteboard Magnetic", "category": "Office", "base_price": 89.99},
    {"id": 32, "name": "Laptop Stand Aluminum", "category": "Office", "base_price": 49.99},
    {"id": 33, "name": "Wrist Rest Gel", "category": "Office", "base_price": 24.99},
    
    # Accessories (17 products)
    {"id": 34, "name": "Phone Case iPhone 15", "category": "Accessories", "base_price": 29.99},
    {"id": 35, "name": "Phone Case Samsung S24", "category": "Accessories", "base_price": 24.99},
    {"id": 36, "name": "Charger 65W USB-C", "category": "Accessories", "base_price": 39.99},
    {"id": 37, "name": "Charger 100W GaN", "category": "Accessories", "base_price": 69.99},
    {"id": 38, "name": "Power Bank 20000mAh", "category": "Accessories", "base_price": 49.99},
    {"id": 39, "name": "Power Bank 10000mAh", "category": "Accessories", "base_price": 29.99},
    {"id": 40, "name": "Cable HDMI 2m", "category": "Accessories", "base_price": 14.99},
    {"id": 41, "name": "Cable USB-C 3m", "category": "Accessories", "base_price": 12.99},
    {"id": 42, "name": "Adapter USB-C to HDMI", "category": "Accessories", "base_price": 24.99},
    {"id": 43, "name": "Adapter USB Hub 7-in-1", "category": "Accessories", "base_price": 49.99},
    {"id": 44, "name": "Mouse Pad XL", "category": "Accessories", "base_price": 19.99},
    {"id": 45, "name": "Cable Management Kit", "category": "Accessories", "base_price": 19.99},
    {"id": 46, "name": "Screen Protector Universal", "category": "Accessories", "base_price": 9.99},
    {"id": 47, "name": "Webcam Logitech C920", "category": "Accessories", "base_price": 79.99},
    {"id": 48, "name": "Webcam 4K Pro", "category": "Accessories", "base_price": 199.99},
    {"id": 49, "name": "Speaker Bluetooth JBL", "category": "Accessories", "base_price": 129.99},
    {"id": 50, "name": "VPN Premium 1Y", "category": "Accessories", "base_price": 59.99},
]

def generate_sales_data(num_records=6000, days_back=365):
    """Generate realistic sales data with seasonality and trends"""
    
    print("=" * 60)
    print("📊 Generating Realistic Sales Data")
    print("=" * 60)
    
    np.random.seed(42)
    random.seed(42)
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days_back)
    
    records = []
    
    for _ in range(num_records):
        # Random product
        product = random.choice(PRODUCTS)
        
        # Random date with business day preference
        days_offset = random.randint(0, days_back)
        sale_date = start_date + timedelta(days=days_offset)
        
        # Skip some weekends (lower sales)
        if sale_date.weekday() >= 5 and random.random() < 0.3:
            continue
        
        # Quantity based on product category and price
        if product["base_price"] > 500:
            qty = random.randint(1, 3)  # High-value items: fewer units
        elif product["base_price"] > 100:
            qty = random.randint(1, 5)
        else:
            qty = random.randint(1, 15)  # Low-value items: more units
        
        # Price variation (+/- 10%)
        price = product["base_price"] * (1 + random.uniform(-0.1, 0.1))
        
        # Seasonality effects
        month = sale_date.month
        
        # Holiday season boost (Nov-Dec)
        if month in [11, 12]:
            qty = int(qty * 1.5)
            
        # Back to school boost (Aug-Sep) for Electronics
        if month in [8, 9] and product["category"] == "Electronics":
            qty = int(qty * 1.3)
            
        # Summer slowdown for Office (Jun-Jul)
        if month in [6, 7] and product["category"] == "Office":
            qty = max(1, int(qty * 0.7))
        
        total = round(qty * price, 2)
        
        records.append({
            "date": sale_date.strftime("%Y-%m-%d"),
            "product_id": product["id"],
            "product_name": product["name"],
            "category": product["category"],
            "quantity": qty,
            "unit_price": round(price, 2),
            "total_sales": total
        })
    
    df = pd.DataFrame(records)
    df = df.sort_values("date").reset_index(drop=True)
    
    return df


def main():
    print("\n" + "=" * 60)
    print("🚀 SMART SUPPLY CHAIN - DATA PREPARATION")
    print("=" * 60)
    
    # Generate data
    df = generate_sales_data(num_records=8000, days_back=365)
    
    # Save to CSV
    os.makedirs("data", exist_ok=True)
    output_path = "data/sales_raw.csv"
    df.to_csv(output_path, index=False)
    
    # Statistics
    print(f"\n✅ Data saved to: {output_path}")
    print(f"\n📊 Dataset Statistics:")
    print(f"   • Total records: {len(df):,}")
    print(f"   • Unique products: {df['product_id'].nunique()}")
    print(f"   • Date range: {df['date'].min()} → {df['date'].max()}")
    print(f"   • Total sales: ${df['total_sales'].sum():,.2f}")
    
    print(f"\n📦 Products by Category:")
    for cat in df['category'].unique():
        count = df[df['category'] == cat]['product_id'].nunique()
        sales = df[df['category'] == cat]['total_sales'].sum()
        print(f"   • {cat}: {count} products, ${sales:,.2f} sales")
    
    print(f"\n🏆 Top 10 Products by Sales:")
    top_products = df.groupby(['product_id', 'product_name'])['total_sales'].sum().sort_values(ascending=False).head(10)
    for (pid, pname), sales in top_products.items():
        print(f"   • {pname}: ${sales:,.2f}")
    
    print("\n" + "=" * 60)
    print("✅ DATA PREPARATION COMPLETE!")
    print("=" * 60)
    
    return df


if __name__ == "__main__":
    main()
