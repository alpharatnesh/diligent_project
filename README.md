# ecom-cursor-project

Synthetic ecommerce sandbox that generates realistic CSV data, loads it into a relational SQLite database, and ships a ready-to-run analytics query. It’s useful for prototyping dashboards, experimenting with SQL, or testing data tools without touching production systems.

## Requirements
- Python 3.10+
- `pip` (or another package manager) for installing dependencies
- SQLite CLI (optional but handy for running the sample report)

### Install dependencies
Create/activate a virtual environment if you like, then install requirements:
```bash
pip install faker pandas
```

## Usage

### Generate synthetic data
```bash
python scripts/generate_synthetic.py
```
Outputs `customers.csv`, `products.csv`, `orders.csv`, `order_items.csv`, and `payments.csv` into `data/`, keeping relationships consistent (FK-ready) and using Faker for realistic attributes.

### Build the SQLite database
```bash
python scripts/ingest_to_sqlite.py
```
Recreates `ecom.sqlite`, enables foreign keys, defines normalized tables, ingests every CSV via pandas, and prints row counts plus sanity checks (e.g., orphan orders).

### Run the SQL report
```bash
sqlite3 ecom.sqlite ".read queries/example_queries.sql"
```
or any SQLite client. The query joins customers, orders, order_items, products, and payments, aggregating per-order totals, item counts, and payment states sorted by most recent orders.

## Cursor workflow note
This project was built with Cursor in “coding agent” mode: prompts triggered scripts to be generated, executed, linted, and summarized directly in the editor. That workflow ensured rapid iteration while keeping file edits, terminal runs, and explanations in one place.

## Project structure
- `data/` – generated CSV extracts
- `scripts/` – data generation + ingestion helpers
- `queries/` – reusable SQL reports
- `ecom.sqlite` – SQLite database output (created on ingestion)
- `README.md` – this guide
