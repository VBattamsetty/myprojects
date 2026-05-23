FROM python:3.11-slim-bookworm

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Enable bytecode compilation
ENV UV_COMPILE_BYTECODE=1
# Make sure uv uses the system python
ENV UV_SYSTEM_PYTHON=1

# Copy project requirements
COPY pyproject.toml /app/

# Install the dependencies without the dev group
RUN uv sync --no-dev

# Copy the application code
COPY . /app/

EXPOSE 8000

# Run the FastAPI server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
