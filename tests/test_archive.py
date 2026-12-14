"""Вікно звернень до списку: поведінка до і після того, як вікно оновилось.

Інцидент docs/postmortems/2026-12-14-get-items-500-after-90-seconds.md: після
першого оновлення вікно очищувалось на кожному виклику, і кожен третій ділив на
нуль. Тести без зсуву часу цього не бачили, бо сервіс у тестах живе менше 90 с.
"""

import pytest

from app import archive
from app.archive import RecentWindow


@pytest.fixture
def clock(monkeypatch):
    """Керований годинник замість time.monotonic."""
    now = {"t": 1000.0}
    monkeypatch.setattr(archive.time, "monotonic", lambda: now["t"])
    return now


def observe_many(window, counts):
    return [window.observe(count) for count in counts]


def test_every_third_call_returns_the_average_of_the_two_before(clock):
    window = RecentWindow()

    assert observe_many(window, [2, 4, 100]) == [None, None, 3.0]


def test_window_keeps_working_after_it_rotated(clock):
    window = RecentWindow()
    observe_many(window, [1, 1, 1])

    clock["t"] += archive.WINDOW_SECONDS + 1

    # Дев'ять викликів, як у перевірці курсу: жоден не має падати.
    results = observe_many(window, [5] * 9)
    assert [value for value in results if value is not None] == [5.0, 5.0, 5.0]


def test_rotation_drops_values_from_the_previous_window(clock):
    window = RecentWindow()
    observe_many(window, [100, 100])

    clock["t"] += archive.WINDOW_SECONDS + 1

    # Виклики 3..6: третій потрапляє в порожнє нове вікно, шостий бачить лише
    # 2 і 4 з нового. Якби сотні лишились, середнє було б 51.5.
    assert observe_many(window, [0, 2, 4, 9]) == [None, None, None, 3.0]


def test_sample_with_nothing_to_average_returns_none_instead_of_failing(clock):
    window = RecentWindow()
    window.observe(1)
    window.observe(1)

    clock["t"] += archive.WINDOW_SECONDS + 1

    # Третій виклик припадає одразу на нове, порожнє вікно.
    assert window.observe(7) is None
