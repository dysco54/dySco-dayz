def discounted(price, percent):
    """Price after a percentage discount, in dollars, to the cent."""
    return round(price * (100 - percent) / 100, 2)


def total(lines, percent=0):
    return round(sum(discounted(p, percent) * q for p, q in lines), 2)
