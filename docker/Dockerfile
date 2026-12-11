FROM python:3.12-slim
LABEL org.opencontainers.image.title="ddr-lattice" \
      org.opencontainers.image.description="Hash a U.S. EIN locally and read its row out of the Determination Data lattice" \
      org.opencontainers.image.url="https://determinationdata.com" \
      org.opencontainers.image.source="https://github.com/kolwqaj9-cpu/determinationdata-risk-desk" \
      org.opencontainers.image.licenses="CC-BY-4.0"
WORKDIR /app
COPY lookup.py /app/lookup.py
ENTRYPOINT ["python", "/app/lookup.py"]
