# Roadmap

adretina turns political video ads into structured, aggregable data. The
proof of concept works; this roadmap is about making the data trustworthy,
the codebase maintainable, and the output useful at scale.

Items are ordered by value, not by size.

## Done (proof of concept)

- [x] End-to-end pipeline: video (+ optional ad copy) -> Gemini -> validated JSON
- [x] 42-attribute schema anchored in established codebooks (Wesleyan Media
      Project, Comparative Agendas Project, Geer; Benoit / Cervi / Figueiredo for Brazil)
- [x] Structured output enforced with a Pydantic `response_schema`
- [x] Discrimination test (`resumen.py`): flags fields that never vary
- [x] Reproducibility test (`consistencia.py`): closed fields ~90%+ stable at
      `temperature=0`; free text discarded as a metric
- [x] Decision log with rationale and evidence (`docs/decisiones.md`)
- [x] Streamlit dashboard

## 1. Close the method: human agreement and model comparison

The most valuable number is still missing: how often the model agrees with a
trained human coder.

- [ ] Blind coding screen in the dashboard: a human codes each ad without
      seeing the model's answer
- [ ] Gold set of 30-50 human-coded ads
- [ ] Per-field agreement (Cohen's kappa) between model and human
- [ ] Model comparison on the same gold set (Gemini Flash, Gemini Pro, Claude,
      GPT): accuracy, stability and cost per video
- [ ] Field verdicts: keep / redefine / drop, recorded in the decision log

## 2. Engineering foundations

- [ ] Single source of truth for the schema: field definitions live in the
      Pydantic model and the prompt is generated from it (today `schema.py`
      and `prompt.txt` are aligned by hand)
- [ ] Versioned runs stored in SQLite/DuckDB instead of loose JSON files
      (run id, prompt hash, model, date)
- [ ] Single CLI: `adretina run | eval | compare`
- [ ] Unit tests for schema, normalization and metrics
- [ ] Configuration via file/env instead of hard-coded defaults

## 3. Real spend and reach data

- [ ] Pull metadata from the Meta Ad Library API (spend, impressions, payer,
      ad copy) and join it by ad ID
- [ ] Send video + copy together to the model by default
- [ ] Replace the simulated content-vs-spend view in the dashboard with real data

## 4. Natural-language access

- [ ] MCP server over the results database, so an LLM client can answer
      questions like "what share of candidate X's ads were attacks?"
- [ ] Example queries and answers in the docs

## 5. Scale

Only once the data is proven trustworthy.

- [ ] Concurrent processing with rate-limit handling
- [ ] Gemini Batch Mode for backfills
- [ ] De-duplication of repeated creatives
- [ ] Video compression before upload
- [ ] Video sourcing at scale (the real bottleneck; see `docs/sourcing_video.md`)

## 6. Beyond political ads

- [ ] Pluggable schemas: the same engine with a different codebook
- [ ] First non-political schema: commercial advertising (brand, category,
      format, offers, talent)
