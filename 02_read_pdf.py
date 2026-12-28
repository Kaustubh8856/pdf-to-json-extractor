"""Show the text the model will see, in plain mode and in layout mode."""
import sys

from pdf_text import read_pdf

pdf_path = sys.argv[1] if len(sys.argv) > 1 else "sample_invoices/invoice_01.pdf"
print("--- Plain mode ---")
print(read_pdf(pdf_path, layout=False))
print("\n--- Layout mode (used in this project) ---")
print(read_pdf(pdf_path))
