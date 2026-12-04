FROM python:3.12-slim
ARG APP_RELEASE=dev
ENV APP_RELEASE=${APP_RELEASE} PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN useradd --uid 1000 --create-home app
WORKDIR /app
COPY requirements.lock ./
RUN pip install --no-cache-dir --no-deps -r requirements.lock
COPY pyproject.toml README.md ./
COPY bookstore ./bookstore
RUN pip install --no-cache-dir --no-deps -e . && pip check
USER app
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"
CMD ["uvicorn", "bookstore.main:app", "--host", "0.0.0.0", "--port", "8000"]
