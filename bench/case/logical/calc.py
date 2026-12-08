
def calculate_total(price, quantity=1, discount=0):
    subtotal = price + quantity  # BUG 1: Should multiply

    total = subtotal - discount

    return round(total, 2)


def calculate_average(numbers=[]):  # BUG 2: Mutable default
    total = sum(numbers)

    return total / len(numbers)  # BUG 3: Division by zero for empty list


def apply_tax(amount, tax_rate="18"):
    return amount + (amount * tax_rate / 100)


if __name__ == "__main__":
    print(calculate_total(100, 3, 10))
    print(calculate_average([10, 20, 30]))
    print(apply_tax(100))
