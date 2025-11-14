"""Load CSV outputs into a SQLite database with relational constraints."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
DB_PATH = BASE_DIR / "ecom.sqlite"


def read_csv(name: str) -> pd.DataFrame:
    path = DATA_DIR / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(f"Expected CSV not found: {path}")
    return pd.read_csv(path)


def create_tables(conn: sqlite3.Connection) -> None:
    ddl_statements = [
        """
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT,
            city TEXT,
            state TEXT,
            country TEXT,
            loyalty_tier TEXT,
            created_at TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            sub_category TEXT NOT NULL,
            sku TEXT NOT NULL UNIQUE,
            price REAL NOT NULL,
            cost REAL,
            inventory_count INTEGER,
            created_at TEXT,
            is_active INTEGER NOT NULL DEFAULT 1
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            status TEXT NOT NULL,
            shipping_method TEXT,
            shipping_cost REAL,
            tax_amount REAL,
            subtotal REAL,
            total_amount REAL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            discount_percent REAL,
            line_total REAL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            payment_date TEXT NOT NULL,
            payment_method TEXT,
            amount REAL,
            status TEXT,
            transaction_id TEXT UNIQUE,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        )
        """,
    ]

    cursor = conn.cursor()
    for ddl in ddl_statements:
        cursor.execute(ddl)
    conn.commit()


def write_table(conn: sqlite3.Connection, table: str, df: pd.DataFrame, columns: list[str]) -> None:
    subset = df[columns].copy()
    subset.to_sql(table, conn, if_exists="append", index=False)


def print_summary(conn: sqlite3.Connection) -> None:
    cursor = conn.cursor()
    tables = ["customers", "products", "orders", "order_items", "payments"]
    print("\nIngestion summary:")
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"  {table:12s}: {count:5d} rows")
    cursor.execute("SELECT COUNT(*) FROM orders WHERE order_id NOT IN (SELECT order_id FROM payments)")
    unmatched_orders = cursor.fetchone()[0]
    print(f"\n  Orders without payments: {unmatched_orders}")


def main() -> None:
    if not DATA_DIR.exists():
        raise FileNotFoundError("Data directory does not exist. Run generate_synthetic.py first.")

    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")

    try:
        create_tables(conn)

        customers_df = read_csv("customers")
        products_df = read_csv("products")
        orders_df = read_csv("orders")
        order_items_df = read_csv("order_items")
        payments_df = read_csv("payments")

        write_table(
            conn,
            "customers",
            customers_df,
            [
                "customer_id",
                "first_name",
                "last_name",
                "email",
                "phone",
                "city",
                "state",
                "country",
                "loyalty_tier",
                "created_at",
            ],
        )
        write_table(
            conn,
            "products",
            products_df,
            [
                "product_id",
                "name",
                "category",
                "sub_category",
                "sku",
                "price",
                "cost",
                "inventory_count",
                "created_at",
                "is_active",
            ],
        )
        write_table(
            conn,
            "orders",
            orders_df,
            [
                "order_id",
                "customer_id",
                "order_date",
                "status",
                "shipping_method",
                "shipping_cost",
                "tax_amount",
                "subtotal",
                "total_amount",
            ],
        )
        write_table(
            conn,
            "order_items",
            order_items_df,
            [
                "order_item_id",
                "order_id",
                "product_id",
                "quantity",
                "unit_price",
                "discount_percent",
                "line_total",
            ],
        )
        write_table(
            conn,
            "payments",
            payments_df,
            [
                "payment_id",
                "order_id",
                "payment_date",
                "payment_method",
                "amount",
                "status",
                "transaction_id",
            ],
        )

        conn.commit()
        print(f"Ingested data into {DB_PATH}")
        print_summary(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
