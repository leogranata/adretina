# Registro de decisiones

Toda decisión que afecte el **schema** (campos, valores) o las **reglas para
poblarlo** (definiciones, criterios de codificación) se registra acá: el QUÉ,
el PORQUÉ y la EVIDENCIA. Es un documento vivo — cada cambio futuro suma una
entrada, no se reescribe la historia.

Formato: fecha · decisión · motivo · evidencia/fuente.

> **Nota sobre nombres de archivo:** las entradas son históricas y mencionan las
> versiones intermedias (`prompt_v3.txt`, `prompt_v4.txt`, `out_v4/`, etc.). En el
> repo solo queda la versión final: `prompt.txt`, `schema.py`, `out/` y
> `docs/schema.md`. Las versiones anteriores están en el historial de git.

Documentos relacionados:
- `docs/research_codebooks.md` — canon internacional (WMP/CAP/Videostyle/Geer/Ridout).
- `docs/schema.md` — procedencia campo por campo del schema actual.

---

## Regla de diseño transversal

**D0 · Preferir campos cerrados (enum/booleano) sobre listas y texto libre.**
- *Por qué:* solo los campos escalares cerrados son reproducibles a `temperature=0`;
  los de lista/texto libre varían entre corridas idénticas y no son agregables.
- *Evidencia:* medición de consistencia v2 (2026-08-02): campos de lista/texto ~25%
  de estabilidad; campos cerrados ~100%. Confirmado en v3: ~25 de 29 campos cerrados
  al 100%. Ver `gemini-temp0` en memoria y sección "validación" abajo.

**D0b · Regla general de populado de booleanos.** Un booleano codifica
PRESENCIA/AUSENCIA según la intención del anuncio, no la reacción del codificador;
ante duda razonable, `false`. Prefijos `f_` = anunciante favorecido, `o_` = oponente.
- *Por qué:* alinear con la práctica de WMP y reducir la variación por criterio.

---

## Decisiones (cronológico)

### 2026-08-02

**D1 · Modelo por defecto: `gemini-flash-latest` (no `gemini-2.5-pro`).**
- *Por qué:* 2.5-pro está bloqueado en el free tier de la API (necesita billing).
  Flash permite iterar gratis. La comparación pro-vs-flash queda pendiente para cuando
  haya billing.
- *Evidencia:* API devolvió `429 RESOURCE_EXHAUSTED, limit: 0` para 2.5-pro.

**D2 · Criterio de aceptación de un campo = reproducibilidad, no solo plausibilidad.**
- *Qué:* un campo se acepta como agregable solo si es estable entre corridas idénticas
  (temp=0), medido con `consistencia.py`.
- *Por qué:* los JSON siempre se ven prolijos; la estabilidad es el filtro real.
- *Evidencia:* dos corridas del mismo video daban distinto en v2 (idioma, buckets, nº de ítems).

**D3 · Anclar el schema en el canon académico del campo.**
- *Qué:* toda variable y sus valores deben existir en un codebook reconocido
  (WMP, CAP, Videostyle, Geer, Ridout & Searles) o marcarse explícitamente como extensión.
- *Por qué:* que un experto reconozca el esquema como legítimo, no atributos inventados.
- *Evidencia:* deep-research 1 (13 hallazgos verificados). Ver `research_codebooks.md`.

**D4 · Nomenclatura canónica en inglés** (`ad_tone`, `per_ply`, `f_camera`, `voice`,
`cap_major_topic`), no slugs en español.
- *Por qué:* los nombres del campo académico son la señal de legitimidad; un experto
  los reconoce al instante.

**D5 · Tono = convención WMP `ad_tone` (promote/attack/contrast/unclear),** NO la de
CMAG (positive/negative/contrast).
- *Por qué:* es la variable más fiable del canon y el estándar de referencia.
- *Evidencia:* WMP κ 0.885 (94% acuerdo).

**D6 · Temas = CAP, 21 temas mayores** (`cap_major_topic`), NO la lista `issueNN` de WMP.
- *Por qué:* `issueNN` es una lista de temas específicos de EE.UU. (Gun Control, Abortion);
  CAP fue diseñado para comparación transnacional → trasladable a Brasil.
- *Regla de populado:* codificar por el área de política SUSTANTIVA predominante, no por
  la población objetivo ni el instrumento; un solo tema principal.
- *Evidencia:* CAP Master Codebook; regla verbatim del PAP 2019.

**D7 · Apelaciones emocionales: las 6 de WMP** (fear, enthusiasm, anger, pride, humor,
sadness), no solo las 4 validadas por Ridout & Searles.
- *Por qué:* más cobertura; se testea empíricamente cuáles discriminan y cuáles son estables.

**D8 · Campo de texto libre único: `ad_summary`, marcado "solo QA, no se agrega".**
- *Por qué:* el texto libre no es reproducible (20% de estabilidad), pero sirve para que un
  humano verifique el resto. Se aísla y se excluye de cualquier conteo.

**D9 · Idioma de salida = portugués en los campos de texto** (`ad_summary`, `geo_unit`).
- *Por qué:* el modelo flip-flopeaba entre español y portugués, metiendo variación espuria.
- *Evidencia:* mismo video daba `tema_principal` en español una corrida y portugués la otra.

**D10 · Ámbito geográfico: `geo_scope` cerrado + `geo_unit` (texto).**
- *Por qué:* la categoría (nacional/estadual/municipal) era estable pero el string libre no
  (p. ej. "São Paulo" vs "estadual (São Paulo)" vs "Nacional"/"nacional"). Se separa la
  categoría agregable de la unidad.

**D11 · Extensiones no canónicas, marcadas como tales en el prompt y en `schema_v3.md`:**
`material_origin`, `ad_format` (adaptación de Videostyle), `cap_secondary_topic`,
`citizen_testimonial`, `contains_promise`, `contains_past_accomplishment`,
`contains_endorsement`, `geo_scope`/`geo_unit`.
- *Por qué:* honestidad intelectual — son decisiones nuestras o adaptaciones, sin fuente
  canónica verificada. `contains_promise` = compromiso futuro; `contains_past_accomplishment`
  = logro ya realizado (distinción temporal, hallazgo de la ronda 1).

---

### 2026-08-02 · adiciones Brasil (prompt_v4.txt)

Tras el deep-research de Brasil (`research_brasil.md`, 20 hallazgos verificados). El
schema v4 = v3 + 11 campos. Fuente por campo en `schema_v3.md` (sección v4).

**B1 · Tono: mantener `ad_tone` (WMP) Y agregar `funcao_mensagem` (Benoit), en paralelo.**
- *Qué:* dos variables de tono coexistiendo: WMP promote/attack/contrast y Benoit
  aclamacao/ataque/defesa.
- *Por qué:* el research mostró que el tono WMP NO es el estándar brasileño (Brasil usa
  Benoit/Figueiredo, que además tiene "defesa", ausente en WMP). Se mantienen ambos para
  no perder comparabilidad internacional y poder contrastar los dos marcos.
- *Evidencia:* Borba 2014 (4.098 mensajes, Benoit); revisa/ajusta la decisión D5.

**B2 · Agregar variables estructurales brasileñas verificadas:** `funcao_mensagem`,
`tipo_ataque`, `orador_tipo` (con roles de delegación del HGPE), `genero_orador`,
`coligacao_mencionada`, `sigla_partido_mencionada`, `numero_candidato_mostrado`.
- *Por qué:* respaldadas por literatura brasileña peer-reviewed; capturan lo que el canon
  de EE.UU. no tiene (sistema PR de lista abierta, delegación de ataques a surrogates).
- *Evidencia:* Cervi 2011; Figueiredo/Doxa-IUPERJ; Borba, Veiga & Martins 2018; Frattari 2024.

**B3 · Agregar hipótesis brasileñas SIN fuente, marcadas como tales:** `apela_religiao`,
`ancla_lider_nacional`, `apela_assistencialismo`, `referencia_regional`.
- *Por qué:* rasgos muy visibles de la política brasileña; se agregan para testearlos
  empíricamente (discriminación + consistencia), marcados "hipótesis / sin fuente" en el
  prompt y en `schema_v3.md`.
- *Evidencia:* NINGUNA fuente verificada las respaldó (caveat explícito del research BR).

**B4 · Descartes del research BR** (con motivo): `espectro_ideologico` (inferir ideología
del contenido roza el "no usar conocimiento externo"); `federacao_partidaria` (subsumida
en coligação, sin fuente propia verificada); `turno` 1º/2º (metadata de campaña, no
extraíble del video).

---

## Validación (evidencia acumulada)

- **2026-08-02 · v3 validado en consistencia** (N=5, videos 000704 y 003406):
  ~25/29 campos cerrados al 100% de estabilidad, incluso poblados (contains_endorsement,
  appeal_pride, cap_major_topic, voice). Promedio ~90%+ (vs ~25% en v2 abierto).
  `per_ply` (el "más ruidoso" del canon) dio 100% en ambos. `ad_summary` 20% (esperado).

---

### 2026-08-04 · v4 corrido sobre los 10 (out_v4) — discriminación + calidad de datos

**Discriminación (resumen.py out_v4):**
- Discriminan bien: `cap_major_topic` (6 val), `ad_format` (4), `geo_scope` (4),
  `ad_tone` (3), `funcao_mensagem` (3), `per_ply` (3), `material_origin` (3),
  `voice` (3), `genero_orador` (3), y la mayoría de `appeal_*`.
- **Benoit aportó:** `funcao_mensagem` capturó un `defesa` (1/10) que `ad_tone` no puede
  expresar → valida la decisión B1 (mantener ambos tonos).
- **Hipótesis BR (B3), veredicto con datos:** `ancla_lider_nacional` (6T/4F) y
  `referencia_regional` (6T/4F) **discriminan bien** → conservar. `apela_religiao` (1/10)
  y `apela_assistencialismo` (0/10) **casi no aparecen en esta muestra** → mantener en
  observación, decidir con más videos (no descartar aún, n=10).
- **No discriminan (1 valor) en esta muestra:** `f_picture` (10 True), `coligacao_mencionada`
  (10 False), `numero_candidato_mostrado` (10 False), `music_sad`, `contains_promise`
  (10 False), `apela_assistencialismo`, `orador_tipo` (9 candidato). Nota: `coligacao` y
  `numero_candidato` en 0 es coherente con que estos son anuncios digitales de Meta, NO
  HGPE — el número de urna y la coligação son propios del HGPE. Es señal, no falla.

**Problemas de calidad de datos (envoltura, no contenido):**
- **Envoltura en lista:** 2/10 JSON vinieron como `"extraccion": [{...}]` en vez de `{...}`.
  Arreglado: run.py ahora normaliza (desenvuelve lista de 1), y resumen.py/dashboard.py
  toleran ambas formas.
- **Deriva del nombre de campo:** en 1/10 el modelo escribió `orator_tipo` en vez de
  `orador_tipo`. El nombre de la clave no es 100% estable. Mitigación futura: usar
  structured output (response_schema) para forzar el esquema, o normalizar claves al leer.

**D12 · Forzar la estructura con `response_schema` (structured output).**
- *Qué:* el esquema de los 42 campos se define una sola vez como modelo Pydantic en
  `schema.py` (`Extracao`) y se pasa como `response_schema` a Gemini en run.py y
  consistencia.py. El prompt_v4 sigue definiendo el SIGNIFICADO; el schema fija la FORMA.
- *Por qué:* elimina de raíz los problemas de calidad de datos del 2026-08-04 (envoltura
  en lista, deriva del nombre de clave orator_tipo, riesgo de valores fuera de enum).
  Convierte el schema de promesa (texto) a contrato (código) — necesario antes de escalar.
- *Evidencia:* test end-to-end (1 video) → extraccion es dict, 42 campos exactos, tipos
  correctos, validación Pydantic completa OK. No mejora el acierto, sí la consistencia
  estructural. Mantener schema.py y prompt_v4.txt alineados a mano.

## Decisiones pendientes (abiertas)

- **P1 · Campos borderline (60–80% de estabilidad):** `is_negative`, `appeal_anger`,
  `f_narrate`, `cap_secondary_topic`. Propuesta: aceptarlos reportando su tasa de
  estabilidad (como WMP hace con `per_ply`), en vez de fingir 100%. A confirmar con más videos.
- **P2 · Variables específicas de Brasil a agregar** (coligações, ancla a líder nacional,
  apelación religiosa, asistencialismo, referencias regionales). Pendiente del deep-research
  de Brasil en curso. Cada una que se agregue entra acá con su fuente.
- **P3 · `2.5-pro` vs flash:** ¿el modelo más grande estabiliza los borderline? Requiere billing.
- **P4 · CAP subtemas (220):** agregar `cap_subtopic` si el major_topic no discrimina.
