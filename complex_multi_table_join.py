import sqlite3
import os
from datetime import datetime
import json

DB_FILE = "ecommerce.db"

def execute_query(query):
    """Execute a SQL query and return results"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()
    return rows

def print_table(rows, title="Results", max_width=200):
    """Pretty print query results as a formatted table"""
    if not rows:
        print(f"No results found for: {title}")
        return
    
    print(f"\n{'='*max_width}")
    print(f"[TABLE] {title}")
    print(f"{'='*max_width}")
    
    columns = rows[0].keys()
    col_widths = {}
    
    # Calculate column widths
    for col in columns:
        col_widths[col] = max(len(col), max(len(str(row[col])) for row in rows))
        col_widths[col] = min(col_widths[col], 30)  # Cap at 30 characters
    
    # Print header
    header = " | ".join(f"{col:<{col_widths[col]}}" for col in columns)
    print(header)
    print("-" * len(header))
    
    # Print rows
    for row in rows:
        row_str = " | ".join(f"{str(row[col]):<{col_widths[col]}}" for col in columns)
        print(row_str)
    
    print(f"{'='*max_width}\n")
    
    columns = rows[0].keys()
    col_widths = {}
    
    # Calculate column widths
    for col in columns:
        col_widths[col] = max(len(col), max(len(str(row[col])) for row in rows))
        col_widths[col] = min(col_widths[col], 30)  # Cap at 30 characters
    
    # Print header
    header = " | ".join(f"{col:<{col_widths[col]}}" for col in columns)
    print(header)
    print("-" * len(header))
    
    # Print rows
    for row in rows:
        row_str = " | ".join(f"{str(row[col]):<{col_widths[col]}}" for col in columns)
        print(row_str)
    
    print(f"{'='*max_width}\n")

def export_to_csv(rows, filename, title=""):
    """Export query results to CSV file"""
    if not rows:
        print(f"No data to export for {filename}")
        return
    
    columns = rows[0].keys()
    
    with open(filename, 'w', newline='') as f:
        # Write header
        f.write(",".join(columns) + "\n")
        
        # Write rows
        for row in rows:
            values = []
            for col in columns:
                val = str(row[col]).replace(",", ";")  # Escape commas
                values.append(f'"{val}"')
            f.write(",".join(values) + "\n")
    
    print(f"[OK] Exported {len(rows)} rows to {filename}")

def complex_join_query_1():
    """
    Complex multi-table join: Orders with customer details, items, and reviews
    Shows complete order context with customer info and product reviews
    """
    query = """
    SELECT 
        o.order_id,
        c.customer_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        c.email,
        c.customer_segment,
        c.country,
        o.order_date,
        o.delivery_date,
        o.order_status,
        o.total_amount,
        o.payment_method,
        p.product_id,
        p.product_name,
        p.category,
        p.price,
        oi.quantity,
        oi.line_total,
        ROUND(oi.line_total * 100.0 / o.total_amount, 2) as item_percentage_of_order,
        COALESCE(r.rating, 'No Review') as review_rating,
        COALESCE(r.review_title, 'N/A') as review_title,
        COALESCE(r.verified_purchase, 0) as is_verified_review
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    JOIN products p ON oi.product_id = p.product_id
    LEFT JOIN reviews r ON p.product_id = r.product_id AND c.customer_id = r.customer_id
    ORDER BY o.order_date DESC, o.order_id, p.product_id
    """
    
    rows = execute_query(query)
    print_table(rows, "COMPLEX JOIN: Orders with Customers, Items, Products & Reviews")
    export_to_csv(rows, "complex_join_orders_full.csv")
    return rows

def complex_join_query_2():
    """
    Revenue analysis: Join all tables to show profitability by customer and category
    """
    query = """
    SELECT 
        c.customer_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        c.customer_segment,
        c.country,
        p.category,
        COUNT(DISTINCT o.order_id) as total_orders,
        COUNT(DISTINCT oi.order_item_id) as total_items,
        SUM(oi.quantity) as units_purchased,
        ROUND(SUM(oi.unit_price * oi.quantity), 2) as gross_revenue,
        ROUND(SUM((oi.unit_price - p.cost) * oi.quantity), 2) as profit,
        ROUND(SUM(o.tax_amount), 2) as tax_collected,
        ROUND(SUM(o.shipping_cost), 2) as shipping_costs,
        ROUND(SUM(oi.discount_percent * oi.unit_price * oi.quantity / 100), 2) as total_discounts,
        COUNT(DISTINCT r.review_id) as review_count,
        ROUND(AVG(r.rating), 2) as avg_review_rating,
        MIN(o.order_date) as first_purchase_date,
        MAX(o.order_date) as last_purchase_date
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id
    LEFT JOIN order_items oi ON o.order_id = oi.order_id
    LEFT JOIN products p ON oi.product_id = p.product_id
    LEFT JOIN reviews r ON p.product_id = r.product_id
    GROUP BY c.customer_id, p.category
    HAVING COUNT(DISTINCT o.order_id) > 0
    ORDER BY gross_revenue DESC, c.customer_id
    """
    
    rows = execute_query(query)
    print_table(rows, "PROFITABILITY ANALYSIS: Revenue, Profit & Customer Lifetime Value by Category")
    export_to_csv(rows, "profitability_analysis.csv")
    return rows

def complex_join_query_3():
    """
    Customer segmentation with purchase patterns and product preferences
    """
    query = """
    SELECT 
        c.customer_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        c.customer_segment,
        c.lifetime_value,
        c.registration_date,
        COUNT(DISTINCT o.order_id) as order_count,
        ROUND(AVG(o.total_amount), 2) as avg_order_value,
        MIN(o.order_date) as first_order_date,
        MAX(o.order_date) as last_order_date,
        SUM(oi.quantity) as total_items_purchased,
        COUNT(DISTINCT r.review_id) as reviews_written,
        SUM(CASE WHEN r.verified_purchase = 1 THEN 1 ELSE 0 END) as verified_reviews,
        ROUND(AVG(r.rating), 2) as avg_rating_given
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id
    LEFT JOIN order_items oi ON o.order_id = oi.order_id
    LEFT JOIN products p ON oi.product_id = p.product_id
    LEFT JOIN reviews r ON c.customer_id = r.customer_id
    GROUP BY c.customer_id
    ORDER BY c.lifetime_value DESC
    """
    
    rows = execute_query(query)
    print_table(rows, "CUSTOMER SEGMENTATION: Profiles with Purchase Patterns & Preferences")
    export_to_csv(rows, "customer_segmentation.csv")
    return rows

def complex_join_query_4():
    """
    Product performance: Sales, reviews, inventory, and profitability
    """
    query = """
    SELECT 
        p.product_id,
        p.product_name,
        p.category,
        p.subcategory,
        p.price,
        p.cost,
        ROUND((p.price - p.cost), 2) as profit_per_unit,
        ROUND(((p.price - p.cost) / p.price) * 100, 2) as profit_margin_percent,
        p.stock_quantity,
        COUNT(DISTINCT oi.order_id) as orders_sold,
        SUM(oi.quantity) as total_quantity_sold,
        ROUND(SUM(oi.line_total), 2) as total_revenue,
        ROUND(SUM((p.price - p.cost) * oi.quantity), 2) as total_profit,
        COUNT(DISTINCT r.review_id) as review_count,
        ROUND(AVG(r.rating), 2) as avg_rating,
        MIN(r.rating) as min_rating,
        MAX(r.rating) as max_rating,
        SUM(CASE WHEN r.verified_purchase = 1 THEN 1 ELSE 0 END) as verified_reviews,
        COUNT(DISTINCT c.customer_id) as unique_customers,
        ROUND(SUM(oi.quantity) * 1.0 / (SELECT SUM(quantity) FROM order_items) * 100, 2) as market_share_percent
    FROM products p
    LEFT JOIN order_items oi ON p.product_id = oi.product_id
    LEFT JOIN orders o ON oi.order_id = o.order_id
    LEFT JOIN customers c ON o.customer_id = c.customer_id
    LEFT JOIN reviews r ON p.product_id = r.product_id
    GROUP BY p.product_id
    ORDER BY total_profit DESC
    """
    
    rows = execute_query(query)
    print_table(rows, "PRODUCT PERFORMANCE: Sales, Reviews, Profitability & Market Share")
    export_to_csv(rows, "product_performance.csv")
    return rows

def complex_join_query_5():
    """
    Monthly/temporal analysis: Orders by date with customer and product details
    """
    query = """
    SELECT 
        strftime('%Y-%m', o.order_date) as order_month,
        COUNT(DISTINCT o.order_id) as orders,
        COUNT(DISTINCT c.customer_id) as unique_customers,
        SUM(oi.quantity) as items_sold,
        ROUND(SUM(o.total_amount), 2) as total_revenue,
        ROUND(SUM((oi.unit_price - p.cost) * oi.quantity), 2) as total_profit,
        ROUND(AVG(o.total_amount), 2) as avg_order_value,
        COUNT(DISTINCT CASE WHEN o.order_status = 'Delivered' THEN o.order_id END) as delivered_orders,
        COUNT(DISTINCT CASE WHEN o.order_status = 'In Transit' THEN o.order_id END) as in_transit_orders,
        COUNT(DISTINCT CASE WHEN o.order_status = 'Processing' THEN o.order_id END) as processing_orders,
        ROUND(COUNT(DISTINCT CASE WHEN o.order_status = 'Delivered' THEN o.order_id END) * 100.0 / COUNT(DISTINCT o.order_id), 2) as delivery_rate,
        COUNT(DISTINCT r.review_id) as total_reviews,
        ROUND(AVG(r.rating), 2) as avg_review_rating
    FROM orders o
    LEFT JOIN customers c ON o.customer_id = c.customer_id
    LEFT JOIN order_items oi ON o.order_id = oi.order_id
    LEFT JOIN products p ON oi.product_id = p.product_id
    LEFT JOIN reviews r ON p.product_id = r.product_id
    GROUP BY strftime('%Y-%m', o.order_date)
    ORDER BY order_month DESC
    """
    
    rows = execute_query(query)
    print_table(rows, "TEMPORAL ANALYSIS: Monthly Order Trends with Revenue & Customer Metrics")
    export_to_csv(rows, "temporal_analysis.csv")
    return rows

def complex_join_query_6():
    """
    Regional analysis: Geographic performance with customer and order data
    """
    query = """
    SELECT 
        c.country,
        c.state,
        COUNT(DISTINCT c.customer_id) as total_customers,
        COUNT(DISTINCT CASE WHEN c.customer_segment = 'VIP' THEN c.customer_id END) as vip_customers,
        COUNT(DISTINCT CASE WHEN c.customer_segment = 'Premium' THEN c.customer_id END) as premium_customers,
        COUNT(DISTINCT CASE WHEN c.customer_segment = 'Standard' THEN c.customer_id END) as standard_customers,
        COUNT(DISTINCT o.order_id) as total_orders,
        ROUND(SUM(o.total_amount), 2) as total_revenue,
        ROUND(AVG(o.total_amount), 2) as avg_order_value,
        ROUND(SUM((oi.unit_price - p.cost) * oi.quantity), 2) as total_profit,
        SUM(oi.quantity) as total_items_sold,
        COUNT(DISTINCT r.review_id) as review_count,
        ROUND(AVG(r.rating), 2) as avg_customer_rating,
        MAX(o.order_date) as most_recent_order,
        ROUND(SUM(o.total_amount) / COUNT(DISTINCT c.customer_id), 2) as revenue_per_customer
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id
    LEFT JOIN order_items oi ON o.order_id = oi.order_id
    LEFT JOIN products p ON oi.product_id = p.product_id
    LEFT JOIN reviews r ON c.customer_id = r.customer_id
    GROUP BY c.country, c.state
    ORDER BY total_revenue DESC, c.country
    """
    
    rows = execute_query(query)
    print_table(rows, "REGIONAL ANALYSIS: Geographic Performance & Customer Distribution")
    export_to_csv(rows, "regional_analysis.csv")
    return rows

def summary_statistics():
    """Generate overall business statistics"""
    query = """
    SELECT 
        'Total Orders' as metric,
        COUNT(DISTINCT o.order_id) as value
    FROM orders o
    UNION ALL
    SELECT 'Total Customers', COUNT(DISTINCT c.customer_id)
    FROM customers c
    UNION ALL
    SELECT 'Total Products', COUNT(DISTINCT p.product_id)
    FROM products p
    UNION ALL
    SELECT 'Total Revenue', ROUND(SUM(o.total_amount), 2)
    FROM orders o
    UNION ALL
    SELECT 'Total Items Sold', SUM(oi.quantity)
    FROM order_items oi
    UNION ALL
    SELECT 'Average Order Value', ROUND(AVG(o.total_amount), 2)
    FROM orders o
    UNION ALL
    SELECT 'Total Profit', ROUND(SUM((oi.unit_price - p.cost) * oi.quantity), 2)
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    UNION ALL
    SELECT 'Average Review Rating', ROUND(AVG(r.rating), 2)
    FROM reviews r
    UNION ALL
    SELECT 'Total Reviews', COUNT(DISTINCT r.review_id)
    FROM reviews r
    UNION ALL
    SELECT 'Avg Customer Lifetime Value', ROUND(AVG(c.lifetime_value), 2)
    FROM customers c
    """
    
    rows = execute_query(query)
    
    print("\n" + "="*60)
    print("BUSINESS SUMMARY STATISTICS")
    print("="*60)
    
    for row in rows:
        print(f"  {row['metric']:<35} {row['value']:>20}")
    
    print("="*60 + "\n")
    
    return rows

def generate_comprehensive_report():
    """Generate a comprehensive business report with all queries"""
    print("\n" + "="*200)
    print("COMPREHENSIVE ECOMMERCE BUSINESS REPORT")
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*200)
    
    # Summary statistics
    summary_statistics()
    
    # Complex joins
    print("\n" + "="*200)
    print("EXECUTING COMPLEX MULTI-TABLE JOINS")
    print("="*200)
    
    complex_join_query_1()
    complex_join_query_2()
    complex_join_query_3()
    complex_join_query_4()
    complex_join_query_5()
    complex_join_query_6()
    
    print("="*200)
    print("REPORT GENERATION COMPLETE!")
    print("="*200)
    print("\nOUTPUT FILES GENERATED:")
    print("   - complex_join_orders_full.csv")
    print("   - profitability_analysis.csv")
    print("   - customer_segmentation.csv")
    print("   - product_performance.csv")
    print("   - temporal_analysis.csv")
    print("   - regional_analysis.csv")
    print("\n")

if __name__ == "__main__":
    if not os.path.exists(DB_FILE):
        print(f"❌ Database file not found: {DB_FILE}")
        print("Please run ingest_to_sqlite.py first.")
    else:
        generate_comprehensive_report()
