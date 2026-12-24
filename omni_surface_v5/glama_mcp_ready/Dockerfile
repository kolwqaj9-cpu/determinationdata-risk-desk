FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir duckdb requests
COPY mcp_server.py /app/mcp_server.py
ENTRYPOINT ["python", "/app/mcp_server.py"]
