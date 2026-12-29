FROM python:3.11-slim AS builder

WORKDIR /build

# Install build deps
RUN pip install --no-cache-dir build

COPY . .

# Build wheel
RUN python -m build --wheel

# ---------------------------------------------------------------------------
# Runtime image
# ---------------------------------------------------------------------------
FROM python:3.11-slim AS runtime

WORKDIR /app

ENV AUTO_KIT_USE_LIVE_SERVICES=false

# Copy wheel from builder
COPY --from=builder /build/dist/*.whl /tmp/
RUN pip install --no-cache-dir /tmp/*.whl && rm /tmp/*.whl

# Non-root user
RUN useradd -m automationkit
USER automationkit

ENTRYPOINT ["auto-kit"]
CMD ["--help"]
