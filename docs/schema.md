# Schema — procedencia campo por campo

Cada campo de `prompt.txt` (y `schema.py`) con su fuente exacta, sus valores, su estado
(canónico / adaptación / extensión) y su fiabilidad conocida. Sirve para
defender el esquema ante alguien del campo: qué es estándar, qué adaptamos
y qué inventamos.

**Estado:**
- **Canónico** = existe con ese nombre y esos valores en un codebook publicado.
- **Adaptación** = basado en el canon pero modificado para nuestro contexto
  (video digital brasileño en vez de TV de EE.UU.).
- **Extensión** = decisión nuestra, sin fuente canónica verificada.

Fuentes citadas (detalle y URLs en `research_codebooks.md`):
- **WMP** = Wesleyan Media Project, codebooks 2020 y 2022 (fuente primaria).
- **CAP** = Comparative Agendas Project, Master Codebook (21 temas).
- **Videostyle** = Johnston & Kaid, *J. of Communication* 52(2), 2002.
- **Geer** = Geer, *In Defense of Negativity*, Univ. of Chicago Press, 2006.
- **Ridout & Searles** = *Political Psychology* 32(3), 2011.

| Campo | Fuente | Valores | Estado | Fiabilidad / nota |
|---|---|---|---|---|
| `ad_summary` | — | texto (pt) | Extensión | Solo QA humano, no se agrega |
| `ad_tone` | WMP `ad_tone` | promote / attack / contrast / unclear | **Canónico** | κ 0.885 (94% acuerdo) — la más fiable del canon |
| `cnt_fin` | WMP `cnt_fin` | finishes_promoting / finishes_attacking / na | **Canónico** | Condicional (solo si contrast) |
| `is_negative` | Geer | booleano | **Canónico** | Definición: "cualquier crítica de un actor contra otro" |
| `per_ply` | WMP `per_ply` | personal_characteristics / policy_matters / both / none | **Canónico** | κ 0.53 — la más RUIDOSA del canon, incluso entre humanos |
| `cap_major_topic` | CAP Master | 21 temas + none | **Canónico** | Regla: área sustantiva predominante, un solo tema |
| `cap_secondary_topic` | CAP (adaptado) | 21 temas + none | Adaptación | CAP codifica un solo tema; el secundario es agregado nuestro |
| `f_mention` | WMP `f_mention` | booleano | **Canónico** | Anunciante mencionado por nombre |
| `f_picture` | WMP `f_picture` | booleano | **Canónico** | Anunciante mostrado |
| `f_narrate` | WMP `f_narrate` | booleano | **Canónico** | Anunciante narra |
| `f_camera` | WMP `f_camera` | booleano | **Canónico** | α 0.896 — habla a cámara |
| `o_mention` | WMP `o_mention` | booleano | **Canónico** | Oponente mencionado por nombre |
| `o_picture` | WMP `o_picture` | booleano | **Canónico** | Oponente mostrado |
| `citizen_testimonial` | Videostyle / WMP | booleano | Adaptación | WMP/Videostyle codifican testimonio ciudadano; el nombre/valor exacto no se verificó |
| `voice` | WMP `voice` | none / female / male / both | **Canónico** | α 0.928 — locución en off |
| `appeal_fear` | WMP / Ridout & Searles | booleano | **Canónico** | Miedo. Prevalencia ref. ~24% |
| `appeal_enthusiasm` | WMP / Ridout & Searles | booleano | **Canónico** | Entusiasmo. Prevalencia ref. ~84% |
| `appeal_anger` | WMP / Ridout & Searles | booleano | **Canónico** | Enojo. Prevalencia ref. ~48% |
| `appeal_pride` | WMP / Ridout & Searles | booleano | **Canónico** | Orgullo. Prevalencia ref. ~85% |
| `appeal_humor` | WMP | booleano | **Canónico** | Humor (en WMP, no en el set de 4 de Ridout & Searles) |
| `appeal_sadness` | WMP | booleano | **Canónico** | Tristeza (en WMP, no en Ridout & Searles) |
| `music_ominous` | WMP `music1` | booleano | **Canónico** | Tensa/ominosa. Acuerdo ~84%. Suele acompañar ataques |
| `music_uplifting` | WMP `music2` | booleano | **Canónico** | Alentadora. Acuerdo ~89% |
| `music_sad` | WMP `music3` | booleano | **Canónico** | Triste. Acuerdo ~90% |
| `material_origin` | — | original / appropriated / mixed | Extensión | Distingue material propio vs clip de terceros; útil pero sin fuente canónica |
| `ad_format` | Videostyle (adaptado) | monologue_to_camera / interview / news_report / produced_spot / tv_clip / third_party_testimonial / selfie / other | Adaptación | Tipos inspirados en Videostyle, adaptados a formato digital |
| `contains_promise` | — | booleano | Extensión | Orientación temporal futura. Sin fuente canónica |
| `contains_past_accomplishment` | — | booleano | Extensión | Orientación temporal pasada. Sin fuente canónica |
| `contains_endorsement` | WMP (parcial) | booleano | Extensión | WMP tiene variables de endoso/narrador; valores exactos no verificados |
| `geo_scope` | — | national / state / municipal / unclear | Extensión | Ámbito territorial. Podría cruzarse con metadata de targeting de Meta |
| `geo_unit` | — | texto (pt) o null | Extensión | UF o ciudad |

## Resumen de procedencia

- **Canónicos (23):** ad_tone, cnt_fin, is_negative, per_ply, cap_major_topic,
  f_mention, f_picture, f_narrate, f_camera, o_mention, o_picture, voice, los 6
  appeal_*, los 3 music_*.
- **Adaptaciones (3):** cap_secondary_topic, citizen_testimonial, ad_format.
- **Extensiones (5):** material_origin, contains_promise,
  contains_past_accomplishment, contains_endorsement, geo_scope/geo_unit.
- **Canónicos Brasil (7):** funcao_mensagem, tipo_ataque, orador_tipo,
  genero_orador, coligacao_mencionada, sigla_partido_mencionada,
  numero_candidato_mostrado.
- **Hipótesis a testear (4):** apela_religiao, ancla_lider_nacional,
  apela_assistencialismo, referencia_regional.
- **QA (1):** ad_summary.

## Campos específicos de Brasil

Agregados a partir del research de Brasil (`research_brasil.md`): 11 campos que
complementan los de la tabla anterior. Ver decisiones B1–B4 en `decisiones.md`.

| Campo | Fuente | Valores | Estado | Nota |
|---|---|---|---|---|
| `funcao_mensagem` | Benoit / Borba 2014 | aclamacao / ataque / defesa | **Canónico (BR)** | Tono funcional brasileño; suma "defesa", ausente en WMP. En paralelo a `ad_tone` |
| `tipo_ataque` | Figueiredo / Borba | none / politico / pessoal / misto | **Canónico (BR)** | Naturaleza del ataque |
| `orador_tipo` | Cervi 2011 / Borba 2018 | candidato / surrogate / lideranca_partidaria / membro_coligacao / cidadao / jornalista / voz_off / outro | **Canónico (BR)** | Rol del orador con delegación típica del HGPE |
| `genero_orador` | Frattari 2024 | masculino / feminino / ambos / na | **Canónico (BR)** | Género del orador principal |
| `coligacao_mencionada` | Cervi 2011 | booleano | **Canónico (BR)** | Alianza partidaria / org. social de apoyo |
| `sigla_partido_mencionada` | Cervi 2011 | booleano | **Canónico (BR)** | Sigla del partido |
| `numero_candidato_mostrado` | Cervi 2011 | booleano | **Canónico (BR)** | Número de urna |
| `apela_religiao` | — | booleano | **Hipótesis** | Sin fuente verificada; a testear |
| `ancla_lider_nacional` | — | booleano | **Hipótesis** | Anclaje en Lula/Bolsonaro etc. Sin fuente |
| `apela_assistencialismo` | — | booleano | **Hipótesis** | Transferencias/beneficios. Sin fuente |
| `referencia_regional` | — | booleano | **Hipótesis** | Identidad regional. Sin fuente |

Descartadas del research BR (con motivo): `espectro_ideologico` (inferir ideología roza
"no usar conocimiento externo"); `federacao_partidaria` (subsumida en coligação, sin
fuente propia); `turno` 1º/2º (es metadata de campaña, no se extrae del video). El tono
WMP se mantiene además del brasileño para comparabilidad internacional (decisión B1).

## Huecos conocidos (del research, sin resolver)

1. **Brasil / HGPE**: NO se verificó ningún codebook brasileño. Que el canon
   (EE.UU./Europa, TV) funcione en publicidad digital brasileña es una hipótesis
   razonable, no un hecho probado. Lo que se traslada bien: CAP (transnacional por
   diseño), issue-vs-image, tono/negatividad, emociones, videostyle. Lo específico
   de EE.UU. que NO usamos: la lista `issueNN` de WMP (temas estadounidenses como
   Gun Control, Abortion) — reemplazada por CAP.
2. **Meta Ad Library**: NO se verificó metodología para anuncios digitales. Faltan
   posibles variables de plataforma: call-to-action, targeting declarado, formato
   vertical, gasto/impresiones como proxy de estrategia.
3. **CAP subtemas**: usamos solo los 21 temas mayores. Los 220 subtemas quedan
   disponibles si el major_topic no discrimina lo suficiente.
