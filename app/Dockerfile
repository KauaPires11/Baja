# Imagem da aplicação web (Python + Flask)
FROM python:3.12-slim

WORKDIR /app

# Instala as dependências primeiro (aproveita o cache do Docker)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o código da aplicação
COPY . .

EXPOSE 5000
CMD ["python", "app.py"]
