def add(a, b):
    return a + b


def divide(a, b):
    if b == 0:
        raise ValueError('zero denominator')
    return a / b
