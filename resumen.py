#!/usr/bin/env python3
"""
Resume una carpeta de resultados: cuantos valores distintos devolvio
cada campo. Sirve para detectar campos que no discriminan (siempre el
mismo valor) sin abrir los json uno por uno.

Uso:
    python resumen.py out
"""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


def main():
    dir_out = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
    archivos = sorted(dir_out.glob("*.json"))
    if not archivos:
        sys.exit(f"No hay json en {dir_out}/")

    valores = defaultdict(Counter)
    vacios = Counter()

    for a in archivos:
        d = json.loads(a.read_text(encoding="utf-8"))
        ext = d.get("extraccion", d)
        if isinstance(ext, list):  # el modelo a veces devuelve [{...}]
            ext = ext[0] if ext and isinstance(ext[0], dict) else {}
        for campo, val in ext.items():
            if isinstance(val, list):
                if not val:
                    vacios[campo] += 1
                for v in val:
                    valores[campo][str(v)] += 1
            else:
                if val is None:
                    vacios[campo] += 1
                else:
                    valores[campo][str(val)] += 1

    n = len(archivos)
    print(f"{n} anuncios analizados\n")

    for campo, cnt in valores.items():
        distintos = len(cnt)
        alerta = ""
        if distintos == 1 and vacios[campo] == 0:
            alerta = "  <-- SIEMPRE EL MISMO VALOR"
        elif vacios[campo] == n:
            alerta = "  <-- SIEMPRE VACIO"
        print(f"{campo}: {distintos} valores distintos, "
              f"{vacios[campo]}/{n} vacios{alerta}")
        for val, c in cnt.most_common(5):
            corto = val if len(val) < 60 else val[:57] + "..."
            print(f"    {c:>3}x  {corto}")
        print()


if __name__ == "__main__":
    main()
