"""Ask for the same data in 3 ways, to see what forcing a schema changes."""
import sys

from pydantic import ValidationError

from extractor import explain
from llm import ask
from pdf_text import read_pdf
from schema import Invoice

pdf_path = sys.argv[1] if len(sys.argv) > 1 else "sample_invoices/invoice_01.pdf"
messages = [
    {"role": "system", "content": "You read invoices and return their data as JSON."},
    {"role": "user", "content": f"Invoice text:\n{read_pdf(pdf_path)}"},
]

ways = [
    ("1. Only asking for JSON in the prompt", None),
    ("2. JSON mode: always JSON, but any field names", "json"),
    ("3. Schema mode: our exact fields and types", Invoice.model_json_schema()),
]
for title, format in ways:
    reply = ask(messages, format)
    print(f"\n=== {title} ===\n{reply}")
    try:
        Invoice.model_validate_json(reply)
        print("--> Passes the checks in schema.py")
    except ValidationError as error:
        print(f"--> Fails the checks in schema.py:\n{explain(error)}")
