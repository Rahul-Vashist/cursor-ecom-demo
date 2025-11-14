import sqlite3
import pandas as pd
import os
from datetime import datetime

# Database file path
DB_FILE = "ecommerce.db"
CSV_DIR = os.path.dirname(os.path.abspath(__file__))

def create_database():
    """Create SQLite database with proper schema"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Drop existing tables if they exist (for fresh import)
    cursor.execute("DROP TABLE IF EXISTS reviews")
    cursor.execute("DROP TABLE IF EXISTS order_items")
    cursor.execute("DROP TABLE IF EXISTS orders")
    cursor.execute("DROP TABLE IF EXISTS customers")
    cursor.execute("DROP TABLE IF EXISTS products")
    
    # Create products table
    cursor.execute('''
    CREATE TABLE products (
        product_id TEXT PRIMARY KEY,
        product_name TEXT NOT NULL,
        category TEXT NOT NULL,
        subcategory TEXT NOT NULL,
        description TEXT,
        price REAL NOT NULL,
        cost REAL NOT NULL,
        stock_quantity INTEGER NOT NULL,
        rating REAL NOT NULL,
        review_count INTEGER NOT NULL,
        weight_kg REAL,
        dimensions_cm TEXT,
        supplier_id TEXT,
        sku TEXT UNIQUE,
        barcode TEXT UNIQUE
    )
    ''')
    
    # Create customers table
    cursor.execute('''
    CREATE TABLE customers (
        customer_id TEXT PRIMARY KEY,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        phone TEXT,
        country TEXT NOT NULL,
        state TEXT,
        city TEXT NOT NULL,
        postal_code TEXT,
        street_address TEXT,
        customer_segment TEXT NOT NULL,
        registration_date DATE NOT NULL,
        total_orders INTEGER,
        total_spent REAL,
        lifetime_value REAL,
        preferred_currency TEXT
    )
    ''')
    
    # Create orders table
    cursor.execute('''
    CREATE TABLE orders (
        order_id TEXT PRIMARY KEY,
        customer_id TEXT NOT NULL,
        order_date DATE NOT NULL,
        delivery_date DATE,
        order_status TEXT NOT NULL,
        total_amount REAL NOT NULL,
        tax_amount REAL,
        shipping_cost REAL,
        payment_method TEXT,
        payment_status TEXT,
        shipping_method TEXT,
        tracking_number TEXT,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    )
    ''')
    
    # Create order_items table
    cursor.execute('''
    CREATE TABLE order_items (
        order_item_id TEXT PRIMARY KEY,
        order_id TEXT NOT NULL,
        product_id TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        discount_percent REAL DEFAULT 0,
        line_total REAL NOT NULL,
        warranty_months INTEGER DEFAULT 0,
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    )
    ''')
    
    # Create reviews table
    cursor.execute('''
    CREATE TABLE reviews (
        review_id TEXT PRIMARY KEY,
        order_id TEXT NOT NULL,
        product_id TEXT NOT NULL,
        customer_id TEXT NOT NULL,
        rating INTEGER NOT NULL,
        review_title TEXT,
        review_text TEXT,
        review_date DATE NOT NULL,
        helpful_count INTEGER DEFAULT 0,
        verified_purchase BOOLEAN,
        rating_quality INTEGER,
        rating_value INTEGER,
        rating_shipping INTEGER,
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id),
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    )
    ''')
    
    conn.commit()
    print("✓ Database schema created successfully")
    return conn

def ingest_products(conn):
    """Ingest products from CSV"""
    df = pd.read_csv(os.path.join(CSV_DIR, "products.csv"))
    df.to_sql('products', conn, if_exists='append', index=False)
    print(f"✓ Ingested {len(df)} products")

def ingest_customers(conn):
    """Ingest customers from CSV"""
    df = pd.read_csv(os.path.join(CSV_DIR, "customers.csv"))
    df.to_sql('customers', conn, if_exists='append', index=False)
    print(f"✓ Ingested {len(df)} customers")

def ingest_orders(conn):
    """Ingest orders from CSV"""
    df = pd.read_csv(os.path.join(CSV_DIR, "orders.csv"))
    df.to_sql('orders', conn, if_exists='append', index=False)
    print(f"✓ Ingested {len(df)} orders")

def ingest_order_items(conn):
    """Ingest order items from CSV"""
    df = pd.read_csv(os.path.join(CSV_DIR, "order_items.csv"))
    df.to_sql('order_items', conn, if_exists='append', index=False)
    print(f"✓ Ingested {len(df)} order items")

def ingest_reviews(conn):
    """Ingest reviews from CSV"""
    df = pd.read_csv(os.path.join(CSV_DIR, "reviews.csv"))
    # Convert boolean string to actual boolean
    df['verified_purchase'] = df['verified_purchase'].map({'Yes': True, 'No': False})
    df.to_sql('reviews', conn, if_exists='append', index=False)
    print(f"✓ Ingested {len(df)} reviews")

def create_indexes(conn):
    """Create indexes for better query performance"""
    cursor = conn.cursor()
    
    indexes = [
        "CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON orders(customer_id)",
        "CREATE INDEX IF NOT EXISTS idx_orders_order_date ON orders(order_date)",
        "CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON order_items(order_id)",
        "CREATE INDEX IF NOT EXISTS idx_order_items_product_id ON order_items(product_id)",
        "CREATE INDEX IF NOT EXISTS idx_reviews_product_id ON reviews(product_id)",
        "CREATE INDEX IF NOT EXISTS idx_reviews_customer_id ON reviews(customer_id)",
        "CREATE INDEX IF NOT EXISTS idx_products_category ON products(category)",
        "CREATE INDEX IF NOT EXISTS idx_customers_country ON customers(country)"
    ]
    
    for index in indexes:
        cursor.execute(index)
    
    conn.commit()
    print("✓ Indexes created for performance optimization")

def verify_data(conn):
    """Verify data integrity"""
    cursor = conn.cursor()
    
    print("\n📊 Data Verification Summary:")
    print("-" * 50)
    
    # Count records in each table
    tables = ['products', 'customers', 'orders', 'order_items', 'reviews']
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"  {table.capitalize():<20}: {count:>5} records")
    
    # Data quality checks
    print("\n🔍 Data Quality Checks:")
    print("-" * 50)
    
    # Check for orphaned orders
    cursor.execute("""
        SELECT COUNT(*) FROM orders 
        WHERE customer_id NOT IN (SELECT customer_id FROM customers)
    """)
    orphaned_orders = cursor.fetchone()[0]
    print(f"  Orphaned orders: {orphaned_orders} ✓" if orphaned_orders == 0 else f"  Orphaned orders: {orphaned_orders} ✗")
    
    # Check for orphaned order items
    cursor.execute("""
        SELECT COUNT(*) FROM order_items 
        WHERE order_id NOT IN (SELECT order_id FROM orders) 
        OR product_id NOT IN (SELECT product_id FROM products)
    """)
    orphaned_items = cursor.fetchone()[0]
    print(f"  Orphaned order items: {orphaned_items} ✓" if orphaned_items == 0 else f"  Orphaned order items: {orphaned_items} ✗")
    
    # Check for orphaned reviews
    cursor.execute("""
        SELECT COUNT(*) FROM reviews 
        WHERE customer_id NOT IN (SELECT customer_id FROM customers)
        OR product_id NOT IN (SELECT product_id FROM products)
        OR order_id NOT IN (SELECT order_id FROM orders)
    """)
    orphaned_reviews = cursor.fetchone()[0]
    print(f"  Orphaned reviews: {orphaned_reviews} ✓" if orphaned_reviews == 0 else f"  Orphaned reviews: {orphaned_reviews} ✗")
    
    # Average values
    cursor.execute("SELECT AVG(price), AVG(stock_quantity) FROM products")
    avg_price, avg_stock = cursor.fetchone()
    print(f"\n  Average product price: ${avg_price:.2f}")
    print(f"  Average stock quantity: {avg_stock:.0f}")
    
    cursor.execute("SELECT AVG(total_amount) FROM orders")
    avg_order = cursor.fetchone()[0]
    print(f"  Average order value: ${avg_order:.2f}")
    
    cursor.execute("SELECT AVG(rating) FROM reviews")
    avg_rating = cursor.fetchone()[0]
    print(f"  Average review rating: {avg_rating:.2f}/5")

def main():
    """Main ingestion workflow"""
    print("🚀 Starting eCommerce Data Ingestion to SQLite")
    print("=" * 50)
    
    try:
        # Create database and schema
        conn = create_database()
        
        # Ingest data
        print("\n📥 Ingesting data...")
        print("-" * 50)
        ingest_products(conn)
        ingest_customers(conn)
        ingest_orders(conn)
        ingest_order_items(conn)
        ingest_reviews(conn)
        
        # Create indexes
        print("\n⚡ Optimizing database...")
        print("-" * 50)
        create_indexes(conn)
        
        # Verify data
        verify_data(conn)
        
        conn.close()
        
        print("\n" + "=" * 50)
        print("✅ Data ingestion completed successfully!")
        print(f"📁 Database file: {os.path.abspath(DB_FILE)}")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n❌ Error during ingestion: {str(e)}")
        raise

if __name__ == "__main__":
    main()
