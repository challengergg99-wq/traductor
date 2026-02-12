# 1. Imagen base con Python
FROM python:3.10-slim

# 2. Instalar dependencias del sistema (FFmpeg para Whisper)
RUN apt-get update && apt-get install -y ffmpeg git && rm -rf /var/lib/apt/lists/*

# 3. Instalar Poetry
RUN pip install poetry

# 4. Configurar directorio de trabajo
WORKDIR /app

# 5. Copiar archivos de dependencias
COPY pyproject.toml poetry.lock ./

# 6. Instalar dependencias del proyecto (sin crear entorno virtual interno)
RUN poetry config virtualenvs.create false && poetry install --no-interaction --no-ansi

# 7. Copiar el resto del código
COPY . .

# 8. Comando para ejecutar (ajusta al nombre de tu script)
CMD ["python", "src/traductor.py"]