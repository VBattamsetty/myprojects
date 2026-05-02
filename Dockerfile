FROM python:3.11-slim

# Install uv
RUN pip install --no-cache-dir uv

# Set working directory
WORKDIR /app

# Copy dependency files first (layer cache optimisation)
COPY pyproject.toml uv.lock /app/

# Install dependencies using uv sync
RUN uv sync

# Copy application code
COPY app.py /app/

# Cloud Run expects the app to listen on port 8080
EXPOSE 8080

ENV PYTHONUNBUFFERED=1

# Run with uv's managed virtual environment
CMD ["uv", "run", "python", "app.py"]
