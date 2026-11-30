"""Build the made-up 'ShopSense' retail database (SQLite) used by the NL-to-SQL assistant.

All names and numbers are synthetic (random with a fixed seed). No real personal data.
Run:  python code/build_db.py   ->  test-data/shopsense.db
"""
import os
import random
import sqlite3
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "test-data", "shopsense.db")
random.seed(2026)

SCHEMA = """
CREATE TABLE customers (
    customer_id   INTEGER PRIMARY KEY,
    customer_name TEXT NOT NULL,
    city          TEXT NOT NULL,
    segment       TEXT NOT NULL,          -- 'Regular' or 'Premium'
    signup_date   TEXT NOT NULL           -- YYYY-MM-DD
);
CREATE TABLE categories (
    category_id   INTEGER PRIMARY KEY,
    category_name TEXT NOT NULL
);
CREATE TABLE products (
    product_id    INTEGER PRIMARY KEY,
    product_name  TEXT NOT NULL,
    category_id   INTEGER NOT NULL REFERENCES categories(category_id),
    unit_price    REAL NOT NULL,          -- INR
    stock_qty     INTEGER NOT NULL
);
CREATE TABLE orders (
    order_id      INTEGER PRIMARY KEY,
    customer_id   INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date    TEXT NOT NULL,          -- YYYY-MM-DD
    status        TEXT NOT NULL,          -- 'Delivered', 'Cancelled', 'Pending'
    payment_mode  TEXT NOT NULL           -- 'UPI', 'Card', 'Cash'
);
CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY,
    order_id      INTEGER NOT NULL REFERENCES orders(order_id),
    product_id    INTEGER NOT NULL REFERENCES products(product_id),
    quantity      INTEGER NOT NULL,
    unit_price    REAL NOT NULL           -- price charged per unit in this order (INR)
);
"""

FIRST = ["Aarav", "Vivaan", "Aditya", "Ishaan", "Kabir", "Rohan", "Arjun", "Meera", "Ananya", "Diya",
         "Saanvi", "Kiara", "Riya", "Neha", "Pooja", "Karan", "Siddharth", "Tanvi", "Nikhil", "Sneha"]
LAST = ["Mehta", "Kapoor", "Verma", "Iyer", "Reddy", "Nair", "Joshi", "Bose", "Gill", "Rao", "Das", "Khanna"]
CITIES = ["Delhi", "Mumbai", "Bengaluru", "Pune", "Jaipur", "Lucknow", "Chennai", "Kolkata"]
CATALOG = {
    "Groceries": [("Basmati Rice 5kg", 620), ("Toor Dal 1kg", 165), ("Sunflower Oil 1L", 155), ("Atta 10kg", 480),
                  ("Green Tea 100g", 210)],
    "Personal Care": [("Herbal Shampoo", 240), ("Neem Face Wash", 150), ("Toothpaste Pack", 120), ("Body Lotion", 299)],
    "Electronics": [("Wireless Earbuds", 1999), ("Power Bank 10000mAh", 1299), ("USB-C Cable", 349),
                    ("Bluetooth Speaker", 2499), ("Smart Watch", 3499)],
    "Stationery": [("A4 Notebook", 60), ("Gel Pen Pack", 90), ("Geometry Box", 180), ("Sticky Notes", 75)],
    "Home & Kitchen": [("Steel Water Bottle", 399), ("Non-stick Pan", 899), ("Pressure Cooker 3L", 1599),
                       ("Dinner Set", 2299)],
}


def main():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    if os.path.exists(DB):
        os.remove(DB)
    con = sqlite3.connect(DB)
    con.executescript(SCHEMA)

    customers = []
    for cid in range(1, 121):
        name = f"{random.choice(FIRST)} {random.choice(LAST)}"
        signup = date(2024, 1, 1) + timedelta(days=random.randint(0, 600))
        customers.append((cid, name, random.choice(CITIES), random.choices(["Regular", "Premium"], [3, 1])[0],
                          signup.isoformat()))
    con.executemany("INSERT INTO customers VALUES (?,?,?,?,?)", customers)

    products, pid = [], 0
    for cat_id, (cat, items) in enumerate(CATALOG.items(), start=1):
        con.execute("INSERT INTO categories VALUES (?,?)", (cat_id, cat))
        for pname, price in items:
            pid += 1
            products.append((pid, pname, cat_id, float(price), random.randint(0, 150)))
    con.executemany("INSERT INTO products VALUES (?,?,?,?,?)", products)

    orders, items, item_id = [], [], 0
    for oid in range(1, 901):
        cust = random.choice(customers)
        signup = date.fromisoformat(cust[4])
        start = max(signup, date(2025, 1, 1))
        odate = start + timedelta(days=random.randint(0, (date(2025, 12, 31) - start).days))
        status = random.choices(["Delivered", "Cancelled", "Pending"], [80, 12, 8])[0]
        if odate < date(2025, 12, 15) and status == "Pending":
            status = "Delivered"
        orders.append((oid, cust[0], odate.isoformat(), status, random.choices(["UPI", "Card", "Cash"], [5, 3, 2])[0]))
        for p in random.sample(products, random.randint(1, 4)):
            item_id += 1
            charged = round(p[3] * random.choice([1, 1, 1, 0.95, 0.9]), 2)
            items.append((item_id, oid, p[0], random.randint(1, 5), charged))
    con.executemany("INSERT INTO orders VALUES (?,?,?,?,?)", orders)
    con.executemany("INSERT INTO order_items VALUES (?,?,?,?,?)", items)

    # A few rows that make "out of stock" and "never ordered" questions non-empty
    con.execute("UPDATE products SET stock_qty = 0 WHERE product_name IN ('USB-C Cable', 'Dinner Set')")
    for cid in range(121, 126):
        name = f"{random.choice(FIRST)} {random.choice(LAST)}"
        signup = date(2025, 11, 1) + timedelta(days=random.randint(0, 60))
        con.execute("INSERT INTO customers VALUES (?,?,?,?,?)",
                    (cid, name, random.choice(CITIES), "Regular", signup.isoformat()))
    con.commit()
    for t in ["customers", "categories", "products", "orders", "order_items"]:
        print(t, con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
    con.close()


if __name__ == "__main__":
    main()
