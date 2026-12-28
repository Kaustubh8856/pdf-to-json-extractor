from datetime import date

from pydantic import BaseModel, Field, model_validator

TOLERANCE = 0.05  # allows for small rounding differences


def differs(a, b):
    return abs(a - b) > TOLERANCE


class LineItem(BaseModel):
    description: str = Field(min_length=1)
    quantity: float = Field(gt=0)
    unit_price: float = Field(ge=0)
    amount: float = Field(ge=0)


class Invoice(BaseModel):
    """The exact shape every invoice must have."""

    invoice_number: str = Field(min_length=1)
    invoice_date: date
    due_date: date | None  # None when the invoice has no due date
    vendor_name: str = Field(min_length=1)
    customer_name: str = Field(min_length=1)
    currency: str = Field(pattern=r"^[A-Z]{3}$")  # INR, USD, EUR...
    line_items: list[LineItem] = Field(min_length=1)
    subtotal: float = Field(ge=0)
    tax: float = Field(ge=0)
    total: float = Field(ge=0)

    # A JSON schema can only check types and shapes. These rules check that
    # the numbers make sense together, which catches many misread values.
    @model_validator(mode="after")
    def check_numbers(self):
        problems = []
        for item in self.line_items:
            expected = item.quantity * item.unit_price
            if differs(expected, item.amount):
                problems.append(
                    f"line item '{item.description}': quantity {item.quantity} x unit_price "
                    f"{item.unit_price} is {expected:.2f}, but amount is {item.amount}"
                )
        items_total = sum(item.amount for item in self.line_items)
        if differs(items_total, self.subtotal):
            problems.append(f"line item amounts add up to {items_total:.2f}, but subtotal is {self.subtotal}")
        if differs(self.subtotal + self.tax, self.total):
            problems.append(f"subtotal + tax is {self.subtotal + self.tax:.2f}, but total is {self.total}")
        if self.due_date and self.due_date < self.invoice_date:
            problems.append(f"due_date {self.due_date} is before invoice_date {self.invoice_date}")
        if problems:
            raise ValueError("; ".join(problems))
        return self
