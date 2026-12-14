"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Поведінку фіксують
тести в `tests/legacy/`, тому будь-яка зміна тут має лишити їх зеленими без
правок. Чому модуль влаштований саме так, описано в
`docs/adr/0002-pricing-refactoring.md`.
"""

# Знижка на позицію, у якій замовлено багато одиниць.
BULK_MIN_QUANTITY = 10
BULK_DISCOUNT_RATE = 0.05

# Знижка за типом клієнта вмикається, коли сума позицій перевищує поріг.
CUSTOMER_LOWER_THRESHOLD = 500
CUSTOMER_UPPER_THRESHOLD = 1000

# Ставки знижки за типом клієнта: пари (поріг, ставка) від вищого порогу до
# нижчого. Діє перша пара, поріг якої сума перевищує.
CUSTOMER_DISCOUNT_TIERS = {
    "regular": ((CUSTOMER_UPPER_THRESHOLD, 0.10), (CUSTOMER_LOWER_THRESHOLD, 0.05)),
    "vip": ((CUSTOMER_UPPER_THRESHOLD, 0.15), (CUSTOMER_LOWER_THRESHOLD, 0.10)),
    "staff": ((CUSTOMER_UPPER_THRESHOLD, 0.20), (CUSTOMER_LOWER_THRESHOLD, 0.15)),
}

# Промокоди.
WELCOME_DISCOUNT_RATE = 0.05
SPRING_MIN_TOTAL = 300
SPRING_DISCOUNT_AMOUNT = 50

# Доставка дешевшає або стає безплатною, коли сума перевищує поріг.
FREE_DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY_COST = 60
INTERNATIONAL_DELIVERY_COST = 150
INTERNATIONAL_DELIVERY_REDUCED_COST = 100


def _items_subtotal(items):
    """Сума позицій з додатними ціною і кількістю, з урахуванням оптової знижки."""
    subtotal = 0
    for item in items:
        if item["quantity"] > 0 and item["price"] > 0:
            subtotal = subtotal + _line_total(item["price"], item["quantity"])
    return subtotal


def _line_total(price, quantity):
    line = price * quantity
    if quantity >= BULK_MIN_QUANTITY:
        line = line - line * BULK_DISCOUNT_RATE
    return line


def _apply_customer_discount(total, customer_type):
    try:
        tiers = CUSTOMER_DISCOUNT_TIERS.get(customer_type, ())
    except TypeError:
        # Незахешований тип клієнта, наприклад список. Стара версія порівнювала
        # його через == і знижки не давала, тому тут теж без знижки.
        tiers = ()
    for threshold, rate in tiers:
        if total > threshold:
            return total - total * rate
    return total


def _apply_promo_code(total, promo_code):
    if promo_code == "WELCOME":
        return total - total * WELCOME_DISCOUNT_RATE
    if promo_code == "SPRING" and total > SPRING_MIN_TOTAL:
        return total - SPRING_DISCOUNT_AMOUNT
    return total


def _delivery_cost(total, region):
    """Вартість доставки. Будь-який регіон, крім local і national, міжнародний."""
    free_or_reduced = total > FREE_DELIVERY_THRESHOLD
    if region == "local":
        return 0
    if region == "national":
        return 0 if free_or_reduced else NATIONAL_DELIVERY_COST
    if free_or_reduced:
        return INTERNATIONAL_DELIVERY_REDUCED_COST
    return INTERNATIONAL_DELIVERY_COST


def calculate_order_total(items, customer_type, promo_code, region):
    """Підсумок замовлення: позиції, знижка клієнта, промокод, доставка.

    Порядок етапів важливий: доставка рахується від суми після всіх знижок.
    """
    total = _items_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    total = total + _delivery_cost(total, region)
    if total < 0:
        total = 0
    return round(total, 2)
