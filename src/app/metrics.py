"""Лічильники запитів у пам'яті процесу для `GET /metrics`.

Рахується кожен запит, незалежно від коду: інакше `requests_total` був би
меншим за реальний, а доступність завищеною. `errors_total` це тільки 5xx,
бо помилка клієнта не робить сервіс недоступним.

Усе живе в пам'яті і після перезапуску починається з нуля. p95 рахується по
останніх DURATION_WINDOW запитах, щоб пам'ять не росла з кожним запитом.
"""

import math
import threading
from collections import Counter, deque

DURATION_WINDOW = 10_000


class Metrics:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.reset()

    def reset(self) -> None:
        self._requests = 0
        self._errors = 0
        self._codes: Counter[int] = Counter()
        self._durations: deque[float] = deque(maxlen=DURATION_WINDOW)

    def record(self, status: int, duration_ms: float) -> None:
        with self._lock:
            self._requests += 1
            if status >= 500:
                self._errors += 1
            self._codes[status] += 1
            self._durations.append(duration_ms)

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "requests_total": self._requests,
                "errors_total": self._errors,
                "status_codes": {str(code): n for code, n in sorted(self._codes.items())},
                "duration_ms_p95": percentile(list(self._durations), 95),
            }


def percentile(values: list[float], share: int) -> float:
    """Найменше значення, нижче або рівно якому лягли share відсотків (nearest-rank)."""
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = math.ceil(share / 100 * len(ordered))
    return ordered[rank - 1]


metrics = Metrics()
