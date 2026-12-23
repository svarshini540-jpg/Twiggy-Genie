# Stage 1: Build React frontend
FROM node:22-bookworm-slim AS frontend-build

WORKDIR /frontend

COPY frontend-studio/package*.json ./
RUN npm ci

COPY frontend-studio/ ./
RUN npm run build


# Stage 2: Python production backend
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

COPY --from=frontend-build /frontend/dist /app/frontend_dist

EXPOSE 8000

CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}"]