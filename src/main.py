import os
import whisper
import google.generativeai as genai
from dotenv import load_dotenv

# Configuración de seguridad y carga de API
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def procesar_audio_completo(ruta_audio):
    """
    Motor que realiza la transcripción y traducción.
    """
    if not os.path.exists(ruta_audio):
        raise FileNotFoundError(f"No se encontró el archivo: {ruta_audio}")

    # 1. Transcripción Local con Whisper
    model = whisper.load_model("base")
    resultado = model.transcribe(ruta_audio, language='ja')
    texto_jp = resultado['text']

    # 2. Traducción con Gemini 3 Flash
    model_ai = genai.GenerativeModel('gemini-1.5-flash')
    prompt = f"Eres un traductor experto. Traduce este texto de japonés a español natural: {texto_jp}"
    
    response = model_ai.generate_content(prompt)
    
    return texto_jp, response.text