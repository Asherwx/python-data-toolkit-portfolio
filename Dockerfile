FROM mcr.microsoft.com/playwright/python:v1.61.0-noble

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

WORKDIR /app

COPY pyproject.toml README.md LICENSE ./
COPY src ./src
COPY sample_data ./sample_data

RUN python -m pip install --no-cache-dir . \
    && mkdir -p /app/output \
    && chown -R pwuser:pwuser /app

USER pwuser
EXPOSE 8000

CMD ["uvicorn", "data_toolkit.web.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]

