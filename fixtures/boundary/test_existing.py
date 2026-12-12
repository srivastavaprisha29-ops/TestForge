from pricing import discount

def test_small_order():
    assert discount(9) == 0

def test_large_order():
    assert discount(11) == 20
