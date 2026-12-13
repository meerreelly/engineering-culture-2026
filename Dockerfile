# Образ сервісу «Скинемось». Збирається через `make build`, у релізі через
# release.yml з тегом версії.

FROM python:3.12-slim

WORKDIR /app

# Конфігурація приходить зі змінних оточення, `.env` в образ не потрапляє.
# В образі задано тільки те, без чого він не працює: шлях до коду в src/ і
# хост 0.0.0.0, бо 127.0.0.1 усередині контейнера недосяжний ззовні. Перші дві
# змінні прибирають байткод і буферизацію, щоб логи виходили одразу.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Залежності окремим шаром до коду: поки requirements.txt не змінився, шар
# береться з кешу, і зміна коду перезбирає лише останній шар.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Тільки код. Ніякого `COPY . .`, інакше в образ поїхали б .env, .git і тести.
COPY src/ ./src/

# Процес не від root: якщо в сервісі знайдеться вразливість, вона не дасть
# прав root усередині контейнера.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Та сама точка входу, що й у `make run`: хост і порт беруться з оточення.
EXPOSE 8000
CMD ["python", "-m", "app"]
