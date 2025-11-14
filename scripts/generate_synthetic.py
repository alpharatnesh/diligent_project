"""Synthetic ecommerce dataset generator."""
from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
from faker import Faker

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"

NUM_CUSTOMERS = 120
NUM_PRODUCTS = 220
NUM_ORDERS = 520

CATEGORY_STRUCTURE = {
    "Electronics": ["Phones", "Laptops", "Audio"],
    "Home": ["Kitchen", "Furniture", "Decor"],
    "Outdoors": ["Fitness", "Camping", "Cycling"],
    "Beauty": ["Skincare", "Makeup", "Fragrance"],
    "Toys": ["STEM", "Board Games", "Action Figures"],
}

ORDER_STATUSES = ["pending", "processing", "shipped", "delivered", "cancelled", "refunded"]
PAYMENT_METHODS = ["card", "paypal", "bank_transfer", "gift_card"]
PAYMENT_STATUSES = ["paid", "pending", "failed", "refunded"]
SHIPPING_METHODS = ["standard", "expedited", "overnight"]


def _random_datetime(fake: Faker, start_days: int = 365) -> datetime:
    return fake.date_time_between(start_date=f"-{start_days}d", end_date="now")


def generate_customers(fake: Faker) -> pd.DataFrame:
    customers = []
    for customer_id in range(1, NUM_CUSTOMERS + 1):
        first = fake.first_name()
        last = fake.last_name()
        customers.append(
            {
                "customer_id": customer_id,
                "first_name": first,
                "last_name": last,
                "email": fake.unique.email(),
                "phone": fake.phone_number(),
                "city": fake.city(),
                "state": fake.state_abbr(),
                "country": fake.country(),
                "loyalty_tier": random.choices(["bronze", "silver", "gold", "platinum"], weights=[0.45, 0.3, 0.2, 0.05])[0],
                "created_at": _random_datetime(fake, 600).isoformat(),
            }
        )
    return pd.DataFrame(customers)


def generate_products(fake: Faker) -> pd.DataFrame:
    products = []
    sku_used = set()
    for product_id in range(1, NUM_PRODUCTS + 1):
        category = random.choice(list(CATEGORY_STRUCTURE.keys()))
        sub_category = random.choice(CATEGORY_STRUCTURE[category])
        base_name = fake.word().title()
        sku = f"SKU-{fake.unique.bothify(text='???-#####').upper()}"
        while sku in sku_used:
            sku = f"SKU-{fake.unique.bothify(text='???-#####').upper()}"
        sku_used.add(sku)
        price = round(random.uniform(5, 500), 2)
        cost = round(price * random.uniform(0.4, 0.8), 2)
        products.append(
            {
                "product_id": product_id,
                "name": f"{base_name} {sub_category}",
                "category": category,
                "sub_category": sub_category,
                "sku": sku,
                "price": price,
                "cost": cost,
                "inventory_count": random.randint(0, 500),
                "created_at": _random_datetime(fake, 700).isoformat(),
                "is_active": random.choices([1, 0], weights=[0.9, 0.1])[0],
            }
        )
    return pd.DataFrame(products)


def generate_orders(fake: Faker, customers: pd.DataFrame, products: pd.DataFrame):
    orders = []
    order_items = []
    payments = []
    order_item_id = 1
    payment_id = 1

    product_lookup = products.set_index("product_id").to_dict("index")

    for order_id in range(1, NUM_ORDERS + 1):
        customer_id = random.randint(1, NUM_CUSTOMERS)
        order_date = _random_datetime(fake, 300)
        status = random.choices(ORDER_STATUSES, weights=[0.1, 0.15, 0.25, 0.35, 0.1, 0.05])[0]
        shipping_method = random.choices(SHIPPING_METHODS, weights=[0.6, 0.3, 0.1])[0]
        shipping_cost = round(random.uniform(5, 30), 2)
        subtotal = 0.0

        num_items = random.randint(1, 5)
        chosen_products = random.sample(list(product_lookup.keys()), num_items)
        for pid in chosen_products:
            product = product_lookup[pid]
            quantity = random.randint(1, 4)
            unit_price = float(product["price"])
            discount = random.choice([0, 0, 0, 5, 10, 15])
            line_total = round(quantity * unit_price * (1 - discount / 100), 2)
            subtotal += line_total
            order_items.append(
                {
                    "order_item_id": order_item_id,
                    "order_id": order_id,
                    "product_id": pid,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "discount_percent": discount,
                    "line_total": line_total,
                }
            )
            order_item_id += 1

        tax_amount = round(subtotal * 0.07, 2)
        total_amount = round(subtotal + tax_amount + shipping_cost, 2)

        orders.append(
            {
                "order_id": order_id,
                "customer_id": customer_id,
                "order_date": order_date.isoformat(),
                "status": status,
                "shipping_method": shipping_method,
                "shipping_cost": shipping_cost,
                "tax_amount": tax_amount,
                "subtotal": round(subtotal, 2),
                "total_amount": total_amount,
            }
        )

        payment_status = random.choices(
            PAYMENT_STATUSES,
            weights=[0.75 if status in {"delivered", "shipped"} else 0.6, 0.15, 0.05, 0.05],
        )[0]
        if status in {"cancelled", "refunded"}:
            payment_status = random.choice(["failed", "refunded", "pending"])

        payment_amount = total_amount if payment_status in {"paid", "refunded"} else round(total_amount * random.uniform(0, 1), 2)
        payments.append(
            {
                "payment_id": payment_id,
                "order_id": order_id,
                "payment_date": (order_date + timedelta(hours=random.randint(1, 72))).isoformat(),
                "payment_method": random.choice(PAYMENT_METHODS),
                "amount": payment_amount,
                "status": payment_status,
                "transaction_id": f"TX-{fake.unique.bothify(text='##########')}",
            }
        )
        payment_id += 1

    return pd.DataFrame(orders), pd.DataFrame(order_items), pd.DataFrame(payments)


def main() -> None:
    random.seed(42)
    fake = Faker()
    Faker.seed(42)

    DATA_DIR.mkdir(exist_ok=True)

    customers_df = generate_customers(fake)
    products_df = generate_products(fake)
    orders_df, order_items_df, payments_df = generate_orders(fake, customers_df, products_df)

    files = {
        "customers.csv": customers_df,
        "products.csv": products_df,
        "orders.csv": orders_df,
        "order_items.csv": order_items_df,
        "payments.csv": payments_df,
    }

    for filename, df in files.items():
        output_path = DATA_DIR / filename
        df.to_csv(output_path, index=False)
        print(f"Wrote {len(df):>4} rows -> {output_path.relative_to(BASE_DIR)}")


if __name__ == "__main__":
    main()
