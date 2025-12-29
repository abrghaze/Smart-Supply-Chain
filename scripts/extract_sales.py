#!/usr/bin/env python3
"""
Extract sales data from Odoo 19.0
Converts Odoo sales orders into clean DataFrame for ML models

Usage:
    python scripts/extract_sales.py
    
This will:
1. Connect to Odoo and extract confirmed sales orders
2. Clean and validate the data
3. Save to data/sales_raw.csv
"""

import sys
import os
import csv
import pandas as pd
import xmlrpc.client
from datetime import datetime, timedelta
from collections import Counter
import logging

# Setup paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

# Configuration
ODOO_URL = 'http://localhost:8069'
ODOO_DB = 'odoo'
ODOO_USERNAME = 'admin'
ODOO_PASSWORD = 'admin'
OUTPUT_DIR = os.path.join(BASE_DIR, 'data')
OUTPUT_FILE = 'sales_raw.csv'

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def connect_odoo():
    """Connect to Odoo via XML-RPC"""
    print("🔌 Connexion à Odoo...")
    print(f"   URL: {ODOO_URL}")
    print(f"   DB:  {ODOO_DB}")
    
    try:
        common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
        uid = common.authenticate(ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD, {})
        
        if not uid:
            print("❌ Authentification échouée")
            return None, None
        
        models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
        print(f"✅ Connecté avec succès (UID: {uid})")
        
        return uid, models
        
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return None, None


def extract_sales_data(uid, models, days_back=730):
    """
    Extract all confirmed sales orders from Odoo
    
    Args:
        uid: Odoo user ID
        models: Odoo models proxy
        days_back: Number of days to look back (default: 2 years)
    """
    print(f"\n📊 Extraction des commandes de vente ({days_back} derniers jours)...")
    
    try:
        # Calculate start date
        start_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        
        # Search for confirmed orders (state = 'sale' or 'done')
        order_ids = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'sale.order', 'search',
            [[
                ('state', 'in', ['sale', 'done']),
                ('date_order', '>=', start_date)
            ]]
        )
        
        print(f"✅ {len(order_ids)} commandes trouvées")
        
        if not order_ids:
            print("⚠️ Aucune commande confirmée trouvée!")
            print("💡 Exécutez d'abord: python scripts/generate_odoo_data.py")
            return []
        
        # Get order details
        orders = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'sale.order', 'read',
            [order_ids],
            {'fields': ['id', 'name', 'date_order', 'partner_id', 'amount_total', 'state']}
        )
        
        print(f"📦 Extraction des lignes de commande...")
        
        sales_data = []
        total_orders = len(orders)
        
        for i, order in enumerate(orders):
            # Progress indicator
            if (i + 1) % 100 == 0:
                print(f"   Traitement: {i+1}/{total_orders} commandes...")
            
            order_id = order['id']
            order_name = order['name']
            order_date = order['date_order']
            customer_name = order['partner_id'][1] if order['partner_id'] else 'Unknown'
            order_state = order['state']
            
            # Get order lines
            line_ids = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                'sale.order.line', 'search',
                [[('order_id', '=', order_id)]]
            )
            
            if line_ids:
                # Use product_uom_qty (correct field for Odoo 19.0)
                lines = models.execute_kw(
                    ODOO_DB, uid, ODOO_PASSWORD,
                    'sale.order.line', 'read',
                    [line_ids],
                    {'fields': ['product_id', 'product_uom_qty', 'price_unit', 'price_subtotal']}
                )
                
                for line in lines:
                    # Extract just the date
                    if isinstance(order_date, str):
                        date_only = order_date.split(' ')[0] if ' ' in order_date else order_date
                    else:
                        date_only = order_date.strftime('%Y-%m-%d')
                    
                    product_id = line['product_id'][0] if line['product_id'] else 0
                    product_name = line['product_id'][1] if line['product_id'] else 'Unknown'
                    
                    record = {
                        'date': date_only,
                        'order_id': order_id,
                        'order_name': order_name,
                        'customer': customer_name,
                        'product_id': product_id,
                        'product_name': product_name,
                        'quantity': line['product_uom_qty'],
                        'unit_price': line['price_unit'],
                        'total': line['price_subtotal'],
                        'order_status': order_state
                    }
                    
                    sales_data.append(record)
        
        print(f"✅ {len(sales_data)} lignes de vente extraites")
        return sales_data
        
    except Exception as e:
        print(f"❌ Erreur lors de l'extraction: {e}")
        import traceback
        traceback.print_exc()
        return []


def generate_synthetic_data(days=730, num_products=50, num_customers=100):
    """
    Generate synthetic sales data for development/testing
    Used when Odoo has no data yet
    """
    import numpy as np
    
    print(f"\n📊 Génération de données synthétiques ({days} jours)...")
    
    np.random.seed(42)
    
    # Generate date range
    dates = pd.date_range(datetime.now() - timedelta(days=days), datetime.now(), freq='D')
    
    # Product categories with realistic prices
    products = []
    categories = {
        'Electronics': {'count': 15, 'price_range': (100, 1500)},
        'Office': {'count': 15, 'price_range': (20, 400)},
        'Accessories': {'count': 20, 'price_range': (10, 150)}
    }
    
    product_id = 1
    for cat, info in categories.items():
        for i in range(info['count']):
            products.append({
                'id': product_id,
                'name': f"{cat}_{i+1}",
                'price': np.random.uniform(*info['price_range'])
            })
            product_id += 1
    
    customers = [f'Customer_{i}' for i in range(1, num_customers + 1)]
    
    records = []
    order_id = 1000
    
    for date in dates:
        # Seasonality: more sales on weekdays, peaks at month end
        day_of_week = date.dayofweek
        day_of_month = date.day
        month = date.month
        
        # Base number of daily orders
        base_orders = 8
        
        # Weekend reduction
        if day_of_week >= 5:
            base_orders = int(base_orders * 0.6)
        
        # Month-end boost
        if day_of_month > 25:
            base_orders = int(base_orders * 1.4)
        
        # Holiday season boost (Nov-Dec)
        if month in [11, 12]:
            base_orders = int(base_orders * 1.5)
        
        # Summer reduction (Jul-Aug)
        if month in [7, 8]:
            base_orders = int(base_orders * 0.8)
        
        # Add some randomness
        num_orders = max(1, int(np.random.poisson(base_orders)))
        
        for _ in range(num_orders):
            order_id += 1
            customer = np.random.choice(customers)
            
            # Number of products per order (1-5, weighted towards fewer)
            num_products_in_order = np.random.choice([1, 2, 3, 4, 5], p=[0.35, 0.30, 0.20, 0.10, 0.05])
            selected_products = np.random.choice(products, num_products_in_order, replace=False)
            
            for product in selected_products:
                # Quantity with some products selling more
                qty = np.random.choice([1, 2, 3, 5, 10], p=[0.40, 0.30, 0.15, 0.10, 0.05])
                
                # Price variation (+/- 10%)
                price = product['price'] * np.random.uniform(0.9, 1.1)
                
                records.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'order_id': order_id,
                    'order_name': f'SO{order_id:05d}',
                    'customer': customer,
                    'product_id': product['id'],
                    'product_name': product['name'],
                    'quantity': qty,
                    'unit_price': round(price, 2),
                    'total': round(price * qty, 2),
                    'order_status': 'sale'
                })
    
    print(f"✅ {len(records)} enregistrements synthétiques générés")
    return records


def save_to_csv(data, filepath):
    """Save data to CSV file"""
    print(f"\n💾 Sauvegarde dans {filepath}...")
    
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    try:
        fieldnames = ['date', 'order_id', 'order_name', 'customer', 'product_id', 
                      'product_name', 'quantity', 'unit_price', 'total', 'order_status']
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        
        print(f"✅ Données sauvegardées: {filepath}")
        
        # Show preview
        print(f"\n📄 Aperçu (5 premières lignes):")
        print("-" * 80)
        for i, row in enumerate(data[:5], 1):
            print(f"{i}. {row['date']} | {row['product_name'][:25]:25} | Qty: {row['quantity']} | ${row['total']:.2f}")
        print("-" * 80)
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la sauvegarde: {e}")
        return False


def display_statistics(data):
    """Display statistics about extracted data"""
    if not data:
        return
    
    print("\n" + "=" * 60)
    print("📊 STATISTIQUES DES DONNÉES EXTRAITES")
    print("=" * 60)
    
    # Convert to DataFrame for easier analysis
    df = pd.DataFrame(data)
    df['date'] = pd.to_datetime(df['date'])
    
    print(f"\n📅 Période:")
    print(f"   • Début: {df['date'].min().strftime('%Y-%m-%d')}")
    print(f"   • Fin:   {df['date'].max().strftime('%Y-%m-%d')}")
    print(f"   • Durée: {(df['date'].max() - df['date'].min()).days} jours")
    
    print(f"\n📦 Données:")
    print(f"   • Enregistrements: {len(data):,}")
    print(f"   • Commandes uniques: {df['order_id'].nunique():,}")
    print(f"   • Produits uniques: {df['product_id'].nunique():,}")
    print(f"   • Clients uniques: {df['customer'].nunique():,}")
    
    print(f"\n💰 Ventes:")
    print(f"   • Quantité totale: {df['quantity'].sum():,.0f} unités")
    print(f"   • Chiffre d'affaires: ${df['total'].sum():,.2f}")
    print(f"   • Panier moyen: ${df['total'].mean():,.2f}")
    print(f"   • Vente max: ${df['total'].max():,.2f}")
    
    # Top 5 products
    product_sales = df.groupby('product_name')['quantity'].sum().sort_values(ascending=False)
    print(f"\n🏆 Top 5 produits (par quantité):")
    for i, (product, qty) in enumerate(product_sales.head(5).items(), 1):
        print(f"   {i}. {product[:35]:35} : {qty:,.0f} unités")
    
    # Monthly trend
    monthly = df.groupby(df['date'].dt.to_period('M'))['total'].sum()
    print(f"\n📈 Tendance mensuelle (derniers 6 mois):")
    for period, revenue in monthly.tail(6).items():
        print(f"   {period}: ${revenue:,.2f}")
    
    print("\n" + "=" * 60)


def main():
    """Main function"""
    print("=" * 60)
    print("📊 EXTRACTION DES DONNÉES DE VENTE - SMART SUPPLY CHAIN")
    print("=" * 60)
    
    output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)
    
    # Try to connect to Odoo
    uid, models = connect_odoo()
    
    sales_data = None
    
    if uid:
        # Extract from Odoo
        sales_data = extract_sales_data(uid, models, days_back=730)
    
    # If no data from Odoo, generate synthetic
    if not sales_data:
        print("\n⚠️ Pas de données Odoo, génération de données synthétiques...")
        print("💡 Pour des données réelles, exécutez d'abord:")
        print("   python scripts/generate_odoo_data.py")
        sales_data = generate_synthetic_data(days=730)
    
    if not sales_data:
        print("\n❌ Aucune donnée à sauvegarder")
        return
    
    # Save to CSV
    if not save_to_csv(sales_data, output_path):
        print("\n❌ Erreur lors de la sauvegarde")
        return
    
    # Display statistics
    display_statistics(sales_data)
    
    # Final message
    print("\n" + "=" * 60)
    print("🎉 EXTRACTION TERMINÉE AVEC SUCCÈS!")
    print("=" * 60)
    print(f"\n📁 Fichier créé: {output_path}")
    print(f"📊 Enregistrements: {len(sales_data):,}")
    print("\n💡 Prochaines étapes:")
    print("   1. Vérifier le CSV: data/sales_raw.csv")
    print("   2. Lancer l'entraînement: python scripts/train_model.py")


if __name__ == '__main__':
    main()
