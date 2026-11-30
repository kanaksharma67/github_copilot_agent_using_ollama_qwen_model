def apply_discount(price: float, percent: float) -> float:
    return price - percent / 100          # BUG: should be price * percent/100

def total(items: list[dict]) -> float:
    return sum(i["price"] for i in items)  # BUG: ignores quantity

def is_valid_email(email: str) -> bool:
    return "@" in email                    # weak: "a@" passes