#!/usr/bin/env python3
"""
adretina - extraccion de atributos de anuncios politicos con Gemini.

Uso:
    export GEMINI_API_KEY=...
    python run.py
    python run.py --force          # reprocesa todo

Estructura esperada:
    videos/
        2429440537465806.mp4
        2429440537465806.txt      <- copy del anuncio (opcional)
        ...
    out/
        2429440537465806.json     <- resultado

Los videos ya procesados se saltean salvo que uses --force.
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

from google import genai
from google.genai import errors, types

from schema import Extracao

VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}


def cargar_copy(video: Path) -> str | None:
    """Busca un .txt con el mismo nombre que el video."""
    txt = video.with_suffix(".txt")
    if txt.exists():
        contenido = txt.read_text(encoding="utf-8").strip()
        return contenido or None
    return None


def esperar_activo(client, archivo, timeout=600):
    """Gemini procesa el video despues de subirlo. Hay que esperar."""
    inicio = time.time()
    while archivo.state.name == "PROCESSING":
        if time.time() - inicio > timeout:
            raise TimeoutError(f"timeout procesando {archivo.name}")
        time.sleep(5)
        archivo = client.files.get(name=archivo.name)
    if archivo.state.name == "FAILED":
        raise RuntimeError(f"Gemini fallo procesando {archivo.name}")
    return archivo


# Errores temporales de la API (sobrecarga / limite de tasa): vale la
# pena reintentar. Cualquier otro error se propaga de inmediato.
REINTENTABLES = {429, 500, 503}
ESPERAS = [15, 30, 60, 120]  # segundos entre intentos


def generar_con_reintentos(client, modelo: str, partes):
    """generate_content con reintentos ante errores temporales.

    Reintenta solo la generacion: el video ya subido se reutiliza.
    """
    for intento, espera in enumerate([0] + ESPERAS):
        if espera:
            print(f"    reintento {intento}/{len(ESPERAS)} en {espera}s ...",
                  flush=True)
            time.sleep(espera)
        try:
            return client.models.generate_content(
                model=modelo,
                contents=partes,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=Extracao,
                    temperature=0,
                ),
            )
        except errors.APIError as e:
            # La cuota diaria no se libera en minutos: no tiene sentido esperar.
            cuota_diaria = "PerDay" in str(e)
            if (e.code not in REINTENTABLES or cuota_diaria
                    or intento == len(ESPERAS)):
                raise
            print(f"    {e.code} {e.status}: error temporal de la API",
                  flush=True)


def analizar(client, modelo: str, prompt: str, video: Path, copy: str | None):
    subido = client.files.upload(file=video)
    subido = esperar_activo(client, subido)

    partes = [subido, prompt]
    if copy:
        partes.append(f"\n\nCopy del anuncio:\n{copy}")

    try:
        resp = generar_con_reintentos(client, modelo, partes)
        datos = json.loads(resp.text)
        # El modelo a veces envuelve el objeto en una lista [{...}]:
        # lo normalizamos a dict para que la salida sea homogenea.
        if isinstance(datos, list) and len(datos) == 1 \
                and isinstance(datos[0], dict):
            datos = datos[0]
        return datos
    finally:
        # No dejar archivos colgados en la cuenta
        try:
            client.files.delete(name=subido.name)
        except Exception:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--videos", default="videos")
    ap.add_argument("--out", default="out")
    ap.add_argument("--prompt", default="prompt.txt")
    ap.add_argument("--modelo", default="gemini-flash-latest")
    ap.add_argument("--force", action="store_true",
                    help="reprocesa aunque ya exista el json")
    args = ap.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        sys.exit("Falta GEMINI_API_KEY en el entorno.")

    prompt = Path(args.prompt).read_text(encoding="utf-8")
    dir_videos = Path(args.videos)
    dir_out = Path(args.out)
    dir_out.mkdir(parents=True, exist_ok=True)

    client = genai.Client(api_key=api_key)

    videos = sorted(p for p in dir_videos.iterdir()
                    if p.suffix.lower() in VIDEO_EXT)
    if not videos:
        sys.exit(f"No hay videos en {dir_videos}/")

    ok = fallos = 0
    for i, video in enumerate(videos, 1):
        destino = dir_out / f"{video.stem}.json"
        if destino.exists() and not args.force:
            print(f"[{i}/{len(videos)}] {video.name} - ya existe, salteo")
            continue

        copy = cargar_copy(video)
        marca = " (+copy)" if copy else ""
        print(f"[{i}/{len(videos)}] {video.name}{marca} ...", flush=True)

        try:
            datos = analizar(client, args.modelo, prompt, video, copy)
        except Exception as e:
            print(f"    ERROR: {e}")
            fallos += 1
            continue

        # Metadata de la corrida: con qué prompt y modelo se generó
        salida = {
            "_video": video.name,
            "_prompt": args.prompt,
            "_modelo": args.modelo,
            "_con_copy": copy is not None,
            "_fecha": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "extraccion": datos,
        }
        destino.write_text(
            json.dumps(salida, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        ok += 1
        print(f"    -> {destino}")

    print(f"\nListo: {ok} procesados, {fallos} fallidos.")


if __name__ == "__main__":
    main()
