# Glama MCP self-check image — stdlib-only stdio server, zero external deps
FROM python:3.11-slim
WORKDIR /app
COPY determinationdata_risk_desk /app/determinationdata_risk_desk
COPY server.json /app/server.json
COPY assets/icon.svg /app/assets/icon.svg
# readOnlyHint: every tool in server.json is annotated read-only (no writes, no secrets)
ENTRYPOINT ["python", "-m", "determinationdata_risk_desk.mcp_server"]
