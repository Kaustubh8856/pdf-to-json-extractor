"""See Pydantic catch bad data. This script does not use the model."""
import copy
import json

from pydantic import ValidationError

from extractor import explain
from schema import Invoice

GOOD = {
    "invoice_number": "INV-1",
    "invoice_date": "2026-03-14",
    "due_date": None,
    "vendor_name": "Bluepeak Software",
    "customer_name": "Asha Traders",
    "currency": "INR",
    "line_items": [{"description": "Web hosting", "quantity": 2, "unit_price": 500, "amount": 1000}],
    "subtotal": 1000,
    "tax": 180,
    "total": 1180,
}


def check(title, changes=None, remove=None):
    data = copy.deepcopy(GOOD) | (changes or {})
    data.pop(remove, None)
    print(f"\n{title}")
    try:
        Invoice.model_validate_json(json.dumps(data))
        print("  OK")
    except ValidationError as error:
        print("  Rejected:")
        print("  " + explain(error).replace("\n", "\n  "))


check("Correct invoice")
check("Missing field", remove="vendor_name")
check("Wrong date format", {"invoice_date": "14/03/2026"})
check("Currency sign instead of a code", {"currency": "Rs."})
check("Text instead of a number", {"total": "one thousand"})
check("Right types, but the numbers do not add up", {"total": 1810})
