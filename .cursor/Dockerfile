FROM python:3.10-slim
WORKDIR /workspace
RUN apt-get update && apt-get install -y git build-essential curl && rm -rf /var/lib/apt/lists/*
RUN pip install --upgrade pip
RUN pip install pytest numpy pandas scikit-learn networkx fastapi click flask requests pyyaml black flake8 mypy
ENV PYTHONPATH=/workspace
ENV PHOENIX_ENV=development
RUN mkdir -p /workspace/phoenix-memory/modules