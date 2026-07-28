# OrkestrAI — TEK SERVİS (tek link) Docker imajı.
# FastAPI hem REST API'yi hem de React arayüzünü aynı domain'den sunar.
# Build context = repo kökü olmalı (hem frontend/ hem backend/ kopyalanır).

# ---- 1) Frontend build ----
FROM node:20-slim AS frontend
WORKDIR /fe
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
# Aynı origin'den servis edileceği için API adresi görecelidir (boş = same-origin)
ENV VITE_API_URL=""
RUN npm run build

# ---- 2) Backend + derlenmiş frontend ----
FROM python:3.12-slim
WORKDIR /app

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/app ./app
# React build'i FastAPI'nin sunacağı klasöre koy
COPY --from=frontend /fe/dist ./frontend_dist

# Railway $PORT'u enjekte eder; lokalde 8000'e düşer.
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
