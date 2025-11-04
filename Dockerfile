FROM python:3.10-slim

WORKDIR /app

COPY app.py .

RUN pip install --no-cache-dir flask boto3 requests

EXPOSE 5000

CMD ["python", "app.py"]
