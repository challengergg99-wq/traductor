#!/usr/bin/env python3
"""
Traductor de subtítulos y texto asiático: Japonés/Chino → Inglés → Español
Soporta archivos .vtt, .srt y .txt plano

REQUISITOS:
  pip install deep-translator

USO:
  python traductor_manga.py textos/jap.txt
  python traductor_manga.py textos/jap.vtt --salida textos/resultado_es.vtt
"""

import re
import sys
import copy
import argparse
import time
from pathlib import Path
from dataclasses import dataclass, field

try:
    from deep_translator import GoogleTranslator, MyMemoryTranslator
except ImportError:
    print("❌ Falta la librería. Instálala con:  pip install deep-translator")
    sys.exit(1)

# ─── Configuración ────────────────────────────────────────────────────────────
PAUSA = 0.4   # segundos entre peticiones
# ─────────────────────────────────────────────────────────────────────────────

# Rangos Unicode para detectar el idioma
RANGOS_KANA = [(0x3040, 0x309F), (0x30A0, 0x30FF), (0xFF65, 0xFF9F)]
RANGOS_CJK  = [(0x4E00, 0x9FFF), (0x3400, 0x4DBF), (0xF900, 0xFAFF)]

# Códigos de idioma para cada traductor
# Google usa códigos cortos; MyMemory usa códigos con región
CODIGOS = {
    #             Google   MyMemory
    "ja":        ("ja",    "ja-JP"),
    "zh-TW":     ("zh-TW", "zh-TW"),
    "zh-CN":     ("zh-CN", "zh-CN"),
    "ko":        ("ko",    "ko-KR"),
    "en":        ("en",    "en-GB"),
    "es":        ("es",    "es-ES"),
}

NOMBRES = {
    "ja":    "Japonés",
    "zh-TW": "Chino tradicional",
    "zh-CN": "Chino simplificado",
    "ko":    "Coreano",
}


# ─── Detección de idioma ──────────────────────────────────────────────────────

def detectar_idioma(texto: str) -> str:
    tiene_kana = any(
        any(s <= ord(c) <= e for s, e in RANGOS_KANA)
        for c in texto
    )
    if tiene_kana:
        return "ja"

    tiene_cjk = any(
        any(s <= ord(c) <= e for s, e in RANGOS_CJK)
        for c in texto
    )
    if tiene_cjk:
        return "zh-TW"  # chino tradicional por defecto (más común en manga/anime)

    print("\n⚠️  No se detectó idioma asiático automáticamente.")
    print("   1) Japonés")
    print("   2) Chino tradicional (Taiwan/HK)")
    print("   3) Chino simplificado (China)")
    print("   4) Coreano")
    while True:
        op = input("   Elige 1-4: ").strip()
        if op == "1": return "ja"
        if op == "2": return "zh-TW"
        if op == "3": return "zh-CN"
        if op == "4": return "ko"


# ─── Traducción ───────────────────────────────────────────────────────────────

def traducir_texto(texto: str, origen: str, destino: str) -> str:
    """
    Intenta traducir con Google primero.
    Si falla, usa MyMemory como respaldo.
    Devuelve el texto original si ambos fallan.
    """
    g_origen  = CODIGOS[origen][0]
    g_destino = CODIGOS[destino][0]
    mm_origen  = CODIGOS[origen][1]
    mm_destino = CODIGOS[destino][1]

    # Intento 1: Google Translate
    try:
        return GoogleTranslator(source=g_origen, target=g_destino).translate(texto)
    except Exception:
        pass

    # Intento 2: MyMemory
    try:
        return MyMemoryTranslator(source=mm_origen, target=mm_destino).translate(texto)
    except Exception:
        pass

    return texto  # devolver original si todo falla


def traducir_lista(textos: list[str], origen: str, destino: str) -> list[str]:
    """
    Traduce una lista de textos uno a uno con pausa entre cada uno.
    Más lento pero 100% fiable — sin problemas de separadores rotos.
    """
    resultados = []
    total = len(textos)
    for i, texto in enumerate(textos, 1):
        print(f"   [{i}/{total}]...", end="\r")
        traducido = traducir_texto(texto, origen, destino)
        resultados.append(traducido if traducido else texto)
        time.sleep(PAUSA)
    return resultados


# ─── Parseo de formatos ───────────────────────────────────────────────────────

@dataclass
class Bloque:
    numero:       str       = ""
    timestamp:    str       = ""
    lineas:       list[str] = field(default_factory=list)
    es_encabezado: bool     = False


def parsear_vtt_srt(contenido: str) -> list[Bloque]:
    bloques = []
    lineas  = contenido.splitlines()
    i = 0

    # Encabezado WEBVTT
    if lineas and "WEBVTT" in lineas[0]:
        bloques.append(Bloque(es_encabezado=True, lineas=[lineas[0]]))
        i = 1

    while i < len(lineas):
        if lineas[i].strip() == "":
            i += 1
            continue

        bloque = Bloque()

        # Número de subtítulo
        if re.match(r"^\d+$", lineas[i].strip()):
            bloque.numero = lineas[i].strip()
            i += 1
            if i >= len(lineas):
                break

        # Timestamp
        if i < len(lineas) and re.match(r"[\d:.,]+ --> [\d:.,]+", lineas[i].strip()):
            bloque.timestamp = lineas[i].strip()
            i += 1
        else:
            i += 1
            continue

        # Líneas de diálogo
        while i < len(lineas) and lineas[i].strip() != "":
            bloque.lineas.append(lineas[i])
            i += 1

        if bloque.lineas or bloque.timestamp:
            bloques.append(bloque)

    return bloques


def parsear_txt(contenido: str) -> list[Bloque]:
    return [Bloque(lineas=[l]) for l in contenido.splitlines() if l.strip()]


# ─── Aplicar traducción a los bloques ────────────────────────────────────────

def tiene_contenido_traducible(texto: str) -> bool:
    """Devuelve True si la línea tiene caracteres reales que traducir."""
    return bool(re.search(r'\w', texto, re.UNICODE))


def traducir_bloques(bloques: list[Bloque], origen: str, destino: str) -> list[Bloque]:
    # Recopilar solo líneas con contenido real
    indices    = []
    a_traducir = []

    for bi, bloque in enumerate(bloques):
        if bloque.es_encabezado:
            continue
        for li, linea in enumerate(bloque.lineas):
            if linea.strip() and tiene_contenido_traducible(linea):
                indices.append((bi, li))
                a_traducir.append(linea.strip())

    total = len(a_traducir)
    print(f"   {total} líneas a traducir...")

    traducidos = traducir_lista(a_traducir, origen, destino)

    print(f"   ✅ {total} líneas traducidas.     ")

    # Reconstruir bloques con el texto traducido
    resultado = copy.deepcopy(bloques)
    for (bi, li), trad in zip(indices, traducidos):
        resultado[bi].lineas[li] = trad

    return resultado


# ─── Reconstrucción del archivo ───────────────────────────────────────────────

def reconstruir_vtt_srt(bloques: list[Bloque]) -> str:
    partes = []
    for b in bloques:
        if b.es_encabezado:
            partes.append(b.lineas[0])
            partes.append("")
            continue
        if b.numero:
            partes.append(b.numero)
        if b.timestamp:
            partes.append(b.timestamp)
        partes.extend(b.lineas)
        partes.append("")
    return "\n".join(partes)


def reconstruir_txt(bloques: list[Bloque]) -> str:
    return "\n".join(
        "\n".join(b.lineas) for b in bloques if not b.es_encabezado
    )


# ─── Principal ────────────────────────────────────────────────────────────────

def traducir_archivo(ruta_entrada: str, ruta_salida: str | None = None):
    entrada = Path(ruta_entrada)
    if not entrada.exists():
        print(f"❌ Archivo no encontrado: {ruta_entrada}")
        sys.exit(1)

    contenido = entrada.read_text(encoding="utf-8", errors="replace")
    print(f"📄 {entrada.name}  ({len(contenido)} caracteres)")

    # Detectar formato
    es_sub = "WEBVTT" in contenido or "-->" in contenido
    if es_sub:
        print("📝 Formato: Subtítulos (VTT/SRT)")
        bloques     = parsear_vtt_srt(contenido)
        reconstruir = reconstruir_vtt_srt
    else:
        print("📝 Formato: Texto plano")
        bloques     = parsear_txt(contenido)
        reconstruir = reconstruir_txt

    # Detectar idioma con el texto real de los diálogos
    muestra = " ".join(
        " ".join(b.lineas) for b in bloques if not b.es_encabezado
    )[:500]
    idioma = detectar_idioma(muestra)
    nombre = NOMBRES.get(idioma, idioma)
    print(f"🔍 Idioma: {nombre}\n")

    # Paso 1: Asiático → Inglés
    print(f"🔄 Paso 1/2: {nombre} → Inglés...")
    bloques_en = traducir_bloques(bloques, idioma, "en")
    print()

    # Paso 2: Inglés → Español
    print("🔄 Paso 2/2: Inglés → Español...")
    bloques_es = traducir_bloques(bloques_en, "en", "es")
    print()

    # Guardar
    if ruta_salida is None:
        ruta_salida = entrada.parent / (entrada.stem + "_es" + entrada.suffix)

    salida = Path(ruta_salida)
    salida.write_text(reconstruir(bloques_es), encoding="utf-8")
    print(f"💾 Guardado en: {salida.resolve()}")


def main():
    parser = argparse.ArgumentParser(
        description="Traduce VTT/SRT/TXT japonés o chino → inglés → español"
    )
    parser.add_argument("entrada", help="Archivo .vtt, .srt o .txt")
    parser.add_argument("--salida", "-o", default=None, help="Archivo de salida")
    args = parser.parse_args()
    traducir_archivo(args.entrada, args.salida)


if __name__ == "__main__":
    main()