import sqlite3
import os

DB_FILE = "ecommerce.db"

def execute_query(query):
    """Execute a SQL query and display results"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    cursor = conn.cursor()
    cursor.execute(query)
    
    rows = cursor.fetchall()
    return rows

def print_results(rows, title="Query Results"):
    """Pretty print query results"""
    if not rows:
        print("No results found.")
        return
    
    print(f"\n{'='*80}")
    print(f"📊 {title}")
    print(f"{'='*80}")
    
    # Get column names
    columns = rows[0].keys()
    
    # Print header
    header = " | ".join(f"{col:<20}" for col in columns)
    print(header)
    print("-" * len(header))
    
    # Print rows
    for row in rows:
        row_str = " | ".join(f"{str(row[col]):<20}" for col in columns)
        print(row_str)
    
    print(f"{'='*80}\n")

def query_1():
    """Join orders with customers and show order details"""
    query = """
    SELECT 
        o.order_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        c.email,
        o.order_date,
        o.total_amount,
        o.order_status,
        o.payment_method
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    ORDER BY o.order_date DESC
    LIMIT 10
    """
    rows = execute_query(query)
    print_results(rows, "Recent Orders with Customer Details")

def query_2():
    """Top products by total quantity ordered"""
    query = """
    SELECT 
        p.product_id,
        p.product_name,
        p.category,
        SUM(oi.quantity) as total_quantity,
        COUNT(DISTINCT oi.order_id) as num_orders,
        ROUND(AVG(p.rating), 2) as avg_rating,
        p.stock_quantity
    FROM products p
    LEFT JOIN order_items oi ON p.product_id = oi.product_id
    GROUP BY p.product_id
    ORDER BY total_quantity DESC
    LIMIT 10
    """
    rows = execute_query(query)
    print_results(rows, "Top 10 Products by Quantity Ordered")

def query_3():
    """Customer spending analysis"""
    query = """
    SELECT 
        c.customer_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        c.customer_segment,
        c.country,
        COUNT(o.order_id) as num_orders,
        ROUND(SUM(o.total_amount), 2) as total_spending,
        ROUND(AVG(o.total_amount), 2) as avg_order_value,
        c.lifetime_value
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id
    GROUP BY c.customer_id
    ORDER BY total_spending DESC
    """
    rows = execute_query(query)
    print_results(rows, "Customer Spending Analysis")

def query_4():
    """Order items breakdown with product and review information"""
    query = """
    SELECT 
        oi.order_item_id,
        o.order_id,
        p.product_name,
        oi.quantity,
        oi.unit_price,
        oi.discount_percent,
        oi.line_total,
        ROUND(AVG(r.rating), 1) as avg_review_rating
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.order_id
    JOIN products p ON oi.product_id = p.product_id
    LEFT JOIN reviews r ON p.product_id = r.product_id
    GROUP BY oi.order_item_id
    ORDER BY o.order_date DESC
    LIMIT 15
    """
    rows = execute_query(query)
    print_results(rows, "Order Items with Reviews")

def query_5():
    """Revenue analysis by category"""
    query = """
    SELECT 
        p.category,
        p.subcategory,
        COUNT(DISTINCT oi.order_id) as orders,
        SUM(oi.quantity) as units_sold,
        ROUND(SUM(oi.line_total), 2) as revenue,
        ROUND(SUM(oi.line_total) - SUM(p.cost * oi.quantity), 2) as profit,
        ROUND(AVG(p.rating), 2) as avg_rating
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    GROUP BY p.category, p.subcategory
    ORDER BY revenue DESC
    """
    rows = execute_query(query)
    print_results(rows, "Revenue Analysis by Category")

def query_6():
    """High-value customers (VIP and Premium segments)"""
    query = """
    SELECT 
        c.customer_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        c.customer_segment,
        c.country,
        c.city,
        COUNT(o.order_id) as total_orders,
        ROUND(SUM(o.total_amount), 2) as total_spent,
        o.order_date as last_order_date
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id
    WHERE c.customer_segment IN ('VIP', 'Premium')
    GROUP BY c.customer_id, o.order_date
    ORDER BY total_spent DESC
    """
    rows = execute_query(query)
    print_results(rows, "High-Value Customers (VIP & Premium)")

def query_7():
    """Top-rated products with verified reviews"""
    query = """
    SELECT 
        p.product_id,
        p.product_name,
        p.price,
        COUNT(r.review_id) as review_count,
        ROUND(AVG(r.rating), 2) as avg_rating,
        SUM(CASE WHEN r.verified_purchase = 1 THEN 1 ELSE 0 END) as verified_reviews,
        MAX(r.review_date) as latest_review_date
    FROM products p
    LEFT JOIN reviews r ON p.product_id = r.product_id
    GROUP BY p.product_id
    HAVING review_count > 0
    ORDER BY avg_rating DESC, review_count DESC
    """
    rows = execute_query(query)
    print_results(rows, "Top-Rated Products with Reviews")

def query_8():
    """Order status summary"""
    query = """
    SELECT 
        order_status,
        COUNT(*) as order_count,
        ROUND(AVG(total_amount), 2) as avg_order_value,
        MIN(order_date) as earliest_order,
        MAX(order_date) as latest_order
    FROM orders
    GROUP BY order_status
    ORDER BY order_count DESC
    """
    rows = execute_query(query)
    print_results(rows, "Order Status Summary")

def main():
    """Run all sample queries"""
    if not os.path.exists(DB_FILE):
        print(f"❌ Database file not found: {DB_FILE}")
        print("Please run ingest_to_sqlite.py first to create the database.")
        return
    
    print("\n" + "="*80)
    print("🔍 ECOMMERCE DATABASE QUERY EXAMPLES")
    print("="*80)
    
    queries = [
        ("Query 1: Recent Orders with Customer Details", query_1),
        ("Query 2: Top Products by Quantity Ordered", query_2),
        ("Query 3: Customer Spending Analysis", query_3),
        ("Query 4: Order Items with Reviews", query_4),
        ("Query 5: Revenue Analysis by Category", query_5),
        ("Query 6: High-Value Customers", query_6),
        ("Query 7: Top-Rated Products", query_7),
        ("Query 8: Order Status Summary", query_8),
    ]
    
    for title, query_func in queries:
        try:
            query_func()
        except Exception as e:
            print(f"❌ Error executing query: {str(e)}\n")
    
    print("\n" + "="*80)
    print("✅ Query examples completed!")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()
