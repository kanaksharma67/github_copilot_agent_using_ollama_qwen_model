from shop import apply_discount, total, is_valid_email

def test_discount():
    assert apply_discount(200, 10) == 180

def test_total():
    assert total([{"price": 10, "qty": 2}, {"price": 5, "qty": 1}]) == 25

def test_email():
    assert is_valid_email("a@b.com")
    assert not is_valid_email("a@")
    assert not is_valid_email("nodomain")