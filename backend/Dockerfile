FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

# Usuario sin privilegios; /data/xml es la carpeta de los XML generados.
RUN useradd --uid 10001 --no-create-home app \
    && mkdir -p /data/xml && chown app:app /data/xml

WORKDIR /app

COPY requirements.txt constraints.txt ./
RUN pip install --no-cache-dir -r requirements.txt -c constraints.txt

COPY . .

ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION
LABEL org.opencontainers.image.version=$APP_VERSION

USER app
EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=5s --start-period=60s --retries=12 \
    CMD ["python", "-c", "import json,urllib.request as u; assert json.load(u.urlopen('http://127.0.0.1:8000/health'))['database'] == 'connected'"]

# Un solo proceso: los avisos en vivo (/events/stream) viven en memoria.
# --forwarded-allow-ips: solo nginx llega al backend y fija la IP del cliente.
CMD ["sh", "-c", "python -m scripts.init_db && exec uvicorn main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips '*'"]
