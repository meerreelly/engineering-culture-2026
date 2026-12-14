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

## Сервіс віддає 500

Ознака: у звіті клієнта або в `/metrics` росте `errors_total`. Так виглядав
інцидент [2026-12-14](postmortems/2026-12-14-get-items-500-after-90-seconds.md).

1. Переконатись і оцінити масштаб:

```bash
curl -s http://127.0.0.1:8000/metrics                 # errors_total і коди
grep -c '"status": 500' service.log                   # скільки
grep '"status": 500' service.log | head -1            # коли почалось і де
grep '"status": 500' service.log | grep -o '"path": "[^"]*"' | sort | uniq -c
grep '"status": 500' service.log | grep -o '"error": "[^"]*"' | sort | uniq -c
```

2. Першим зупинити шкоду, а причину шукати потім. Знайти зміну, після якої
   почалось, і відкотити її окремим PR:

```bash
git log --oneline -5 main
git checkout -b revert/<що-відкочуємо> main
git revert --no-edit <хеш>
git push -u origin HEAD                               # далі PR і злиття
```

   Якщо сервіс запущений з образу, відкат на попередню версію описаний у
   [rollback.md](rollback.md).

3. Перезапустити сервіс і переконатись, що старий процес справді зупинений:
   `Address already in use` у лозі означає, що працює попередній.

```bash
lsof -ti tcp:8000 | xargs kill                        # зупинити все на порту
make run > service.log 2>&1 &
python3 tools/healthcheck.py http://127.0.0.1:8000    # 0
python3 tools/load.py --seconds 120                   # у звіті немає рядка 500
```

4. Записати постмортем у `docs/postmortems/РРРР-ММ-ДД-назва.md`, поки лог ще є.
