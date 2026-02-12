import whisper
import os

def generar_transcripcion(ruta_audio, modelo_tamano="base"):
    """
    Carga Whisper localmente y transcribe un archivo de audio.
    Modelos disponibles: tiny, base, small, medium, large
    """
    if not os.path.exists(ruta_audio):
        print(f"Error: No se encontró el archivo en {ruta_audio}")
        return None

    print(f"Cargando modelo Whisper '{modelo_tamano}'... (esto puede tardar la primera vez)")
    model = whisper.load_model(modelo_tamano)
    
    print("Iniciando transcripción... Ten paciencia, depende de tu CPU/GPU.")
    # Detectamos el idioma japonés automáticamente o lo forzamos con language='ja'
    resultado = model.transcribe(ruta_audio, language='ja', verbose=True)
    
    return resultado

if __name__ == "__main__":
    # Prueba rápida
    archivo = "data/mi_audio_japones.mp3" # Asegúrate de tener un audio aquí
    transcripcion = generar_transcripcion(archivo)
    
    if transcripcion:
        print("\n--- Texto Detectado ---")
        print(transcripcion["text"])