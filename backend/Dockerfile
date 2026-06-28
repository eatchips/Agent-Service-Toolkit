ARG PYTHON_BASE_IMAGE=python:3.12-slim
FROM ${PYTHON_BASE_IMAGE}

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /workspace

COPY backend/pyproject.toml /workspace/backend/pyproject.toml
COPY agents/pyproject.toml /workspace/agents/pyproject.toml
COPY agents/src /workspace/agents/src
COPY backend/app /workspace/backend/app

RUN pip install --upgrade pip \
    && pip install -e /workspace/agents \
    && pip install -e /workspace/backend

WORKDIR /workspace/backend

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
