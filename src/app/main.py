"""HTTP-шар сервісу: ендпойнти і middleware, що пише рядок логу на кожен запит."""

import logging
import time
import uuid

from fastapi import FastAPI, HTTPException, Request

from app import __version__
from app.config import settings
from app.logs import configure_logging, level_for_status, log_event, request_id_var
from app.metrics import metrics
from app.models import Item, ItemCreate, ItemStatus, ItemUpdate
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

configure_logging(settings.log_level)

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)
app.include_router(summary_router)
app.include_router(reports_router)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Один рядок JSON на кожен запит, включно з тими, що впали всередині.

    `try` навколо `call_next` обов'язковий: без нього виняток з ендпойнта
    пролітає повз цей рядок, клієнт бачить 500, а в лозі запиту немає взагалі.
    """
    request_id = uuid.uuid4().hex[:8]
    token = request_id_var.set(request_id)
    started = time.perf_counter()
    request_line = {"method": request.method, "path": request.url.path}
    try:
        try:
            response = await call_next(request)
        except Exception as error:
            duration_ms = round((time.perf_counter() - started) * 1000, 2)
            log_event(
                logging.ERROR,
                "request",
                **request_line,
                status=500,
                duration_ms=duration_ms,
                error=type(error).__name__,
            )
            metrics.record(500, duration_ms)
            raise
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        response.headers["X-Request-ID"] = request_id
        log_event(
            level_for_status(response.status_code),
            "request",
            **request_line,
            status=response.status_code,
            duration_ms=duration_ms,
        )
        metrics.record(response.status_code, duration_ms)
        return response
    finally:
        request_id_var.reset(token)


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def read_metrics() -> dict:
    """Лічильники з моменту старту процесу: усього запитів, 5xx, коди і p95."""
    return metrics.snapshot()


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None, sort: str = "created_at", q: str = ""
) -> list[Item]:
    """Список витрат: фільтр за статусом, пошук за словом з назви, сортування за датою.

    `q` шукає підрядок у `title` без урахування регістру (casefold). Порожній
    або з самих пробілів `q` нічого не фільтрує.
    """
    newest_first = sort.startswith("-")
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")

    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    needle = q.strip().casefold()
    if needle:
        items = [item for item in items if needle in item.title.casefold()]
    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    log_event(logging.INFO, "item.created", item_id=item.id)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, changes: ItemUpdate) -> Item:
    item = storage.update(item_id, changes)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item
