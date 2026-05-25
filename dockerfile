FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN pip install uv
RUN uv sync --frozen

COPY data/ ./data/
COPY scripts/ ./scripts

CMD ["uv", "run", "scripts/app.py"]