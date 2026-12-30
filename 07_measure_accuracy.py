"""Compare the saved results with the correct answers in answers.json."""
import json
import sys
from pathlib import Path

from database import load

FIELDS = ["invoice_number", "invoice_date", "due_date", "vendor_name", "customer_name", "currency", "subtotal", "tax", "total"]
ITEM_FIELDS = ["description", "quantity", "unit_price", "amount"]


def same(found, correct):
    if isinstance(found, (int, float)) and isinstance(correct, (int, float)):
        return abs(found - correct) < 0.01
    if isinstance(found, str) and isinstance(correct, str):
        return found.strip().lower() == correct.strip().lower()
    return found == correct


def same_items(found, correct):
    return len(found) == len(correct) and all(
        same(f[name], c[name]) for f, c in zip(found, correct) for name in ITEM_FIELDS
    )


folder = Path(sys.argv[1] if len(sys.argv) > 1 else "sample_invoices")
answers = json.loads((folder / "answers.json").read_text(encoding="utf-8"))
db_path = Path("output") / f"{folder.name}.db"
if not db_path.exists():
    sys.exit(f"{db_path} not found. Run 06_extract_all.py first.")

rows = {row["file"]: row for row in load(db_path, "invoices")}
items = {}
for item in load(db_path, "line_items"):
    items.setdefault(item["file"], []).append(item)

missing = [file for file in answers if file not in rows]
if missing:
    sys.exit(f"No saved result for {', '.join(missing)}. Run 06_extract_all.py first.")

correct = dict.fromkeys(FIELDS + ["line_items"], 0)
passed = first_try = perfect = passed_but_wrong = 0
print("Mistakes:")
for file, answer in answers.items():
    row = rows[file]
    ok = row["status"] == "ok"
    wrong = []
    for name in correct:
        if name == "line_items":
            found = items.get(file, [])
            right = same_items(found, answer[name])
        else:
            found = row[name]
            right = same(found, answer[name])
        # A failed file has no data, so all of its fields count as wrong
        if ok and right:
            correct[name] += 1
        else:
            wrong.append(name)
            if ok and name != "line_items":
                print(f"  {file}: {name} is {found!r}, should be {answer[name]!r}")
            elif ok:
                print(f"  {file}: line_items do not match")
    if not ok:
        print(f"  {file}: failed the checks, so nothing was extracted")
    passed += ok
    first_try += ok and row["attempts"] == 1
    perfect += not wrong
    passed_but_wrong += ok and bool(wrong)

count = len(answers)
print("\nCorrect values per field:")
for name, number in correct.items():
    print(f"  {name:15} {number:3} of {count}  ({number / count:.0%})")

print(f"\nPassed the checks on the first try: {first_try} of {count}")
print(f"Passed after retries:               {passed} of {count}")
print(f"Every field correct:                {perfect} of {count}")
print(f"Passed the checks but still wrong:  {passed_but_wrong} of {count}")
print(f"Average time per invoice:           {sum(rows[file]['seconds'] for file in answers) / count:.1f} s")
