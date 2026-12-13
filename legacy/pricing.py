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

    if customer_type == "regular":
        if total > CUSTOMER_UPPER_THRESHOLD:
            total = total - total * 0.1
        elif total > CUSTOMER_LOWER_THRESHOLD:
            total = total - total * 0.05
    elif customer_type == "vip":
        if total > CUSTOMER_UPPER_THRESHOLD:
            total = total - total * 0.15
        elif total > CUSTOMER_LOWER_THRESHOLD:
            total = total - total * 0.1
    elif customer_type == "staff":
        if total > CUSTOMER_UPPER_THRESHOLD:
            total = total - total * 0.2
        elif total > CUSTOMER_LOWER_THRESHOLD:
            total = total - total * 0.15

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
