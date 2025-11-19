FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY README.md ./
COPY tests ./tests

ENV PORT=8000
ENV HOST=0.0.0.0
ENV DATABASE_URL=sqlite:///./events.db

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
