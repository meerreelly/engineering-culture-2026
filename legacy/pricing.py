"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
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


def calculate_order_total(items, customer_type, promo_code, region):
    total = 0
    for item in items:
        if item["quantity"] > 0:
            if item["price"] > 0:
                line = item["price"] * item["quantity"]
                if item["quantity"] >= BULK_MIN_QUANTITY:
                    line = line - line * BULK_DISCOUNT_RATE
                total = total + line

    for threshold, rate in CUSTOMER_DISCOUNT_TIERS.get(customer_type, ()):
        if total > threshold:
            total = total - total * rate
            break

    if promo_code == "WELCOME":
        total = total - total * WELCOME_DISCOUNT_RATE
    if promo_code == "SPRING":
        if total > SPRING_MIN_TOTAL:
            total = total - SPRING_DISCOUNT_AMOUNT

    if region == "local":
        delivery = 0
    elif region == "national":
        if total > FREE_DELIVERY_THRESHOLD:
            delivery = 0
        else:
            delivery = NATIONAL_DELIVERY_COST
    else:
        if total > FREE_DELIVERY_THRESHOLD:
            delivery = INTERNATIONAL_DELIVERY_REDUCED_COST
        else:
            delivery = INTERNATIONAL_DELIVERY_COST

    total = total + delivery
    if total < 0:
        total = 0
    return round(total, 2)
