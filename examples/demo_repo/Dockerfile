FROM python:3.11-slim
WORKDIR /app
RUN useradd -m -u 1000 auditor || true
COPY . /app
RUN mkdir -p /app/results && chown -R 1000:1000 /app
USER 1000:1000
CMD ["python", "main.py"]
