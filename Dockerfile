
FROM python:3.9-slim-bullseye

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# O comando que será executado quando o contêiner iniciar
CMD ["python", "main.py"]