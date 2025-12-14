# validator.py
import re

# -------- EMAIL VALIDATION --------
def validate_email(email: str) -> bool:
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return bool(re.match(pattern, email))

# -------- PRICE VALIDATION --------
def validate_price(price: float) -> bool:
    return price > 0

# -------- QUANTITY VALIDATION --------
def validate_quantity(quantity: int) -> bool:
    return quantity >= 1