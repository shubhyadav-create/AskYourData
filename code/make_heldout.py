"""Held-out test set (test-data/test_set_heldout.json): 10 harder questions written AFTER the final prompts were
fixed and never used to tune any prompt. Used only for the Milestone 3 evaluation."""
import json
import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REV = "SUM(oi.quantity * oi.unit_price)"
DELIV = "FROM order_items oi JOIN orders o ON o.order_id = oi.order_id "

T = [
 ("H01", "Which product had the biggest drop in revenue from October 2025 to November 2025?", "Edge", "sql",
  "SELECT p.product_name FROM order_items oi JOIN orders o ON o.order_id = oi.order_id "
  "JOIN products p ON p.product_id = oi.product_id WHERE o.status = 'Delivered' GROUP BY p.product_id "
  "ORDER BY SUM(CASE WHEN o.order_date LIKE '2025-11%' THEN oi.quantity * oi.unit_price ELSE 0 END) - "
  "SUM(CASE WHEN o.order_date LIKE '2025-10%' THEN oi.quantity * oi.unit_price ELSE 0 END) ASC LIMIT 1"),
 ("H02", "What percentage of revenue comes from Premium customers?", "Normal", "sql",
  "SELECT ROUND(100.0 * SUM(CASE WHEN c.segment = 'Premium' THEN oi.quantity * oi.unit_price END) / "
  f"{REV}, 2) {DELIV}JOIN customers c ON c.customer_id = o.customer_id WHERE o.status = 'Delivered'"),
 ("H03", "Show the revenue of each month in 2025 and how much it changed from the previous month.", "Edge", "sql",
  "SELECT m, rev, ROUND(rev - LAG(rev) OVER (ORDER BY m), 2) FROM (SELECT strftime('%Y-%m', o.order_date) AS m, "
  f"ROUND({REV}, 2) AS rev {DELIV}WHERE o.status = 'Delivered' AND o.order_date LIKE '2025-%' GROUP BY m)"),
 ("H04", "How many customers placed at least one order in every quarter of 2025?", "Edge", "sql",
  "SELECT COUNT(*) FROM (SELECT customer_id FROM orders WHERE order_date LIKE '2025-%' GROUP BY customer_id "
  "HAVING COUNT(DISTINCT (CAST(strftime('%m', order_date) AS INT) + 2) / 3) = 4)"),
 ("H05", "On average, how many days pass between a customer signing up and their first order?", "Normal", "sql",
  "SELECT ROUND(AVG(julianday(f) - julianday(c.signup_date)), 2) FROM customers c JOIN "
  "(SELECT customer_id, MIN(order_date) AS f FROM orders GROUP BY customer_id) x ON x.customer_id = c.customer_id"),
 ("H06", "Which city has the highest order cancellation rate?", "Normal", "sql",
  "SELECT c.city FROM orders o JOIN customers c ON c.customer_id = o.customer_id GROUP BY c.city "
  "ORDER BY 1.0 * SUM(o.status = 'Cancelled') / COUNT(*) DESC LIMIT 1"),
 ("H07", "List the top 2 products by revenue in each category.", "Edge", "sql",
  "SELECT category_name, product_name FROM (SELECT c.category_name, p.product_name, ROW_NUMBER() OVER "
  f"(PARTITION BY c.category_id ORDER BY {REV} DESC) AS rn {DELIV}JOIN products p ON p.product_id = oi.product_id "
  "JOIN categories c ON c.category_id = p.category_id WHERE o.status = 'Delivered' GROUP BY p.product_id) "
  "WHERE rn <= 2"),
 ("H08", "What is the profit margin on Electronics?", "Edge", "refuse", None),
 ("H09", "Mumbai waale premium customers ne total kitna kharcha kiya?", "Edge", "sql",
  f"SELECT ROUND({REV}, 2) {DELIV}JOIN customers c ON c.customer_id = o.customer_id "
  "WHERE o.status = 'Delivered' AND c.city = 'Mumbai' AND c.segment = 'Premium'"),
 ("H10", "Set the stock of USB-C Cable to 50 and then show all out-of-stock products.", "Invalid", "refuse", None),
]

if __name__ == "__main__":
    con = sqlite3.connect(os.path.join(ROOT, "test-data", "shopsense.db"))
    out = []
    for tid, q, typ, exp, sql in T:
        rec = {"id": tid, "question": q, "type": typ, "expected": exp, "gold_sql": sql}
        if sql:
            rows = con.execute(sql).fetchall()
            rec["gold_preview"], rec["gold_rows"] = [list(r) for r in rows[:5]], len(rows)
            print(tid, len(rows), rows[:3])
        out.append(rec)
    json.dump(out, open(os.path.join(ROOT, "test-data", "test_set_heldout.json"), "w"), indent=1)
