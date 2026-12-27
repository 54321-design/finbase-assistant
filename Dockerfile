FROM node:20-slim AS web
WORKDIR /web
COPY frontend .
RUN npm install && npm run build
FROM python:3.11-slim
WORKDIR /srv/backend
COPY backend .
RUN pip install --no-cache-dir -r requirements.txt && python -c "from app.retriever import Retriever; Retriever()"
COPY --from=web /web/dist /srv/frontend/dist
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
