"""Структуровані логи: одна подія це один рядок JSON у stdout.

Поля, які є в кожному рядку: `ts` (час у UTC з поясом), `level`, `event` і
`request_id`. Рядок про запит додає `method`, `path`, `status` і `duration_ms`,
з них рахуються SLI у docs/slo.md.

`request_id` живе в contextvar: middleware ставить його на початку запиту, і
будь-яка подія всередині цього запиту, наприклад `item.created`, отримує той
самий ідентифікатор без передачі його через аргументи.
"""

import json
import logging
import sys
from contextvars import ContextVar
from datetime import UTC, datetime

request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

logger = logging.getLogger("app")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
            "request_id": getattr(record, "request_id", None) or request_id_var.get(),
        }
        entry.update(getattr(record, "fields", {}))
        return json.dumps(entry, ensure_ascii=False)


def configure_logging(level: str = "info") -> None:
    """Один обробник у stdout. Повторний виклик нічого не дублює."""
    if not any(isinstance(h.formatter, JsonFormatter) for h in logger.handlers):
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
    logger.setLevel(level.upper())
    logger.propagate = False


def log_event(level: int, event: str, **fields) -> None:
    logger.log(level, event, extra={"fields": fields})


def level_for_status(status: int) -> int:
    """info до 400, warning для помилок клієнта, error для помилок сервісу."""
    if status >= 500:
        return logging.ERROR
    if status >= 400:
        return logging.WARNING
    return logging.INFO
