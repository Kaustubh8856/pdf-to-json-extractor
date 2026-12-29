"""Extract every PDF in a folder and save the results to SQLite and CSV."""
import sys
import time
from pathlib import Path

from pypdf.errors import PyPdfError

from database import export_csv, save
from extractor import extract
from pdf_text import read_pdf

folder = Path(sys.argv[1] if len(sys.argv) > 1 else "sample_invoices")
pdfs = sorted(folder.glob("*.pdf"))
if not pdfs:
    sys.exit(f"No PDF files found in {folder}")

output = Path("output")
output.mkdir(exist_ok=True)
db_path = output / f"{folder.name}.db"

passed = 0
for pdf_path in pdfs:
    start = time.time()
    invoice, attempts, error = None, 0, None
    # One bad file should not stop the rest, so its error is saved instead.
    # A problem with Ollama itself does stop the script, because every file would fail.
    try:
        result = extract(read_pdf(pdf_path))
        invoice, attempts = result.invoice, result.attempts
        error = "\n\n".join(result.errors) or None
    except (ValueError, PyPdfError) as problem:
        error = str(problem)
    seconds = round(time.time() - start, 1)
    save(db_path, pdf_path.name, invoice, attempts, seconds, error)
    passed += invoice is not None
    print(f"{pdf_path.name}: {'ok' if invoice else 'FAILED'}, {attempts} attempt(s), {seconds} s", flush=True)

for table in ("invoices", "line_items"):
    export_csv(db_path, table, output / f"{folder.name}_{table}.csv")
print(f"\n{passed} of {len(pdfs)} passed the checks. Saved to {db_path} and CSV files next to it.")
