FROM python:3.12-slim

WORKDIR /app

COPY src/ ./src/

RUN useradd --create-home --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /app

USER appuser

ENV PORT=8080
EXPOSE 8080

HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=5 \
    CMD python -c "import json,urllib.request;print(json.load(urllib.request.urlopen('http://127.0.0.1:8080/health'))['status'])"

CMD ["python", "-m", "src.app"]
