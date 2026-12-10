#!/usr/bin/env python3
"""
Mide la consistencia del modelo: corre cada video N veces con el mismo
prompt y temperature=0, y reporta cuan estable es cada campo entre
corridas.

La logica: con temperature=0 dos corridas del mismo video deberian dar
lo mismo. Si un campo varia, no es agregable, por bueno que se vea en
una corrida suelta. Este script mide ese "si un campo varia" en vez de
suponerlo.

Sube cada video una sola vez y repite solo la generacion, para separar
el no-determinismo del modelo del ruido de subir el archivo.

Uso:
    export GEMINI_API_KEY=...
    python consistencia.py --n 5
    python consistencia.py --videos _cons_videos --n 4 --modelo gemini-2.5-pro

Campos escalares (string/bool/null): estables si las N corridas dan el
mismo valor. Se reporta la fraccion que coincide con el valor modal.

Campos de lista: se compara el conjunto de valores (normalizado a
minusculas). Se reporta cuantas corridas dan el conjunto identico al
modal y el solapamiento promedio (Jaccard). El fraseo libre hace que
casi nunca sean identicos; el Jaccard muestra si al menos coinciden en
el fondo.
"""

import argparse
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

from google import genai
from google.genai import types

from run import esperar_activo, VIDEO_EXT
from schema import Extracao


def _generar(client, modelo, prompt, subido):
    resp = client.models.generate_content(
        model=modelo,
        contents=[subido, prompt],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Extracao,
            temperature=0,
        ),
    )
    return json.loads(resp.text)


def medir_video(client, modelo, prompt, video, n, pausa):
    """
    Sube el video una vez y genera n veces. Devuelve lo que haya podido
    completar (puede ser < n si se topa con el limite diario). Respeta
    el limite por minuto esperando `pausa` seg entre llamadas y
    reintentando una vez ante un 429 de rate por minuto.
    """
    subido = client.files.upload(file=video)
    subido = esperar_activo(client, subido)
    corridas = []
    max_intentos = 4
    try:
        for i in range(n):
            for intento in range(1, max_intentos + 1):
                try:
                    corridas.append(_generar(client, modelo, prompt, subido))
                    print(f"    corrida {i + 1}/{n} ok", flush=True)
                    break
                except Exception as e:
                    msg = str(e)
                    # transitorios: rate por minuto (429) o modelo caido (503)
                    transitorio = ("PerMinute" in msg
                                   or "UNAVAILABLE" in msg
                                   or "503" in msg)
                    if transitorio and intento < max_intentos:
                        espera = pausa * intento  # backoff lineal
                        print(f"    corrida {i + 1}/{n} transitorio "
                              f"({msg[:40]}...), espero {espera:.0f}s "
                              f"y reintento", flush=True)
                        time.sleep(espera)
                        continue
                    # limite diario u otro error definitivo: cortar el video
                    print(f"    corrida {i + 1}/{n} FALLO: {msg[:80]}",
                          flush=True)
                    raise _Corte(corridas) from e
            if i < n - 1:
                time.sleep(pausa)
    finally:
        try:
            client.files.delete(name=subido.name)
        except Exception:
            pass
    return corridas


class _Corte(Exception):
    """Corta la medicion de un video pero conserva lo ya hecho."""
    def __init__(self, parciales):
        self.parciales = parciales


def norm_set(lista):
    """Lista de valores -> set de strings normalizados."""
    return frozenset(str(x).strip().lower() for x in lista)


def jaccard(a, b):
    if not a and not b:
        return 1.0
    u = a | b
    return len(a & b) / len(u) if u else 1.0


def analizar_campo(valores_por_corrida):
    """
    valores_por_corrida: lista (una por corrida) del valor de UN campo.
    Devuelve (tipo, estabilidad, detalle) donde estabilidad in [0,1].
    """
    n = len(valores_por_corrida)
    es_lista = any(isinstance(v, list) for v in valores_por_corrida)

    if es_lista:
        sets = [norm_set(v if isinstance(v, list) else [])
                for v in valores_por_corrida]
        modal, _ = Counter(sets).most_common(1)[0]
        exactos = sum(1 for s in sets if s == modal)
        jac = sum(jaccard(s, modal) for s in sets) / n
        largos = [len(s) for s in sets]
        detalle = (f"set identico {exactos}/{n}, "
                   f"jaccard prom {jac:.2f}, "
                   f"n_items {min(largos)}-{max(largos)}")
        return "lista", exactos / n, detalle
    else:
        vals = ["∅" if v is None else str(v) for v in valores_por_corrida]
        modal, cnt = Counter(vals).most_common(1)[0]
        detalle = f"modal '{modal[:40]}' {cnt}/{n}"
        if len(set(vals)) > 1:
            otros = [v for v in vals if v != modal]
            detalle += f" | otros: {set(otros)}"
        return "escalar", cnt / n, detalle


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--videos", default="_cons_videos")
    ap.add_argument("--prompt", default="prompt.txt")
    ap.add_argument("--modelo", default="gemini-flash-latest")
    ap.add_argument("--n", type=int, default=5,
                    help="corridas por video")
    ap.add_argument("--pausa", type=float, default=13,
                    help="seg entre llamadas (free tier flash = 5/min)")
    args = ap.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        sys.exit("Falta GEMINI_API_KEY en el entorno.")

    prompt = Path(args.prompt).read_text(encoding="utf-8")
    dir_videos = Path(args.videos)
    videos = sorted(p for p in dir_videos.iterdir()
                    if p.suffix.lower() in VIDEO_EXT)
    if not videos:
        sys.exit(f"No hay videos en {dir_videos}/")

    client = genai.Client(api_key=api_key)

    # estabilidad[campo] = lista de estabilidades (una por video)
    estabilidad = {}
    tipos = {}

    for i, video in enumerate(videos, 1):
        print(f"[{i}/{len(videos)}] {video.name} x{args.n} ...", flush=True)
        try:
            corridas = medir_video(client, args.modelo, prompt,
                                   video, args.n, args.pausa)
        except _Corte as c:
            corridas = c.parciales  # conservar lo que se alcanzo a medir
        except Exception as e:
            print(f"    ERROR: {e}")
            continue

        if len(corridas) < 2:
            print(f"    solo {len(corridas)} corrida(s), no alcanza para "
                  f"medir consistencia; salteo\n")
            continue
        if len(corridas) < args.n:
            print(f"    PARCIAL: {len(corridas)}/{args.n} corridas "
                  f"(cuota); mido con lo que hay")

        exts = [c.get("extraccion", c) for c in corridas]
        campos = set()
        for e in exts:
            campos.update(e.keys())

        print(f"    --- {video.name} ---")
        for campo in sorted(campos):
            vals = [e.get(campo) for e in exts]
            tipo, est, detalle = analizar_campo(vals)
            tipos[campo] = tipo
            estabilidad.setdefault(campo, []).append(est)
            marca = "OK " if est == 1.0 else ("~  " if est >= 0.6 else "XX ")
            print(f"    {marca}{campo}: {est:.0%}  ({detalle})")
        print()

    # Resumen agregado
    print("=" * 60)
    print(f"RESUMEN  ({len(videos)} videos x {args.n} corridas, "
          f"modelo {args.modelo})\n")
    print("estabilidad promedio por campo (1.00 = idem en toda corrida):\n")
    filas = sorted(estabilidad.items(),
                   key=lambda kv: sum(kv[1]) / len(kv[1]), reverse=True)
    for campo, ests in filas:
        prom = sum(ests) / len(ests)
        tipo = tipos[campo]
        if prom == 1.0:
            veredicto = "AGREGABLE"
        elif prom >= 0.6:
            veredicto = "dudoso"
        else:
            veredicto = "NO AGREGABLE"
        print(f"  {prom:.0%}  {campo:24s} [{tipo:7s}] {veredicto}")


if __name__ == "__main__":
    main()
