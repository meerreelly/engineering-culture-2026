# Changelog

Усі помітні зміни «Скинемось» для тих, хто запускає сервіс або працює з його API.

Формат за [Keep a Changelog 1.1.0](https://keepachangelog.com/uk/1.1.0/), версії за
[SemVer 2.0.0](https://semver.org/lang/uk/).

## [Unreleased]

## [0.1.1] - 2026-12-13

### Changed

- **Потрібна дія при оновленні.** Змінна `APP_ENV` тепер обов'язкова: значення
  `local` за замовчуванням прибране. Без неї сервіс не стартує і пише в лог
  `RuntimeError: Змінна оточення APP_ENV не задана`. Задайте її під час запуску,
  наприклад `docker run -e APP_ENV=production ...`, або додайте
  `APP_ENV=local` у свій `.env` для локальної роботи. Так сервіс більше не
  підніметься в продакшні тихо як `local`.

## [0.1.0] - 2026-12-13

### Added

- Перший реліз: сервіс запускається однією командою з образу
  `ghcr.io/meerreelly/engineering-culture-2026:v0.1.0`, ставити Python не треба.
- Список витрат можна фільтрувати за статусом розрахунку: `GET /items?status=new`.
- Список витрат можна сортувати за датою додавання в обидва боки:
  `GET /items?sort=-created_at` дає найновіші першими.
- Витрату можна оновити частково: `PATCH /items/{id}` міняє назву, опис або
  статус, решта полів лишається як була.
- Перевірка живості `GET /health` повертає номер версії, тож видно, яка версія
  зараз запущена.

[Unreleased]: https://github.com/meerreelly/engineering-culture-2026/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/meerreelly/engineering-culture-2026/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/meerreelly/engineering-culture-2026/releases/tag/v0.1.0
