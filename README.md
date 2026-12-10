# adretina

**Automatic, structured extraction of attributes from political video ads, using multimodal AI.**

adretina takes a political ad video (plus, optionally, the text/copy of the post) and returns a
structured JSON record with **~42 attributes** per ad: tone, negativity and type of attack,
public-policy topic, issue-vs-image focus, emotional appeals, music, who speaks on screen
(videostyle), party/coalition cues, promises, past accomplishments, endorsements, geographic
scope, and more.

The goal is to turn video, which is unstructured data, into data you can **query and aggregate at
scale**. For example: *"what share of candidate X's ads were personal attacks?"* or *"which topics
dominated the campaign in region Y?"* Today this content is only coded by hand, which is slow,
expensive and hard to replicate.

The attribute schema is not invented. It is anchored in the established codebooks of the field:
the **Wesleyan Media Project** (tone, videostyle, emotional appeals), the **Comparative Agendas
Project** (topic taxonomy), **Geer** (negativity), and, for Brazil, **Cervi** and
**Figueiredo / Doxa-IUPERJ** (HGPE structure; Benoit's acclaim / attack / defense functions). Each
field documents its source and whether it is canonical, an adaptation, or a hypothesis still to be
tested.

> **Status:** proof of concept. It was tested on 10 Brazilian political ads with a low-cost model
> (`gemini-flash-latest`). Closed fields (enums and booleans) were **~90%+ stable** across
> repeated runs. Free-text fields were not stable, so the schema was redesigned to use closed
> fields only.

## What's in the repo

```
run.py                 # extraction pipeline: videos/ -> JSON per video
schema.py              # Pydantic schema (v4) passed to Gemini as response_schema
prompt_v4.txt          # current prompt: meaning and rules for every field
prompt.txt, prompt_v3.txt   # earlier prompt versions, kept for the record
resumen.py             # discrimination check: which fields always return the same value
consistencia.py        # reproducibility check: runs each video N times, measures stability
dashboard.py           # Streamlit demo dashboard (UI in Portuguese)
out_v4/                # sample results: 10 ads processed with prompt_v4 (what the dashboard shows)
out/                   # sample results from the first version (prompt v1, free-text fields)
docs/                  # research, schema provenance, decisions log, architecture
```

The **videos are not included** (about 650 MB of third-party content). The JSON results in
`out_v4/` and `out/` are included, so you can explore the dashboard right after cloning.

## Quick start: see the dashboard (no API key needed)

Requires Python 3.10+.

```bash
git clone https://github.com/leogranata/adretina.git
cd adretina
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dashboard.txt
python -m streamlit run dashboard.py
```

The dashboard opens at http://localhost:8501 and reads `out_v4/` by default.

> **Note:** the **investment, impressions, reach and audience** metrics in the dashboard are
> **SIMULATED**. They illustrate the end product, which is content crossed with media metrics.
> The **content** attributes are real model output.

## Running the pipeline on your own videos

1. Get a Gemini API key at https://aistudio.google.com/apikey. The free tier is enough for
   `gemini-flash-latest`.
2. Install dependencies and set the key as an environment variable. Never commit it.

   ```bash
   pip install -r requirements.txt
   export GEMINI_API_KEY=your_key          # Windows PowerShell: $env:GEMINI_API_KEY="your_key"
   ```

3. Put the videos in `videos/`. Supported formats are `.mp4`, `.mov`, `.mkv`, `.webm` and `.m4v`.
   You can add a `.txt` file with the same name as a video to hold the ad's copy:

   ```
   videos/
       2429440537465806.mp4     # the video (ideally named with its ad-library ID,
       2429440537465806.txt     #   so results can be joined with spend/impressions later)
   ```

4. Run the extraction with the current prompt:

   ```bash
   python run.py --prompt prompt_v4.txt --out out_v4
   ```

   > Always pass `--prompt prompt_v4.txt`. The script's default is still the old `prompt.txt`,
   > which does not match the v4 schema that `run.py` enforces.

   Videos that were already processed are skipped, so you can stop and resume at any time. Use
   `--force` to reprocess everything and `--modelo gemini-2.5-pro` for higher quality. The pro
   model requires billing to be enabled on your Google Cloud project.

5. Validate the results:

   ```bash
   python resumen.py out_v4                              # fields that never vary carry no information
   python consistencia.py --n 5 --videos <folder> --prompt prompt_v4.txt   # stability across runs
   ```

## Methodology rules

- **Never change the prompt in the middle of a run.** Create a new `prompt_vN.txt` and rerun every
  video into a new output folder. Each JSON records which prompt and model produced it, and whether
  ad copy was used.
- `temperature=0` does **not** make Gemini fully deterministic. Only fields that stay stable across
  repeated runs (closed enums and booleans) are safe to aggregate.
- `schema.py` fixes the *shape* of the output and `prompt_v4.txt` fixes its *meaning*. Keep the two
  aligned, and record every schema change in `docs/decisiones.md`.

## Documentation

The docs are written in Spanish and Portuguese.

| File | Content |
|---|---|
| `docs/resumo_executivo.md` | Executive summary (PT) |
| `docs/arquitetura.md` | Architecture and technical details (PT) |
| `docs/schema_v3.md` | Field-by-field provenance of the schema (ES) |
| `docs/decisiones.md` | Decision log: what changed, why, and the evidence (ES) |
| `docs/research_codebooks.md` | Synthesis of standard political-ad codebooks (ES) |
| `docs/research_brasil.md` | Brazilian content-analysis tradition (ES) |
| `docs/sourcing_video.md` | Can the videos be obtained at scale? Platform-by-platform verdicts (ES) |

---

Two Lions Software · 2026
