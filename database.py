import csv
import sqlite3
from contextlib import closing

TABLES = """
CREATE TABLE IF NOT EXISTS invoices (
    file TEXT PRIMARY KEY, status TEXT, attempts INTEGER, seconds REAL, error TEXT,
    invoice_number TEXT, invoice_date TEXT, due_date TEXT, vendor_name TEXT,
    customer_name TEXT, currency TEXT, subtotal REAL, tax REAL, total REAL
);
CREATE TABLE IF NOT EXISTS line_items (
    file TEXT, position INTEGER, description TEXT, quantity REAL, unit_price REAL, amount REAL,
    PRIMARY KEY (file, position)
);
"""


def insert(db, table, row):
    # Table and column names come from our own code. Values go in through "?",
    # so text from a PDF can never run as SQL.
    marks = ", ".join("?" for _ in row)
    db.execute(f"INSERT OR REPLACE INTO {table} ({', '.join(row)}) VALUES ({marks})", list(row.values()))


def save(db_path, file, invoice, attempts, seconds, error):
    """Save one result. Running a file again replaces its old result."""
    row = {"file": file, "status": "ok" if invoice else "failed", "attempts": attempts, "seconds": seconds, "error": error}
    items = []
    if invoice:
        row |= invoice.model_dump(mode="json", exclude={"line_items"})
        items = [item.model_dump() for item in invoice.line_items]
    with closing(sqlite3.connect(db_path)) as db, db:  # the second "db" saves everything or nothing
        db.executescript(TABLES)
        db.execute("DELETE FROM line_items WHERE file = ?", (file,))
        insert(db, "invoices", row)
        for position, item in enumerate(items, start=1):
            insert(db, "line_items", {"file": file, "position": position} | item)


def load(db_path, table):
    """Return every row of a table as a list of dictionaries."""
    with closing(sqlite3.connect(db_path)) as db:
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute(f"SELECT * FROM {table} ORDER BY file")]


def export_csv(db_path, table, csv_path):
    rows = load(db_path, table)
    if not rows:
        return
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as file:  # utf-8-sig opens correctly in Excel
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
