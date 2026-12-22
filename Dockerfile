FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY pipeline/ pipeline/
COPY tests/ tests/
CMD ["python", "-m", "pipeline.check_environment"]
