# Ecommerce Dataset & Analysis Project

A comprehensive ecommerce data pipeline project that generates realistic datasets, ingests them into SQLite, and performs advanced multi-table join queries for business analytics.

## Project Overview

This project demonstrates a complete end-to-end data workflow with 4 major steps:
1. Generate detailed ecommerce datasets
2. Ingest data into SQLite database
3. Execute complex multi-table queries
4. Export analysis results to CSV

---

## Step 1: Generate Ecommerce Dataset

### Description
Generate 5 comprehensive CSV files with detailed, realistic ecommerce data spanning products, customers, orders, order items, and reviews.

### Files Generated

#### 1. **products.csv** (20 products)
Master product catalog with detailed specifications:
- **Columns**: product_id, product_name, category, subcategory, price, cost, stock_quantity, rating, weight, dimensions, SKU, barcode
- **Categories**: Electronics, Fashion, Food & Beverages, Home & Kitchen, Books
- **Price Range**: $18.99 - $2,499.99
- **Sample Records**: iPhone 14 Pro Max, Samsung Galaxy S23 Ultra, Nike Air Max 90, Sony Headphones, Dell XPS 15

#### 2. **customers.csv** (20 customers)
Customer master data with geographic and segmentation info:
- **Columns**: customer_id, first_name, last_name, email, address, city, state, country, zip_code, phone, segment, lifetime_value, registration_date
- **Countries**: US, UK, China, Spain, Germany, France, Italy, Japan, India, Brazil, Sweden
- **Segments**: VIP, Premium, Standard
- **Lifetime Value Range**: $2,156 - $45,678
- **Sample Records**: Global customers across 11 countries

#### 3. **orders.csv** (30 orders)
Transaction records spanning January-March 2023:
- **Columns**: order_id, customer_id, order_date, delivery_date, order_status, total_amount, tax, shipping, payment_method, tracking_number
- **Status Distribution**: 28 Delivered, 1 In Transit, 1 Processing
- **Order Value Range**: $649.99 - $5,499.95
- **Payment Methods**: Credit Card, Debit Card, Bank Transfer, Digital Wallet, WeChat Pay, UPI, SEPA Transfer, Premium Account Credit

#### 4. **order_items.csv** (96 order line items)
Line-item detail for all orders:
- **Columns**: order_item_id, order_id, product_id, quantity, unit_price, discount_percent, line_total, warranty_months
- **Discount Range**: 0-20%
- **Warranty Coverage**: 0-36 months
- **Relationships**: Links orders to products with pricing and warranty details

#### 5. **reviews.csv** (30 customer reviews)
Detailed customer reviews and multi-dimensional ratings:
- **Columns**: review_id, customer_id, product_id, order_id, rating, review_title, review_text, rating_quality, rating_value, rating_shipping, verified_purchase, helpful_count
- **Rating Scale**: 1-5 stars
- **Average Rating**: 4.77/5
- **Verified Purchases**: Mix of verified and unverified reviews

### Key Metrics
- **Total Products**: 20
- **Total Customers**: 20
- **Total Orders**: 30
- **Total Order Items**: 96
- **Total Reviews**: 30
- **Total Records**: 176

---

## Step 2: Ingest Data into SQLite

### Description
Create a normalized SQLite database schema and ingest all CSV data with validation, indexing, and data quality checks.

### Database File
**ecommerce.db** - SQLite database containing normalized schema

### Schema Design

#### Tables Created

1. **products** (20 records)
   - Columns: product_id, product_name, category, subcategory, price, cost, stock_quantity, rating
   - Primary Key: product_id
   - Indexes: category

2. **customers** (20 records)
   - Columns: customer_id, first_name, last_name, email, country, segment, lifetime_value
   - Primary Key: customer_id
   - Indexes: country

3. **orders** (30 records)
   - Columns: order_id, customer_id, order_date, delivery_date, order_status, total_amount, tax, shipping, payment_method
   - Primary Key: order_id
   - Foreign Key: customer_id → customers(customer_id)
   - Indexes: customer_id, order_date

4. **order_items** (96 records)
   - Columns: order_item_id, order_id, product_id, quantity, unit_price, discount_percent, line_total, warranty_months
   - Primary Key: order_item_id
   - Foreign Keys: order_id → orders(order_id), product_id → products(product_id)
   - Indexes: order_id, product_id

5. **reviews** (30 records)
   - Columns: review_id, customer_id, product_id, order_id, rating, review_title, review_text, rating_quality, rating_value, rating_shipping, verified_purchase
   - Primary Key: review_id
   - Foreign Keys: customer_id → customers(customer_id), product_id → products(product_id), order_id → orders(order_id)
   - Indexes: product_id, customer_id

### Ingestion Process (ingest_to_sqlite.py)

**Key Functions**:
- `create_database()`: Creates normalized schema with foreign keys
- `ingest_products()`: Loads products.csv (20 records)
- `ingest_customers()`: Loads customers.csv (20 records)
- `ingest_orders()`: Loads orders.csv (30 records)
- `ingest_order_items()`: Loads order_items.csv (96 records)
- `ingest_reviews()`: Loads reviews.csv (30 records)
- `create_indexes()`: Creates 8 strategic indexes for performance optimization
- `verify_data()`: Validates data integrity and orphaned records

### Data Quality Validation
- ✓ Foreign key relationship verification
- ✓ Orphaned record detection
- ✓ Data type validation
- ✓ Row count verification for each table
- ✓ Calculation of aggregate metrics

### Database Statistics
- **Total Records Ingested**: 176
- **Database File Size**: ~200 KB
- **Total Revenue in Database**: $55,049.42
- **Total Profit in Database**: $23,653.03
- **Average Order Value**: $1,834.98
- **Average Review Rating**: 4.77/5

---

## Step 3: Execute Complex Multi-Table Queries

### Description
Run 6 advanced SQL queries that join 5-7 tables together to extract comprehensive business insights from the database.

### Query Implementation (complex_multi_table_join.py)

#### Query 1: Orders with Complete Details
**Purpose**: Full order view with customers, items, products, and reviews

**Tables Joined**: orders, customers, order_items, products, reviews (5 tables)

**Key Metrics**:
- Order ID, Customer Info, Order Status, Payment Method
- Product Details, Quantity, Line Total, Item Percentage
- Review Rating, Review Title, Verified Purchase Status

**Output**: complex_join_orders_full.csv (95 rows)

---

#### Query 2: Profitability Analysis by Category
**Purpose**: Revenue, profit & customer lifetime value analysis by customer and category

**Tables Joined**: customers, orders, order_items, products, reviews (5 tables)

**Key Metrics**:
- Total Orders, Total Items, Units Purchased
- Gross Revenue, Profit, Tax Collected
- Shipping Costs, Total Discounts
- Review Count, Average Review Rating
- First/Last Purchase Dates

**Output**: profitability_analysis.csv (54 rows)

---

#### Query 3: Customer Segmentation
**Purpose**: Customer profiles with purchase patterns and behavioral metrics

**Tables Joined**: customers, orders, order_items, products, reviews (5 tables)

**Key Metrics**:
- Customer ID, Name, Segment (VIP/Premium/Standard)
- Lifetime Value, Registration Date
- Order Count, Average Order Value
- Total Items Purchased, Reviews Written
- Verified Reviews, Average Rating Given

**Output**: customer_segmentation.csv (20 rows)

---

#### Query 4: Product Performance
**Purpose**: Sales, reviews, profitability & market share analysis for each product

**Tables Joined**: products, order_items, orders, customers, reviews (5 tables)

**Key Metrics**:
- Product ID, Name, Category, Subcategory
- Price, Cost, Profit Per Unit, Profit Margin %
- Stock Quantity, Orders Sold, Total Quantity Sold
- Total Revenue, Total Profit
- Review Count, Average Rating (Min/Max)
- Verified Reviews, Unique Customers
- Market Share Percentage

**Output**: product_performance.csv (20 rows)

---

#### Query 5: Temporal Analysis - Monthly Trends
**Purpose**: Monthly order trends with revenue and customer metrics

**Tables Joined**: orders, customers, order_items, products, reviews (5 tables)

**Key Metrics**:
- Order Month (Year-Month)
- Orders Count, Unique Customers
- Items Sold, Total Revenue, Total Profit
- Average Order Value
- Delivered Orders, In Transit Orders, Processing Orders
- Delivery Rate %
- Total Reviews, Average Review Rating

**Output**: temporal_analysis.csv (3 rows - Jan, Feb, Mar 2023)

---

#### Query 6: Regional Analysis
**Purpose**: Geographic performance and customer distribution by country and state

**Tables Joined**: customers, orders, order_items, products, reviews (6 tables)

**Key Metrics**:
- Country, State
- Total Customers (by segment: VIP, Premium, Standard)
- Total Orders, Total Revenue
- Average Order Value, Total Profit
- Total Items Sold
- Review Count, Average Customer Rating
- Most Recent Order Date
- Revenue Per Customer

**Output**: regional_analysis.csv (20 rows - One per country/state combination)

---

### Query Execution Features
- **Multi-Level Joins**: 5-7 tables per query using INNER, LEFT, and multiple JOIN types
- **Complex Aggregations**: GROUP BY with CASE WHEN for conditional counts
- **Calculated Fields**: Profit margins, market share %, delivery rates, percentages
- **Data Preservation**: LEFT JOINs to keep non-matched records
- **Performance**: Strategic GROUP BY on different dimensions (customer, product, temporal, geographic)

---

## Step 4: Export Analysis Results to CSV

### Description
All 6 queries automatically export their results to CSV files for further analysis in spreadsheets, BI tools, or data visualization platforms.

### Generated CSV Files

| File Name | Rows | Purpose |
|-----------|------|---------|
| complex_join_orders_full.csv | 95 | Complete order details with all related data |
| profitability_analysis.csv | 54 | Financial analysis by customer and category |
| customer_segmentation.csv | 20 | Customer profiles and purchase patterns |
| product_performance.csv | 20 | Product sales, ratings, and profitability |
| temporal_analysis.csv | 3 | Monthly trends and seasonal patterns |
| regional_analysis.csv | 20 | Geographic performance metrics |

**Total Rows Exported**: 222 records

### Export Process
- Automatic CSV generation for each query result
- UTF-8 encoding for special characters
- Headers included with descriptive column names
- All numeric fields properly formatted
- Null values handled gracefully (displayed as empty or "None")

### Usage Examples
- Import into Excel or Google Sheets for pivot tables
- Load into Tableau or Power BI for dashboards
- Process with Python pandas for further analysis
- Upload to data warehouses for business intelligence

---

## Project Files Structure

```
cursor-ecom-project/
├── README.md                          # This file
├── products.csv                       # 20 products master data
├── customers.csv                      # 20 customers master data
├── orders.csv                         # 30 orders transaction data
├── order_items.csv                    # 96 order line items
├── reviews.csv                        # 30 customer reviews
├── ecommerce.db                       # SQLite database (all 5 tables)
├── ingest_to_sqlite.py               # Step 2: Data ingestion script
├── query_database.py                 # Sample query examples
├── complex_multi_table_join.py       # Step 3: Main query script
├── complex_join_orders_full.csv      # Query 1 output (95 rows)
├── profitability_analysis.csv        # Query 2 output (54 rows)
├── customer_segmentation.csv         # Query 3 output (20 rows)
├── product_performance.csv           # Query 4 output (20 rows)
├── temporal_analysis.csv             # Query 5 output (3 rows)
└── regional_analysis.csv             # Query 6 output (20 rows)
```

---

## Key Business Insights

### Overall Metrics
- **Total Revenue**: $55,049.42
- **Total Profit**: $23,653.03
- **Average Profit Margin**: ~43%
- **Total Orders**: 30
- **Average Order Value**: $1,834.98
- **Delivery Success Rate**: 96.67%
- **Average Customer Review Rating**: 4.77/5

### Top Performers
- **Top Product**: iPhone 14 Pro Max (44.59% market share, $76,439.34 revenue)
- **Top Customer (by LTV)**: Anna Mueller (VIP, $45,678.90)
- **Highest Profit Margin**: Organic Green Tea (67.99%)
- **Best Reviewed Product**: Multiple products with 5.0 rating

### Geographic Insights
- **Largest Revenue Region**: United Kingdom (80,699.49)
- **Customer Distribution**: 11 countries across 4 continents
- **Top Segment**: Premium customers with strong purchase patterns

### Seasonal Trends
- **Jan 2023**: 10 orders, $137,848.73 revenue
- **Feb 2023**: 11 orders, $183,898.32 revenue (peak)
- **Mar 2023**: 9 orders, $107,548.95 revenue

---

## How to Run

### Prerequisites
- Python 3.7+
- Required Libraries: pandas, sqlite3 (built-in)

### Execution Steps

**1. Generate Datasets** (One-time, or if you need fresh data)
```bash
# Datasets are already generated as CSV files
# To regenerate, modify the data generation script
```

**2. Ingest Data into Database**
```bash
python ingest_to_sqlite.py
```
Output: Creates/updates `ecommerce.db` with all 5 tables

**3. Run Complex Queries & Export Results**
```bash
python complex_multi_table_join.py
```
Output: Displays query results and generates 6 CSV files

**4. Analyze Results**
- Open generated CSV files in Excel, Sheets, or Tableau
- Import into Python pandas for further processing
- Create dashboards and visualizations

---

## Technical Details

### Database Schema
- **Type**: SQLite 3
- **Foreign Keys**: Enabled for referential integrity
- **Indexes**: 8 strategic indexes for query performance
- **Relationships**: Normalized schema (3NF - Third Normal Form)

### Query Technology
- **Language**: SQL with advanced JOIN techniques
- **Aggregations**: Complex GROUP BY with CASE WHEN logic
- **Performance**: Optimized with indexed columns
- **Export**: Pandas DataFrames to CSV

### Data Quality
- Foreign key constraints enforced
- Orphaned record detection
- Data type validation
- Referential integrity checks

---

## Future Enhancements

Potential expansions for this project:
- Add product inventory management
- Implement customer RFM (Recency, Frequency, Monetary) analysis
- Create predictive models for customer lifetime value
- Build interactive dashboards with Tableau/Power BI
- Implement ETL pipeline for real-time data updates
- Add more product categories and seasonal data
- Integrate payment gateway data
- Build recommendation engine

---

## Author Notes

This project demonstrates:
- ✓ Realistic ecommerce data generation
- ✓ Database design and normalization
- ✓ Complex SQL query techniques
- ✓ Multi-table JOIN operations
- ✓ Data aggregation and analysis
- ✓ Business intelligence reporting
- ✓ Data export for downstream analysis

---

## License

This project is provided for educational and demonstration purposes.

---

## Contact

For questions or improvements, please reach out.

**Project Created**: November 2025
**Last Updated**: November 14, 2025
