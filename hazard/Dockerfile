FROM python:3.12-slim
WORKDIR /service
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py model.json ./
COPY templates/ templates/
USER 1000
CMD ["sh","-c","exec gunicorn --bind 0.0.0.0:${PORT:-8080} app:app"]
