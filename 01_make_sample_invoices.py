"""Create 20 made-up invoices as PDFs, plus the correct answers for each one."""
import json
import random
from datetime import date, timedelta
from pathlib import Path

from fpdf import FPDF

FOLDER = Path("sample_invoices")
VENDORS = ["Bluepeak Software", "Maple Office Supplies", "Sunrise Printing Co", "Northwind Logistics", "Green Leaf Catering"]
CUSTOMERS = ["Asha Traders", "Orbit Design Studio", "Riverbank School", "Kestrel Foods", "Lotus Clinic", "Hillside Hotel"]
PRODUCTS = ["Web hosting", "A4 paper box", "Business cards", "Courier delivery", "Lunch buffet", "Office chair",
            "Logo design", "Printer ink", "Desk lamp", "Data backup", "Coffee beans 1kg", "Safety gloves"]
MONEY_SIGNS = {"INR": "Rs. ", "USD": "$", "EUR": "EUR "}
DATE_STYLES = ["%d %b %Y", "%Y-%m-%d", "%d/%m/%Y", "%B %d, %Y"]


def make_invoice(rng, number):
    items = []
    for name in rng.sample(PRODUCTS, rng.randint(1, 5)):
        quantity, price = rng.randint(1, 20), rng.randint(500, 250000) / 100
        items.append({"description": name, "quantity": quantity, "unit_price": price, "amount": round(quantity * price, 2)})
    subtotal = round(sum(item["amount"] for item in items), 2)
    tax = round(subtotal * rng.choice([0, 5, 12, 18, 20]) / 100, 2)
    day = date(2026, 1, 1) + timedelta(days=rng.randint(0, 300))
    due = day + timedelta(days=rng.choice([15, 30, 45])) if rng.random() < 0.75 else None
    return {
        "invoice_number": rng.choice(["INV-{}", "2026/{}", "B{}"]).format(1000 + number * 7),
        "invoice_date": day.isoformat(),
        "due_date": due.isoformat() if due else None,
        "vendor_name": rng.choice(VENDORS),
        "customer_name": rng.choice(CUSTOMERS),
        "currency": rng.choice(list(MONEY_SIGNS)),
        "line_items": items,
        "subtotal": subtotal,
        "tax": tax,
        "total": round(subtotal + tax, 2),
    }


def draw_pdf(invoice, path, style, order_number):
    """Draw one invoice. `style` 0 to 3 changes the layout, labels and date format."""
    pdf = FPDF()
    pdf.add_page()

    def line(text, size=11, bold=False, align="L"):
        pdf.set_font("Helvetica", "B" if bold else "", size)
        pdf.cell(0, 7, text, align=align, new_x="LMARGIN", new_y="NEXT")

    def money(value):
        return f"{MONEY_SIGNS[invoice['currency']]}{value:,.2f}"

    def day(value):
        return date.fromisoformat(value).strftime(DATE_STYLES[style])

    number_label = ["Invoice No:", "Invoice #", "Bill number:", "Ref:"][style]
    date_label = ["Date:", "Issued:", "Invoice date:", "Dated"][style]
    due_label = ["Due date:", "Pay by:", "Payment due:", "Please pay before"][style]

    if style != 2:
        line(invoice["vendor_name"], 16, bold=True)
    line("INVOICE", 13, bold=True, align="R" if style == 1 else "L")
    line(f"{number_label} {invoice['invoice_number']}")
    line(f"{date_label} {day(invoice['invoice_date'])}")
    if invoice["due_date"]:
        line(f"{due_label} {day(invoice['due_date'])}")
    if style in (1, 3):
        line(f"Order number: PO-{order_number}")  # a second number, to see if the model mixes them up
    pdf.ln(4)
    if style == 2:
        line(f"From: {invoice['vendor_name']}")
    line(f"{['Bill to:', 'Customer:', 'To:', 'Billed to'][style]} {invoice['customer_name']}")
    pdf.ln(4)

    if style == 3:  # no table, just sentences
        for item in invoice["line_items"]:
            line(f"{item['description']}: {item['quantity']} x {money(item['unit_price'])} = {money(item['amount'])}")
    else:
        widths = [80, 20, 40, 40]
        rows = [["Description", "Qty", "Unit price", "Amount"]]
        rows += [[i["description"], str(i["quantity"]), money(i["unit_price"]), money(i["amount"])] for i in invoice["line_items"]]
        for index, row in enumerate(rows):
            pdf.set_font("Helvetica", "B" if index == 0 else "", 11)
            for width, value in zip(widths, row):
                pdf.cell(width, 8, value, border=0 if style == 2 else 1)
            pdf.ln()
    pdf.ln(4)
    line(f"Subtotal: {money(invoice['subtotal'])}")
    if invoice["tax"]:
        percent = round(invoice["tax"] / invoice["subtotal"] * 100)
        line(f"{'GST' if invoice['currency'] == 'INR' else 'Tax'} ({percent}%): {money(invoice['tax'])}")
    line(f"{['Total:', 'Amount due:', 'Grand total:', 'Total to pay:'][style]} {money(invoice['total'])}", 12, bold=True)
    pdf.output(str(path))


if __name__ == "__main__":
    rng = random.Random(42)  # a fixed seed gives the same invoices every time
    FOLDER.mkdir(exist_ok=True)
    answers = {}
    for number in range(1, 21):
        invoice = make_invoice(rng, number)
        name = f"invoice_{number:02}.pdf"
        draw_pdf(invoice, FOLDER / name, style=number % 4, order_number=rng.randint(4000, 9999))
        answers[name] = invoice
    (FOLDER / "answers.json").write_text(json.dumps(answers, indent=2), encoding="utf-8")
    print(f"Made {len(answers)} invoices and answers.json in {FOLDER}")
