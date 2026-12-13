# Пайплайн

`.github/workflows/ci.yml` має три job: `lint`, `test` і `build`. `lint` і `test`
обов'язкові для злиття в `main` (required status checks). `build` ганяє тести з
покриттям і зберігає звіт артефактом `coverage-html`, злиття він не блокує.
Усі команди йдуть через `Makefile`, тому червоний job відтворюється локально
тією самою командою: `make lint` або `make test`.

Версія пайплайна з виклику ЛР4 мала три дефекти. Нижче вони в тому порядку, у
якому я їх побачив.

## Дефект 1. Пайплайн не запускався на pull request

Що було не так. У розділі `on` стояв тільки `push` у гілку `main`. На pull
request пайплайн не запускався взагалі, тобто перевіряв код уже після злиття,
коли пізно. Без жодного прогону на PR `lint` і `test` неможливо вибрати в
required status checks.

Як побачив. Після першого пушу гілки `feat/tests-and-ci` у PR
[#23](https://github.com/meerreelly/engineering-culture-2026/pull/23) в перевірках були тільки «Перевірка курсу» і «Мутанти курсу»,
а жодного job з CI не було. Прогін PR для коміту `7813dcc`:
https://github.com/meerreelly/engineering-culture-2026/actions/runs/49155896763

Як полагодив. Додав тригер `pull_request:` поруч із `push`, коміт `ba6e7cc`.

```yaml
on:
  push:
    branches: [main]
  pull_request:
```

## Дефект 2. Job lint падав, не почавши роботу

Що було не так. У job `lint` не було кроку `actions/checkout`. Кожен job
стартує на чистій машині, тому без checkout у робочій папці немає ні коду, ні
`Makefile`.

Як побачив. Як тільки пайплайн почав запускатись на PR, `lint` упав за кілька
секунд ще на кроці «Поставити Python», а `test` і `build` були зелені.
Прогін: https://github.com/meerreelly/engineering-culture-2026/actions/runs/49155978486, повідомлення:

```
##[error]No file in /home/runner/work/engineering-culture-2026/engineering-culture-2026 matched to [**/requirements.txt or **/pyproject.toml] for pip. Make sure you have checked out the target repository, or consider removing the cache step if there are no dependencies to cache.
```

Підказка вже в самому повідомленні: «Make sure you have checked out the target
repository». `setup-python` з `cache: pip` шукає `pyproject.toml`, а його
немає, бо код не забраний. Без кешу job упав би на `make lint` з
`No rule to make target`.

Як полагодив. Додав першим кроком `lint` `uses: actions/checkout@v7`, як в
інших двох job, коміт `16750af`.

## Дефект 3. Job test був зеленим, коли тести падали

Що було не так. На кроці «Тести» стояло `continue-on-error: true`. Із ним
крок, який упав, не валить job, тому `test` завжди зелений. Required check на
такому job нічого не охороняє.

Як побачив. Пайплайн уже був повністю зелений, і я перевірив, чи вміє `test`
червоніти: навмисно зламав `test_patch_unknown_id_returns_404` (коміт
`253e6d4`) і запушив. У прогоні https://github.com/meerreelly/engineering-culture-2026/actions/runs/49156195959 лог job `test`
закінчувався так:

```
tests/test_update.py:44: AssertionError
========================= 1 failed, 16 passed in 0.56s =========================
make: *** [Makefile:32: test] Error 1
```

а сам job `test` був зеленим. Червоним став тільки `build`, бо він теж ганяє
тести, але без `continue-on-error`.

Як полагодив. Прибрав рядок `continue-on-error: true`, коміт `931cbd0`.
Наступний прогін з тим самим зламаним тестом, https://github.com/meerreelly/engineering-culture-2026/actions/runs/49156314455,
показав `test` червоним. Після цього повернув тест (коміт `05928fa`).

## Як перевіряти пайплайн надалі

Перш ніж довіряти зеленому, переконатись, що він уміє бути червоним: зламати
один тест і подивитись саме на job `test`, а не на загальний колір прогону.
