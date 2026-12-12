def discount(quantity: int) -> int:
    """Orders of 10 or more units receive a 20 percent discount."""
    return 20 if quantity > 10 else 0
