"""Extract one invoice, and show each failed attempt."""
import sys

from extractor import extract
from pdf_text import read_pdf

pdf_path = sys.argv[1] if len(sys.argv) > 1 else "sample_invoices/invoice_01.pdf"
result = extract(read_pdf(pdf_path))

for number, problems in enumerate(result.errors, start=1):
    print(f"Attempt {number} failed:\n{problems}\n")

if result.invoice:
    print(f"Attempt {result.attempts} passed:")
    print(result.invoice.model_dump_json(indent=2))
else:
    print(f"Gave up after {result.attempts} attempts.")
