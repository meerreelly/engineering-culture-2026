"""Моделі даних сервісу."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field

# Опис це примітка до витрати: хто платив, за що, як ділимо. 2000 символів це
# кілька абзаців, з запасом для чека, переписаного вручну. Межа потрібна, бо
# записи живуть у пам'яті процесу: без неї кілька запитів з описом на мегабайти
# вичерпують пам'ять і забирають з собою всі записи (A06:2025).
DESCRIPTION_MAX_LENGTH = 2000


class ItemStatus(str, Enum):
    new = "new"
    in_progress = "in_progress"
    done = "done"


class ItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=DESCRIPTION_MAX_LENGTH)
    status: ItemStatus = ItemStatus.new


class Item(ItemCreate):
    id: int
    created_at: datetime


class ItemUpdate(BaseModel):
    """Часткове оновлення: передані поля міняються, решта лишається як була."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=DESCRIPTION_MAX_LENGTH)
    status: ItemStatus | None = None
