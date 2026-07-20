# Usa Python 
FROM python:3.10-slim

# Instala FFmpeg (necesario para Whisper)
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

# Instala Poetry
RUN pip install poetry

WORKDIR /app

# Copia solo lo necesario para instalar primero
COPY pyproject.toml poetry.lock ./
RUN poetry config virtualenvs.create false && poetry install --no-interaction --no-ansi

# Copia todo el código del proyecto
COPY . .

# Comando para arrancar
CMD ["python", "src/interfaz.py"]