"""Межові випадки `calculate_order_total`.

Тести йдуть тільки через публічну функцію: внутрішні кроки модуля можуть
змінюватись, а контракт лишається. Очікувані значення пораховані руками з
правил, а не скопійовані з того, що функція повернула.

Тип клієнта `guest` знижки не має, тому там, де перевіряється інше правило,
він прибирає знижку клієнта з розрахунку.
"""

from legacy.pricing import calculate_order_total


def one_line(price, quantity=1):
    return [{"price": price, "quantity": quantity}]


# Позиції


def test_empty_order_pays_only_for_delivery():
    assert calculate_order_total([], "guest", None, "national") == 60


def test_line_with_zero_quantity_is_ignored():
    items = [{"price": 100, "quantity": 0}, {"price": 40, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "local") == 40


def test_line_with_negative_price_is_ignored():
    items = [{"price": -50, "quantity": 2}, {"price": 40, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "local") == 40


def test_single_item_costs_its_price():
    assert calculate_order_total(one_line(40), "guest", None, "local") == 40


def test_nine_items_do_not_get_bulk_discount():
    assert calculate_order_total(one_line(10, 9), "guest", None, "local") == 90


def test_ten_items_get_five_percent_bulk_discount():
    assert calculate_order_total(one_line(10, 10), "guest", None, "local") == 95


def test_bulk_discount_applies_per_line_not_per_order():
    items = [{"price": 10, "quantity": 5}, {"price": 10, "quantity": 5}]

    assert calculate_order_total(items, "guest", None, "local") == 100


# Знижка за типом клієнта


def test_regular_customer_at_exactly_500_gets_no_discount():
    assert calculate_order_total(one_line(500), "regular", None, "local") == 500


def test_regular_customer_above_500_gets_five_percent():
    assert calculate_order_total(one_line(600), "regular", None, "local") == 570


def test_regular_customer_at_exactly_1000_still_gets_five_percent():
    assert calculate_order_total(one_line(1000), "regular", None, "local") == 950


def test_regular_customer_above_1000_gets_ten_percent():
    assert calculate_order_total(one_line(2000), "regular", None, "local") == 1800


def test_vip_customer_above_500_gets_ten_percent():
    assert calculate_order_total(one_line(600), "vip", None, "local") == 540


def test_vip_customer_above_1000_gets_fifteen_percent():
    assert calculate_order_total(one_line(2000), "vip", None, "local") == 1700


def test_staff_customer_above_500_gets_fifteen_percent():
    assert calculate_order_total(one_line(600), "staff", None, "local") == 510


def test_staff_customer_above_1000_gets_twenty_percent():
    assert calculate_order_total(one_line(2000), "staff", None, "local") == 1600


def test_unknown_customer_type_gets_no_discount():
    assert calculate_order_total(one_line(2000), "guest", None, "local") == 2000


# Промокоди


def test_welcome_promo_takes_five_percent():
    assert calculate_order_total(one_line(200), "guest", "WELCOME", "local") == 190


def test_spring_promo_takes_fifty_above_300():
    assert calculate_order_total(one_line(400), "guest", "SPRING", "local") == 350


def test_spring_promo_does_not_work_at_exactly_300():
    assert calculate_order_total(one_line(300), "guest", "SPRING", "local") == 300


def test_spring_threshold_is_checked_after_customer_discount():
    # 600 для vip: -10% = 540, це більше за 300, тому далі -50.
    assert calculate_order_total(one_line(600), "vip", "SPRING", "local") == 490


def test_unknown_promo_code_changes_nothing():
    assert calculate_order_total(one_line(400), "guest", "SUMMER", "local") == 400


# Доставка


def test_national_delivery_is_paid_at_exactly_800():
    assert calculate_order_total(one_line(800), "guest", None, "national") == 860


def test_national_delivery_is_free_above_800():
    assert calculate_order_total(one_line(801), "guest", None, "national") == 801


def test_international_delivery_costs_150_up_to_800():
    assert calculate_order_total(one_line(800), "guest", None, "international") == 950


def test_international_delivery_costs_100_above_800():
    assert calculate_order_total(one_line(801), "guest", None, "international") == 901


def test_delivery_threshold_uses_total_after_discounts():
    # 900 для regular: -5% = 855, це більше за 800, тому доставка безплатна.
    assert calculate_order_total(one_line(900), "regular", None, "national") == 855


def test_delivery_threshold_uses_total_after_promo_code():
    # 880 для regular: -5% = 836, WELCOME ще -5% = 794.2, це вже не більше за
    # 800, тому доставка 60. Якби доставка рахувалась до промокоду, була б 0.
    items = one_line(880)

    assert calculate_order_total(items, "regular", "WELCOME", "national") == 854.2


def test_total_is_rounded_to_cents():
    assert calculate_order_total(one_line(33.333), "guest", None, "local") == 33.33
