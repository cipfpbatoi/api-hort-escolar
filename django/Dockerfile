FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY django/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY django/ ./
COPY dades-demo.json /demo/dades-demo.json
COPY comprova_json.py /demo/comprova_json.py
RUN mkdir -p /data

CMD ["sh", "arranca.sh"]
