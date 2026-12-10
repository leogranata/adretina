# adretina

Extraccion de atributos estructurados de anuncios politicos usando
modelos multimodales.

## Setup

```bash
pip install google-genai
export GEMINI_API_KEY=tu_key   # ai.google.dev
```

Por defecto usa `gemini-flash-latest`, que funciona en el free tier.
`gemini-2.5-pro` da mejor calidad pero requiere billing activado en el
proyecto de Google Cloud: `python run.py --modelo gemini-2.5-pro`.

## Estructura

```
videos/
    2429440537465806.mp4      # el video
    2429440537465806.txt      # el copy del anuncio (opcional)
out/
    2429440537465806.json     # resultado
prompt.txt                    # el schema y las reglas
```

El nombre del archivo es el ID de la biblioteca de Meta, para poder
cruzar despues con la metadata (gasto, impresiones, quien pago).

## Correr

```bash
python run.py                              # usa prompt.txt -> out/
python run.py --prompt prompt_v2.txt --out out_v2
python run.py --force                      # reprocesa todo
```

Los ya procesados se saltean, asi que podes cortar y retomar.

## Comparar versiones

```bash
python resumen.py out
python resumen.py out_v2
```

Marca los campos que devuelven siempre el mismo valor o siempre vacio:
esos no discriminan y hay que redisenarlos o descartarlos.

## Metodo

Cada corrida guarda que prompt, que modelo y si tenia copy. Para que la
comparacion sea valida, todos los videos de una corrida tienen que
haberse procesado igual. No cambies el prompt a mitad de camino: creas
un prompt_v2.txt y corres todo de nuevo en otra carpeta.

`temperature=0` para que dos corridas del mismo video den lo mismo. Si
igual varian, ese campo no es estable y no se puede agregar.
