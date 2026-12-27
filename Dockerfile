FROM python:3.13-alpine
WORKDIR /app
RUN pip install --no-cache-dir boto3==1.40.65
COPY bundle.py server.py ./
USER 10001:10001
CMD ["python", "-B", "server.py"]
