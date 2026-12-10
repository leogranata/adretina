# Análisis de contenido de publicidad política brasileña — síntesis

Investigación (2026-08-02) sobre qué codifica el campo brasileño/latinoamericano y qué
le falta a un esquema importado de EE.UU. 20 hallazgos verificados (3 votos adversariales),
5 refutados. Complementa `research_codebooks.md` (canon internacional).

## Hay tradición metodológica brasileña propia (no hay que importar todo)

La fuente de datos primaria del campo es el **HGPE** (Horário Gratuito de Propaganda
Eleitoral), el bloque de aire gratuito obligatorio por ley. Tres tradiciones verificadas:

1. **Cervi (2011)**, *Opinião Pública* 17(1) — instrumento cuantitativo para elecciones
   proporcionales, en 3 bloques: **indexadoras** (fecha, tipo de orador, posición en el
   programa, número do candidato, partido, sexo, tipo de candidato, duración),
   **semânticas** (menciones a partido/coligação/organización social, etnia, geografía,
   profesión, religión, apelaciones de voto, temas) y **simbólicas** (símbolos visuales).
2. **Panke & Cervi (2011)**, *Revista Contemporânea* (UFBA) — método mixto con taxonomía
   de temas propia: saúde, educação, segurança, infraestrutura, candidato, economia,
   Brasil, temas político/sociais, meio ambiente, desqualificação, relações internacionais;
   + dimensiones desqualificação / propostas / autopromoção.
3. **Figueiredo, Aldé, Dias & Jorge (1998/2000)**, grupo Doxa-IUPERJ — "estratégias de
   persuasão": objetivo de cada mensaje = **exaltação / ataque / defesa**, + duración y
   naturaleza del ataque (personal / político / mixto). Base de Panke y Cervi.

## Lo que SÍ se traslada del canon de EE.UU. (verificado)

- **Negatividad de Geer**: se usa verbatim en Brasil ("qualquer crítica dirigida a um
  candidato por um adversário"), cruzada con tipo de ataque. (Borba, varios años)
- **CAP tiene capítulo brasileño** (codebook CAP-Brasil, compagendas) — nuestro
  `cap_major_topic` es válido para Brasil. Coexiste con MARPOR (22 categorías) y con la
  taxonomía nativa de Panke/Cervi. No hay una única; se elige/combina.
- Distinción comparativa-vs-directa y efecto bumerangue.

## Lo que NO encaja (verificado) — y hay que ajustar

- **Tono WMP (Promote/Attack/Contrast) NO es el estándar brasileño.** Brasil usa la
  teoría funcional de **Benoit (aclamação / ataque / defesa)** o el trío de Figueiredo
  (exaltação / ataque / defesa). La diferencia clave: existe **"defesa"** (responder a un
  ataque recibido), que WMP no tiene. (Borba 2014, 4.098 mensajes en 6 canales incl. Facebook)
- **Super PACs / anuncios de organizaciones independientes NO existen**: candidatos y
  partidos tienen prohibido comprar publicidad electoral paga en radio/TV. El análogo
  brasileño es la **delegación de ataques a surrogates** (garotos-propaganda, atores,
  lideranças, membros da coligação, deputados) dentro del HGPE.
- **Negatividad mucho menor**: 16% ataques vs 82% positivo (presidenciales 1989-2014),
  por el multipartidismo de dos turnos. El **turno** (1º/2º) modera la negatividad.

## Variables a AGREGAR — respaldadas por fuente brasileña verificada

| Variable propuesta (cerrada) | Qué codifica | Fuente |
|---|---|---|
| `coligacao_mencionada` (bool) | Menciona coligação/alianza partidaria | Cervi 2011 |
| `sigla_partido_mencionada` (bool) | Menciona la sigla del partido | Cervi 2011 |
| `numero_candidato_mostrado` (bool) | Muestra el número de urna | Cervi 2011; Borba & Dutt-Ross 2021 |
| `tipo_ataque` {none, politico, pessoal, misto} | Naturaleza del ataque | Figueiredo; Borba |
| `orador_tipo` {candidato, surrogate, lideranca_partidaria, membro_coligacao, cidadao, jornalista, voz_off} | Quién habla, con roles brasileños (delegación de ataque) | Borba, Veiga & Martins 2018 |
| `funcao_mensagem` {aclamacao, ataque, defesa} | Tono funcional de Benoit (reemplaza/complementa ad_tone) | Borba 2014; Benoit |
| `genero_orador` {masculino, feminino, ambos, na} | Género del orador principal | Frattari et al. 2024 |

## Variables que quedan como HIPÓTESIS (sin fuente brasileña verificada)

Bien fundadas por analogía, pero NINGUNA fuente verificada las respaldó. Marcar como no
validadas si se incorporan:
- Apelaciones religiosas / evangélicas
- Anclaje en líder nacional (lulismo / bolsonarismo)
- Clientelismo / asistencialismo
- Referencias regionales (Nordeste vs Sul)
- `federações partidárias` (introducidas en 2022; distintas de coligações)
- `espectro_ideologico` {esquerda, centro, direita}: el estudio de 2024 lo codifica, PERO
  inferir ideología del contenido roza el "no usar conocimiento externo" — riesgoso.

## Lagunas de esta investigación

- **Meta/Google Ad Library aplicada a Brasil: laguna total.** Ninguna claim verificada
  cubrió metodología para estas plataformas ni el aprovechamiento de metadatos
  (gasto/impresiones/targeting). Los estudios verificados son de HGPE (TV/radio), uno suma
  Facebook como canal (Borba 2014). Sigue abierto.
- Varias fuentes fundacionales son de 1998-2011 (pre-era digital).

## Refutadas (NO incorporar)

- 'speaker type' de 4 categorías con rol de padrinho político (voto 1-2, no confirmado).
- Regulación del TSE como reductor *sistemático* de negatividad (0-3).
- Dimensión hard/soft del estudio 2024 (1-2).
- Que el estudio 2024 se ancle en teoría de género en vez de WMP (0-3).

## Fuentes primarias

- Cervi 2011, Opinião Pública 17(1): scielo.br/j/op/a/7zf59nZRtZJTYZtTTWJMvCy
- Borba & Dutt-Ross 2021, Opinião Pública 27(3): scielo.br/j/op/a/XqfngKmMv6fCr6dyfgwNt6y
- Borba 2015, propaganda negativa presidencial: scielo.br/j/op/a/5KNbpbMWNL3tF5XLpS9wg7D
- Borba 2014, medindo propaganda negativa (6 canales): scielo.br/j/interc/a/sV8RBJwFLp8jXSSTp8rT9WQ
- Borba, Veiga & Martins 2018, RBCP 25 (surrogates): scielo.br/j/rbcpol/a/xtNW7RKjzCn3hpZVjH3Wcgc
- Panke & Cervi 2011, Revista Contemporânea (UFBA): periodicos.ufsm.br/ccomunicacao/article/view/68073
- Ênfase seletiva 2022, Opinião Pública 30(1) 2024: periodicos.sbu.unicamp.br/ojs/index.php/op/article/view/8676884
- Frattari et al. 2024, Novos Olhares (USP): revistas.usp.br/novosolhares/en/article/view/240892
- CAP-Brasil codebook: minio.la.utexas.edu/compagendas/codebookfiles/CodeManual_Junho_2019.pdf
