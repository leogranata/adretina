# Codebooks estándar de publicidad política — síntesis para el diseño del schema

Investigación (2026-08-02) sobre qué variables codifica realmente el campo, para
anclar la taxonomía de extracción en esquemas reconocidos y no en atributos inventados.
13 hallazgos verificados a alta confianza (verificación adversarial 3 votos, 0 refutados).

## Los tres esquemas canónicos

1. **Wesleyan Media Project (WMP)** y su antecesor **Wisconsin Advertising Project** —
   el estándar de referencia para análisis de contenido de anuncios políticos en video
   (EE.UU.). Codebook con ~100+ variables. Publica un codebook por ciclo (2020, 2022, 2024).
2. **Videostyle (Kaid & Johnston, 2002)** — marco de formato/producción (verbal /
   no-verbal / técnicas de producción). Histórico pero canónico.
3. **Comparative Agendas Project (CAP)** — taxonomía cerrada de temas de política
   pública (21 temas mayores, 220 subtemas). Diseñada para comparación transnacional →
   la más trasladable a Brasil.

## CONTENIDO / MENSAJE

- **Tono** (`ad_tone`, WMP): categórica única — **Contraste / Promoción / Ataque**
  (+ "no sabe"). Contraste tiene follow-up (termina promoviendo vs atacando).
  Fiabilidad muy alta (kappa 0.885, 94% acuerdo). OJO: coexiste otra convención,
  CMAG = **Positivo / Negativo / Contraste**. Hay que elegir UNA explícitamente.
- **Issue vs Image** (`per_ply`, WMP): **Ninguno / Características personales /
  Temas de política / Ambos**. Fiabilidad solo MODERADA (kappa ~0.53) incluso entre
  humanos — es la variable más ruidosa; esperar más error al automatizarla.
- **Temas de política**: WMP usa ~100 códigos binarios presente/ausente (issueNN)
  agrupados en familias (Economía, Social, Ley y orden, Bienestar, Exterior/Defensa,
  Ambiente/Energía, Salud, Otro). Son específicos de EE.UU. → NO se trasladan directo.
  Alternativa transnacional: **CAP, 21 temas mayores** (ver abajo).
- **Negatividad** (Geer, *In Defense of Negativity*, 2006): definición operativa
  canónica = **"cualquier crítica de un candidato contra otro"**; todo lo demás es
  positivo. Regla dicotómica simple. Hallazgo: los ataques se enfocan más en política
  sustantiva que en características personales.

## FORMATO / PRODUCCIÓN (Videostyle)

- **Quién habla** (WMP, binarios separados): candidato mencionado por nombre
  (`f_mention`), retratado (`f_picture`), narrando (`f_narrate`), hablando a cámara
  (`f_camera`); oponente (`o_mention`, `o_picture`). Fiabilidad alta (f_camera alfa 0.896).
- **Locución en off** (`voice`, WMP): **0 No / 1 femenina / 2 masculina / 3 ambas**
  (alfa 0.928).
- **Música** (WMP, 3 binarios independientes): `music1` ominosa/tensa, `music2`
  alentadora, `music3` triste. La música tensa suele acompañar ataques.
- **Videostyle (Kaid & Johnston)**: en anuncios de TEMA el candidato tiende a hablar
  por sí mismo a cámara; en anuncios de IMAGEN domina locutor anónimo + apelación de
  credibilidad (ethos).

## ESTRATEGIA

- **Apelaciones emocionales** (WMP, 6 binarios de presencia según la INTENCIÓN del
  creador, no la reacción del codificador): **miedo, entusiasmo, enojo, orgullo, humor,
  tristeza**. Ridout & Searles (2011) validan un subconjunto de 4 (enojo, miedo,
  entusiasmo, orgullo) fundado en la teoría de inteligencia afectiva. Prevalencias:
  orgullo 85%, entusiasmo 84%, enojo 48%, miedo 24%.
- **Valencia por posición competitiva** (Ridout & Searles): el que va ganando usa más
  emociones positivas (entusiasmo, orgullo); el que va perdiendo, más negativas (miedo,
  enojo). Variable derivable cruzando emociones con metadata de campaña.

## TAXONOMÍA CAP — 21 temas mayores (la trasladable a Brasil)

Macroeconomía; Derechos civiles y libertades; Salud; Agricultura; Trabajo y empleo;
Educación; Medio ambiente; Energía; Inmigración; Transporte; Ley, crimen y familia;
Bienestar social; Vivienda y desarrollo comunitario; Comercio interno/banca/finanzas;
Defensa; Ciencia, tecnología y comunicaciones; Comercio exterior; Asuntos internacionales
y ayuda externa; Operaciones de gobierno; Tierras públicas y agua; Cultura.

**Regla de asignación (clave para el LLM)**: cada ítem se codifica por su **única área
de política sustantiva predominante**, NO por la población objetivo ni el instrumento de
política. (Ej.: salud mental para veteranos → Salud, no Veteranos.) Para ítems que tocan
varios subtemas: usar el código general del tema o el numéricamente menor.

## Límites de esta investigación (importante)

1. **Todo el canon verificado es de EE.UU./Europa y de TV.** NO se verificó ningún
   codebook brasileño del HGPE ni análisis de contenido de campañas brasileñas.
2. **NO se verificó metodología específica para Meta/Facebook Ad Library ni Google
   Political Ads.** Anuncios digitales cortos/verticales pueden pedir variables extra
   (call-to-action, targeting declarado).
3. **Promesas vs logros y endosos**: mencionados en el pedido pero SIN fuente canónica
   verificada. WMP tiene variables de endoso/narrador ciudadano pero sus valores no se
   verificaron aquí. → En nuestro schema son extensiones defendibles, no "estándar".
4. `per_ply` (issue-vs-image) es ruidoso hasta entre humanos.
5. Conteo de issueNN de WMP: ~100 (no ~150).

## Qué se traslada a Brasil y qué no

- **Se traslada**: CAP (diseñado para comparación transnacional), issue-vs-image, tono/
  negatividad, apelaciones emocionales, Videostyle conceptual.
- **No se traslada directo**: los códigos issueNN de EE.UU. (Gun Control, Abortion en
  marco estadounidense), y la lógica del HGPE (tiempo gratuito en cadena ≠ formato pago
  de la Meta Ad Library).

## Fuentes primarias

- WMP 2020 codebook: mediaproject.wesleyan.edu/wp-content/uploads/2023/01/WMP-2020-pres-releasecodebook_v1.0-1.pdf
- WMP 2022 codebook: mediaproject.wesleyan.edu/wp-content/uploads/2025/08/WMP-2022-releasecodebook_v1.0.pdf
- Tarr, Hwang & Imai, automated coding (Political Analysis): imai.fas.harvard.edu/research/files/campvideo.pdf
- Johnston & Kaid, Videostyle (J. of Communication 52(2):281, 2002)
- Geer, *In Defense of Negativity* (Univ. of Chicago Press, 2006)
- Ridout & Searles (2011, Political Psychology 32(3):439-458): onlinelibrary.wiley.com/doi/10.1111/j.1467-9221.2010.00819.x
- CAP master codebook: comparativeagendas.net/pages/master-codebook
- PAP 2019 codebook: comparativeagendas.s3.amazonaws.com/codebookfiles/Codebook_PAP_2019.pdf
- Brasil (sin verificar como codebook, para seguir): scielo.br/j/op/a/7zf59nZRtZJTYZtTTWJMvCy (Opinião Pública)
