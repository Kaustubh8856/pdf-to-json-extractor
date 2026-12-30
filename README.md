# PDF to JSON Extractor

Read invoices from PDF files and turn them into clean, checked data in a SQLite database and CSV files, using a small language model that runs on your own laptop. There are no API keys and no cost, and your documents never leave your computer.

Built with plain Python, [Ollama](https://ollama.com), `qwen3:1.7b` and [Pydantic](https://docs.pydantic.dev), without any LLM framework, to learn how the pieces work.

## How it works

```mermaid
flowchart LR
    A[Invoice PDF] --> B[Extract text<br>pypdf]
    B --> C[Model writes JSON<br>in a fixed shape]
    C --> D{Do the checks<br>pass?}
    D -->|Yes| E[(SQLite + CSV)]
    D -->|No, up to 3 tries| F[Tell the model<br>what was wrong]
    F --> C
    D -->|Still no| G[Save as failed,<br>with the error]
```

There are two layers of protection:

1. **The shape:** Ollama gets a JSON schema, so the model can only write our fields with the right types.
2. **The meaning:** Pydantic then checks that the numbers make sense. For example, quantity x price must equal the amount, and subtotal + tax must equal the total.

## Setup

You need Python 3.10 or newer and [Ollama](https://ollama.com/download).

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
ollama pull qwen3:1.7b
```

On Mac or Linux, activate with `source .venv/bin/activate`.

## Usage

Run the scripts in order. Each one shows one step of the project.

```powershell
python 01_make_sample_invoices.py
python 02_read_pdf.py
python 03_compare_json_modes.py
python 04_validate.py
python 05_extract_one.py
python 06_extract_all.py
python 07_measure_accuracy.py
```

Scripts 02, 03 and 05 use the first sample invoice. To use another PDF, add its path:

```powershell
python 05_extract_one.py sample_invoices/invoice_02.pdf
```

### Use your own invoices

Put the PDFs in a folder called `my_invoices`. Git ignores that folder, so private invoices don't get uploaded by accident.

```powershell
python 06_extract_all.py my_invoices
```

To measure accuracy on them, write the correct values by hand in `my_invoices/answers.json`, in the same format as `sample_invoices/answers.json`. Then run:

```powershell
python 07_measure_accuracy.py my_invoices
```

## Files

| File | What it does |
|---|---|
| `01_make_sample_invoices.py` | Makes 20 fake invoices in 4 layouts, and `answers.json` with the correct values |
| `02_read_pdf.py` | Shows the text the model will see |
| `03_compare_json_modes.py` | Compares asking for JSON, JSON mode, and schema mode |
| `04_validate.py` | Shows Pydantic rejecting bad data, without the model |
| `05_extract_one.py` | Extracts one invoice and shows failed attempts |
| `06_extract_all.py` | Extracts a whole folder into SQLite and CSV |
| `07_measure_accuracy.py` | Compares the results with the correct answers |

These files are shared by the scripts above. They have no number because Python can't import a file whose name starts with a digit in the normal way.

| File | What it does |
|---|---|
| `schema.py` | The fields of an invoice and the rules they must follow |
| `pdf_text.py` | Gets the text out of a PDF |
| `llm.py` | Sends messages to the model |
| `extractor.py` | The prompts and the retry loop |
| `database.py` | Saves to SQLite and exports CSV |

## Results

One run on the 20 sample invoices with an RTX 3050 laptop (4 GB VRAM):

| Measure | Result |
|---|---|
| Passed the checks on the first try | 19 of 20 |
| Passed after retries | 20 of 20 |
| Every field correct | 17 of 20 |
| Average time per invoice | 3.2 seconds |

The sample invoices are made up and simple. Expect lower accuracy on real ones.

## What to notice

**Valid is not the same as correct.** All 20 invoices passed the checks, but 3 had the wrong date. The model swapped the day and month, for example `2026-05-07` instead of `2026-07-05`. Both are real dates, so no check could catch it. Only comparing with known answers showed the mistake.

**A schema fixes the shape, not the facts.** In `03_compare_json_modes.py`, schema mode with a very short prompt gave perfect JSON, but with the customer's name as the vendor. The longer system prompt in `extractor.py` explains the difference between the two.

**A useful error message helps the retry.** For invoice 02, the first answer left the tax out of the sum. The model was told "subtotal + tax is 1734.42, but total is 1821.14" and got it right on the second try.

## Limitations

- Scanned PDFs don't work, because there is no text to extract. They are saved as failed.
- Invoices with a discount, a shipping fee or tax-inclusive prices fail the checks, because the schema has no fields for them.
- Dates like `05/03/2026` are read as day first.
- The model reads 4096 tokens at a time, so invoices that are several pages long may be cut off.
- A 1.7B model makes mistakes, so check important values against the PDF.

## Possible next steps

- Test on 20 real invoices.
- Fix the swapped dates: ask the model to copy the date exactly as printed, and convert it with Python.
- Add discount and shipping fields.
- Add a second schema for resumes or bank statements.
