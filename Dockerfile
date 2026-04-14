FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DJANGO_DEBUG=False \
    DJANGO_ALLOWED_HOSTS="*" \
    DJANGO_SECRET_KEY="change-me-before-production"

WORKDIR /app

COPY requirements.txt .

RUN pip install --upgrade pip && \
    pip install -r requirements.txt

COPY . .

RUN addgroup --system app && \
    adduser --system --ingroup app app && \
    chmod +x /app/docker-entrypoint.sh && \
    chown -R app:app /app

EXPOSE 8000

USER app

ENTRYPOINT ["/app/docker-entrypoint.sh"]

CMD ["sh", "-c", "gunicorn project.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers ${GUNICORN_WORKERS:-3} --timeout ${GUNICORN_TIMEOUT:-120} --access-logfile - --error-logfile -"]
