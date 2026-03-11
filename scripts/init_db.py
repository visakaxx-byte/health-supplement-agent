"""Initialize SQLite database with health supplement data."""
import sqlite3
import os
from pathlib import Path

# Database path
DB_DIR = Path(__file__).parent.parent / "customer_support_chat" / "data"
DB_PATH = DB_DIR / "health_supplement.db"

def init_database():
    """Create tables and populate with sample data."""
    DB_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create products table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        ingredients TEXT NOT NULL,
        benefits TEXT NOT NULL,
        dosage TEXT,
        warnings TEXT,
        price REAL NOT NULL,
        stock_status TEXT NOT NULL,
        description TEXT NOT NULL
    )
    """)

    # Create orders table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        order_date TEXT NOT NULL,
        status TEXT NOT NULL,
        total_amount REAL NOT NULL
    )
    """)

    # Create order_items table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
        item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        price REAL NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    )
    """)

    # Create memberships table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS memberships (
        user_id INTEGER PRIMARY KEY,
        tier TEXT NOT NULL,
        points INTEGER NOT NULL,
        join_date TEXT NOT NULL
    )
    """)

    # Insert sample products
    products = [
        ("Omega-3 Fish Oil", "Supplements", "Fish Oil, EPA, DHA",
         "Supports heart health and brain function", "Take 2 softgels daily with meals",
         "Consult physician if pregnant or on blood thinners", 29.99, "In Stock",
         "High-quality omega-3 fatty acids from wild-caught fish"),
        ("Vitamin D3", "Vitamins", "Cholecalciferol 5000 IU",
         "Supports bone health and immune system", "Take 1 capsule daily",
         "Do not exceed recommended dose", 19.99, "In Stock",
         "Essential vitamin for calcium absorption and immune function"),
        ("Probiotic Complex", "Digestive Health", "10 Billion CFU, 10 Strains",
         "Supports digestive health and gut flora", "Take 1 capsule daily on empty stomach",
         "Keep refrigerated after opening", 34.99, "In Stock",
         "Multi-strain probiotic formula for optimal gut health"),
        ("Collagen Peptides", "Beauty", "Hydrolyzed Collagen Type I & III",
         "Supports skin elasticity and joint health", "Mix 1 scoop in beverage daily",
         "Not suitable for vegetarians", 39.99, "Low Stock",
         "Grass-fed bovine collagen for skin, hair, and nails"),
        ("Magnesium Glycinate", "Minerals", "Magnesium 400mg",
         "Supports muscle relaxation and sleep quality", "Take 2 capsules before bedtime",
         "May cause drowsiness", 24.99, "In Stock",
         "Highly absorbable form of magnesium for better sleep"),
    ]

    cursor.executemany("""
    INSERT INTO products (name, category, ingredients, benefits, dosage, warnings, price, stock_status, description)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, products)

    # Insert sample orders
    orders = [
        (1, "2026-03-01", "Delivered", 59.98),
        (1, "2026-03-05", "Shipped", 34.99),
        (2, "2026-03-08", "Processing", 89.97),
    ]

    cursor.executemany("""
    INSERT INTO orders (user_id, order_date, status, total_amount)
    VALUES (?, ?, ?, ?)
    """, orders)

    # Insert sample order items
    order_items = [
        (1, 1, 1, 29.99),
        (1, 2, 1, 29.99),
        (2, 3, 1, 34.99),
        (3, 1, 1, 29.99),
        (3, 2, 1, 29.99),
        (3, 3, 1, 29.99),
    ]

    cursor.executemany("""
    INSERT INTO order_items (order_id, product_id, quantity, price)
    VALUES (?, ?, ?, ?)
    """, order_items)

    # Insert sample memberships
    memberships = [
        (1, "Gold", 1250, "2025-01-15"),
        (2, "Silver", 450, "2025-06-20"),
    ]

    cursor.executemany("""
    INSERT INTO memberships (user_id, tier, points, join_date)
    VALUES (?, ?, ?, ?)
    """, memberships)

    conn.commit()
    conn.close()

    print(f"Database initialized at {DB_PATH}")
    print("Sample data inserted successfully")

if __name__ == "__main__":
    init_database()
