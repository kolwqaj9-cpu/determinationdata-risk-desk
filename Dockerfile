# syntax=docker/dockerfile:1
# Lightweight, dependency-free MCP server image for determinationdata-risk-desk.
# Build:  docker build -t determinationdata-risk-desk:0.7.0 .
# Run:    docker run --rm -i determinationdata-risk-desk:0.7.0        # MCP stdio (JSON-RPC)
# Check:  docker run --rm determinationdata-risk-desk:0.7.0 python scripts/mcp_selfcheck.py
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app:/app/linter \
    TEMP=/tmp

LABEL org.opencontainers.image.title="determinationdata-risk-desk" \
      org.opencontainers.image.description="Zero-key MCP stdio server + client for the Determination Data statutory risk desk (late-remittance register, blind probe, free-tier statutory metadata)" \
      org.opencontainers.image.url="https://determinationdata.com" \
      org.opencontainers.image.source="https://github.com/kolwqaj9-cpu/determinationdata-risk-desk" \
      org.opencontainers.image.version="0.7.0" \
      org.opencontainers.image.licenses="MIT"

WORKDIR /app

COPY determinationdata_risk_desk ./determinationdata_risk_desk
COPY linter/linter_mcp_server.py linter/linter_cli.py ./linter/
COPY scripts/mcp_selfcheck.py ./scripts/mcp_selfcheck.py
COPY statutory-desk/data/sd_verification_sample.csv ./statutory-desk/data/sd_verification_sample.csv
COPY server.json glama.json pyproject.toml README.md LICENSE ./

RUN useradd --no-create-home --shell /usr/sbin/nologin --uid 10001 strata \
    && chown -R strata:strata /app
USER strata

# Build-time MCP introspection self-check (stdlib only, zero network):
# initialize + tools/list must report 7 tools, all with toolAnnotations + param descriptions.
RUN python scripts/mcp_selfcheck.py

ENTRYPOINT ["python", "-m", "determinationdata_risk_desk"]
