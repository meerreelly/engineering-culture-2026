"""Текстове зведення записів для внутрішньої розсилки.

Ендпойнт службовий: його викликає скрипт розсилки, а не людина, тому він
закритий ключем у заголовку X-Internal-Key. Ключ приходить зі змінної
оточення INTERNAL_API_KEY і читається на кожен запит, тому ротація це нове
значення в оточенні і перезапуск, без зміни коду. Без змінної зведення вимкнене
і віддає 503, решта сервісу працює.
"""

import os
import secrets

from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import PlainTextResponse
from jinja2 import Template

from app.storage import storage

TEMPLATE = Template(
    "Записів: {{ items | length }}\n"
    "{% for item in items %}"
    "#{{ item.id }} [{{ item.status.value }}] {{ item.title }}\n"
    "{% endfor %}"
)

router = APIRouter()


def internal_key() -> str:
    """Ключ з оточення. Порожній рядок означає, що зведення не налаштоване."""
    return os.getenv("INTERNAL_API_KEY", "").strip()


@router.get("/summary", response_class=PlainTextResponse)
def summary(x_internal_key: str = Header(default="")) -> str:
    """Зведення для розсилки. Без ключа не віддається."""
    expected = internal_key()
    if not expected:
        raise HTTPException(status_code=503, detail="INTERNAL_API_KEY не задано, зведення вимкнене")
    # compare_digest порівнює за сталий час: за швидкістю відповіді ключ не
    # підібрати посимвольно, як було б з !=.
    if not secrets.compare_digest(x_internal_key, expected):
        raise HTTPException(status_code=401, detail="Потрібен внутрішній ключ")
    return TEMPLATE.render(items=storage.list_all())
