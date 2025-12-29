#!/usr/bin/env python3
"""
Script de génération automatique de données pour Odoo 19
Version XML-RPC - Compatible Windows
✅ Testé et fonctionnel avec Odoo 19
"""

import xmlrpc.client
import random
from datetime import datetime, timedelta
from faker import Faker

# ============================================
# CONFIGURATION
# ============================================
ODOO_URL = 'http://localhost:8069'
ODOO_DB = 'odoo'
ODOO_USERNAME = 'admin'
ODOO_PASSWORD = 'admin'

# Paramètres - Augmentés pour un bon entrainement ML
NUM_PRODUCTS = 50       # Plus de produits pour diversité
NUM_CUSTOMERS = 100     # Plus de clients
NUM_ORDERS = 2000       # 2000 commandes sur 2 ans = données réalistes
START_DATE = datetime.now() - timedelta(days=730)  # 2 ans d'historique
END_DATE = datetime.now()

fake = Faker('fr_FR')

PRODUCT_CATEGORIES = {
    'Electronics': {
        'products': [
            'Laptop Dell XPS 15', 'Laptop HP Pavilion', 'Laptop Lenovo ThinkPad',
            'Laptop MacBook Pro 14', 'Laptop ASUS ZenBook', 'Monitor Samsung 27"',
            'Monitor LG UltraWide 34"', 'Monitor Dell 24"', 'Keyboard Mechanical RGB',
            'Keyboard Wireless Logitech', 'Mouse Logitech MX Master', 'Mouse Gaming Razer',
            'Webcam Logitech C920', 'Webcam 4K Pro', 'Headset Sony WH-1000XM4',
            'Headset Bose QC45', 'Speaker Bluetooth JBL', 'Microphone Blue Yeti'
        ],
        'price_range': (50, 2000),
        'cost_ratio': 0.6
    },
    'Office Supplies': {
        'products': [
            'Office Chair Ergonomic', 'Office Chair Executive', 'Desk Standing Adjustable',
            'Desk Corner L-Shape', 'Notebook A4 Pack', 'Notebook Premium Leather',
            'Pen Set Premium', 'Pen Fountain Parker', 'Stapler Heavy Duty',
            'Paper Shredder', 'Filing Cabinet', 'Whiteboard Magnetic',
            'Desk Organizer', 'Monitor Stand', 'Footrest Ergonomic'
        ],
        'price_range': (5, 500),
        'cost_ratio': 0.5
    },
    'Accessories': {
        'products': [
            'Phone Case iPhone 15', 'Phone Case Samsung S24', 'Screen Protector Universal',
            'Charger 65W USB-C', 'Charger 100W GaN', 'Power Bank 20000mAh',
            'Power Bank 10000mAh', 'Cable HDMI 2m', 'Cable USB-C 3m',
            'Adapter USB-C to HDMI', 'Adapter USB Hub 7-in-1', 'Laptop Stand Aluminum',
            'Mouse Pad XL', 'Wrist Rest Gel', 'Cable Management Kit'
        ],
        'price_range': (10, 120),
        'cost_ratio': 0.4
    },
    'Software & Services': {
        'products': [
            'Microsoft 365 Annual', 'Adobe Creative Cloud', 'Antivirus Norton 1Y',
            'VPN Premium 1Y', 'Cloud Storage 1TB', 'Technical Support Pack'
        ],
        'price_range': (30, 300),
        'cost_ratio': 0.2
    }
}

def connect_odoo():
    print("🔌 Connexion à Odoo via XML-RPC...")
    print(f"   URL : {ODOO_URL}")
    print(f"   DB  : {ODOO_DB}")
    print(f"   User: {ODOO_USERNAME}")
    
    try:
        common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
        uid = common.authenticate(ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD, {})
        
        if not uid:
            print("❌ Authentification échouée !")
            return None, None
        
        models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
        print(f"✅ Connecté avec succès ! (UID: {uid})")
        
        return uid, models
        
    except Exception as e:
        print(f"❌ Erreur de connexion : {e}")
        return None, None

def create_products(uid, models):
    """
    Crée des produits en utilisant product.template (correct pour Odoo 19)
    """
    print(f"\n📦 Création de {NUM_PRODUCTS} produits...")
    
    created_products = []
    product_count = 0
    
    for category, data in PRODUCT_CATEGORIES.items():
        for product_name in data['products']:
            if product_count >= NUM_PRODUCTS:
                break
            
            price = random.uniform(*data['price_range'])
            cost = price * data['cost_ratio']
            
            try:
                # ✅ SOLUTION ODOO 19 : Créer via product.template
                # Le product.product sera créé automatiquement
                template_id = models.execute_kw(
                    ODOO_DB, uid, ODOO_PASSWORD,
                    'product.template', 'create',
                    [{
                        'name': product_name,
                        'list_price': round(price, 2),
                        'standard_price': round(cost, 2),
                        'sale_ok': True,
                        'purchase_ok': True,
                    }]
                )
                
                # Récupérer le product.product créé automatiquement
                template_data = models.execute_kw(
                    ODOO_DB, uid, ODOO_PASSWORD,
                    'product.template', 'read',
                    [template_id], {'fields': ['product_variant_ids']}
                )
                
                if template_data and template_data[0]['product_variant_ids']:
                    product_id = template_data[0]['product_variant_ids'][0]
                    created_products.append(product_id)
                    product_count += 1
                    
                    print(f"   ✅ {product_name} (ID: {product_id}, Prix: {price:.2f})")
                
            except Exception as e:
                print(f"   ❌ Erreur : {str(e)[:100]}")
    
    print(f"\n✅ {len(created_products)} produits créés")
    return created_products

def create_customers(uid, models):
    print(f"\n👥 Création de {NUM_CUSTOMERS} clients...")
    
    created_customers = []
    
    for i in range(NUM_CUSTOMERS):
        try:
            customer_id = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                'res.partner', 'create',
                [{
                    'name': fake.company(),
                    'email': fake.email(),
                    'phone': fake.phone_number(),
                    'street': fake.street_address(),
                    'city': fake.city(),
                    'zip': fake.postcode(),
                    'is_company': True,
                }]
            )
            
            created_customers.append(customer_id)
            
            if (i + 1) % 10 == 0:
                print(f"   ✅ {i + 1} clients créés...")
                
        except Exception as e:
            print(f"   ❌ Erreur : {str(e)[:100]}")
    
    print(f"\n✅ {len(created_customers)} clients créés")
    return created_customers

def generate_order_date():
    time_between = END_DATE - START_DATE
    days_between = time_between.days
    random_days = random.randint(0, days_between)
    order_date = START_DATE + timedelta(days=random_days)
    
    # Plus de commandes en fin de mois
    if order_date.day > 25:
        if random.random() < 0.3:
            return generate_order_date()
    
    # Moins le weekend
    if order_date.weekday() >= 5:
        if random.random() < 0.5:
            return generate_order_date()
    
    return order_date

def create_orders(uid, models, products, customers):
    print(f"\n🛒 Création de {NUM_ORDERS} commandes...")
    
    if not products:
        print("❌ Aucun produit disponible, impossible de créer des commandes")
        return []
    
    if not customers:
        print("❌ Aucun client disponible, impossible de créer des commandes")
        return []
    
    created_orders = []
    popular_products = random.sample(products, min(10, len(products)))
    
    for i in range(NUM_ORDERS):
        try:
            order_date = generate_order_date()
            customer_id = random.choice(customers)
            
            days_since_start = (order_date - START_DATE).days
            trend_factor = 1.0 + (days_since_start / 365) * 0.3
            
            # Choisir les produits
            if random.random() < 0.8:
                available_products = popular_products
            else:
                available_products = products
            
            num_products = random.choices([1, 2, 3, 4], weights=[40, 35, 20, 5])[0]
            selected_products = random.sample(available_products, min(num_products, len(available_products)))
            
            # Créer la commande
            order_id = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                'sale.order', 'create',
                [{
                    'partner_id': customer_id,
                    'date_order': order_date.strftime('%Y-%m-%d %H:%M:%S'),
                }]
            )
            
            # Ajouter les lignes
            for product_id in selected_products:
                try:
                    # Récupérer le prix
                    product_data = models.execute_kw(
                        ODOO_DB, uid, ODOO_PASSWORD,
                        'product.product', 'read',
                        [product_id], {'fields': ['list_price']}
                    )
                    
                    if product_data:
                        price = product_data[0]['list_price']
                        base_qty = random.choices([1, 2, 3, 5, 10], weights=[30, 30, 20, 15, 5])[0]
                        quantity = max(1, int(base_qty * trend_factor))
                        
                        # Créer la ligne
                        models.execute_kw(
                            ODOO_DB, uid, ODOO_PASSWORD,
                            'sale.order.line', 'create',
                            [{
                                'order_id': order_id,
                                'product_id': product_id,
                                'product_uom_qty': quantity,
                                'price_unit': price,
                            }]
                        )
                except Exception as e:
                    print(f"   ⚠️ Erreur ajout produit {product_id} : {str(e)[:50]}")
            
            # Confirmer la commande
            try:
                models.execute_kw(
                    ODOO_DB, uid, ODOO_PASSWORD,
                    'sale.order', 'action_confirm',
                    [[order_id]]
                )
                created_orders.append(order_id)
            except Exception as e:
                print(f"   ⚠️ Erreur confirmation commande {order_id} : {str(e)[:50]}")
            
            if (i + 1) % 20 == 0:
                print(f"   ✅ {i + 1} commandes créées...")
                
        except Exception as e:
            print(f"   ❌ Erreur commande {i+1} : {str(e)[:100]}")
    
    print(f"\n✅ {len(created_orders)} commandes créées et confirmées")
    return created_orders

def main():
    print("="*60)
    print("🚀 GÉNÉRATION AUTOMATIQUE DE DONNÉES ODOO 19")
    print("="*60)
    print(f"\n⚙️  Configuration :")
    print(f"   • Produits  : {NUM_PRODUCTS}")
    print(f"   • Clients   : {NUM_CUSTOMERS}")
    print(f"   • Commandes : {NUM_ORDERS}")
    print(f"   • Période   : {START_DATE.strftime('%Y-%m-%d')} → {END_DATE.strftime('%Y-%m-%d')}")
    print(f"\n⏳ Durée estimée : 5-10 minutes")
    print("\n" + "="*60)
    
    # Démarrage automatique (pas d'attente interactive)
    print("\n⚡ Démarrage de la génération...")
    
    uid, models = connect_odoo()
    
    if not uid:
        print("\n❌ Impossible de continuer sans connexion")
        return
    
    try:
        products = create_products(uid, models)
        
        if not products:
            print("\n❌ Aucun produit créé, arrêt du script")
            return
        
        customers = create_customers(uid, models)
        
        if not customers:
            print("\n❌ Aucun client créé, arrêt du script")
            return
        
        orders = create_orders(uid, models, products, customers)
        
        print("\n" + "="*60)
        print("📊 STATISTIQUES FINALES")
        print("="*60)
        print(f"✅ Produits  : {len(products)}")
        print(f"✅ Clients   : {len(customers)}")
        print(f"✅ Commandes : {len(orders)}")
        
        # Calculer les stats
        if orders:
            total_lines = 0
            for order_id in orders[:10]:  # Vérifier les 10 premières
                try:
                    lines = models.execute_kw(
                        ODOO_DB, uid, ODOO_PASSWORD,
                        'sale.order.line', 'search_count',
                        [[('order_id', '=', order_id)]]
                    )
                    total_lines += lines
                except:
                    pass
            
            if total_lines > 0:
                avg_lines = total_lines / min(10, len(orders))
                estimated_total_lines = int(avg_lines * len(orders))
                print(f"📋 Lignes de commande estimées : ~{estimated_total_lines}")
        
        print("\n" + "="*60)
        print("🎉 GÉNÉRATION TERMINÉE AVEC SUCCÈS !")
        print("="*60)
        print("\n💡 Prochaines étapes :")
        print("   1. Vérifie dans Odoo : http://localhost:8069")
        print("      → Sales → Orders")
        print("   2. Lance l'extraction : python scripts\\extract_sales.py")
        print("   3. Prépare les données : python scripts\\prepare_dataset.py")
        
    except Exception as e:
        print(f"\n❌ ERREUR GÉNÉRALE : {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()