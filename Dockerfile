FROM ghcr.io/astral-sh/uv:python3.11-bookworm

WORKDIR /app

# Copy project metadata first for efficient layer caching
COPY pyproject.toml README.md ./

# Install runtime deps with uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy
RUN uv sync --no-dev

# Copy app code
COPY server.py ./

# Ensure the venv is on PATH
ENV PATH="/app/.venv/bin:${PATH}"

# Render provides $PORT; default to 8000 for local docker run
ENV PORT=8000
EXPOSE 8000

# Start FastMCP HTTP server, listening on 0.0.0.0:$PORT
CMD ["sh", "-c", "uv run fastmcp run server.py --transport http --host 0.0.0.0 --port ${PORT:-8000}"]


