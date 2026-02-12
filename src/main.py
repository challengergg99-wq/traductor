import whisper

def test_whisper():
    print("Cargando modelo... esto confirmará que todo está bien instalado.")
    # Usamos el modelo 'base' para una prueba rápida
    model = whisper.load_model("base")
    print("¡Modelo cargado con éxito! Tu entorno profesional está listo.")

if __name__ == "__main__":
    test_whisper()