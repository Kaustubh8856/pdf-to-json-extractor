from dataclasses import dataclass, field

from pydantic import ValidationError

from llm import ask
from schema import Invoice

MAX_ATTEMPTS = 3

# The system prompt holds the rules that are the same for every invoice.
# The user prompt holds the text of one invoice.
SYSTEM = """You read invoices and return their data as JSON.
Rules:
- Copy values from the invoice. Never invent a value.
- vendor_name is the company that sends the invoice. customer_name is who has to pay it.
- invoice_number is the number of the invoice, not an order or customer number.
- Write dates as YYYY-MM-DD. In dates like 05/03/2026 the day comes first.
- due_date is null if the invoice does not state one.
- currency is a 3-letter code: Rs. is INR, $ is USD, EUR is EUR.
- Write numbers without commas or currency signs.
- line_items has one entry for each product or service. Subtotal, tax and total are not line items.
- tax is the tax amount in money, not the percentage. Use 0 if there is no tax."""


@dataclass
class Result:
    invoice: Invoice | None = None            # None if every attempt failed
    attempts: int = 0
    errors: list[str] = field(default_factory=list)  # one message per failed attempt


def explain(error):
    """Turn a Pydantic error into short text that the model can act on."""
    lines = []
    for problem in error.errors():
        place = ".".join(str(part) for part in problem["loc"]) or "invoice"
        lines.append(f"- {place}: {problem['msg']}")
    return "\n".join(lines)


def extract(text):
    """Turn invoice text into a checked Invoice, trying again when the check fails."""
    question = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Invoice text:\n{text}"},
    ]
    messages = question
    result = Result()
    while result.attempts < MAX_ATTEMPTS:
        result.attempts += 1
        reply = ask(messages, format=Invoice.model_json_schema())
        try:
            result.invoice = Invoice.model_validate_json(reply)
            return result
        except ValidationError as error:
            problems = explain(error)
            result.errors.append(problems)
            # Show the model its own answer and what was wrong with it.
            # Only the latest attempt is sent, so the prompt stays small.
            messages = question + [
                {"role": "assistant", "content": reply},
                {
                    "role": "user",
                    "content": f"Your JSON has these problems:\n{problems}\n"
                    "Read the invoice text again and return the corrected JSON.",
                },
            ]
    return result
