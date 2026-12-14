# Runbook «Скинемось»

Що робити, коли з сервісом щось не так. Повний runbook з'явиться на ЛР8, зараз
тут те, що потрібно, щоб зрозуміти стан сервісу.

## Де логи

Сервіс пише в stdout, один рядок JSON на подію. Рядок про запит має
`"event": "request"` і поля `ts` (UTC), `level`, `request_id`, `method`,
`path`, `status`, `duration_ms`. Рядки, які пише uvicorn на старті, текстові.

- Локально: туди, куди перенаправили `make run`, наприклад
  `make run > service.log 2>&1`.
- У контейнері: `docker logs <контейнер>`.

Типові запити до логу:

```bash
grep '"level": "error"' service.log                   # що впало з 5xx
grep '"status": 404' service.log | head -3            # які запити не знайшли запис
grep '"request_id": "b49cbb52"' service.log           # усе про один запит зі скарги
```

`request_id` клієнт бачить у заголовку відповіді `X-Request-ID`.

## Як перевірити, що сервіс живий

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000   # код виходу 0 живий, 1 хворий, 2 не відповідає
curl -i http://127.0.0.1:8000/health      # 200 і версія
curl -s http://127.0.0.1:8000/metrics     # лічильники з моменту старту
```

`/metrics` віддає `requests_total`, `errors_total` (тільки 5xx), розбивку
`status_codes` і `duration_ms_p95`. Лічильники живуть у пам'яті процесу і після
перезапуску починаються з нуля.
