# adretina — Arquitetura e detalhes técnicos

Documento para quem quer entender **como o pipeline está construído**. Para o
resumo de negócio, ver `resumo_executivo.md`; para a metodologia e as fontes,
ver `research_codebooks.md`, `research_brasil.md` e `schema_v3.md`.

---

## 1. O que faz

Recebe um **vídeo** de propaganda política (opcionalmente + o texto/copy do post)
e devolve um **JSON estruturado com 42 atributos** por peça — tom, negatividade,
tema de política pública, foco tema-vs-imagem, apelos emocionais, videostyle
(quem fala), estrutura partidária, endossos e mais. O objetivo é transformar
vídeo (dado não estruturado) em dados **consultáveis e agregáveis** em escala.

## 2. Fluxo de dados

```
videos/
  2429440537465806.mp4        (o vídeo; nome = ID da peça, para cruzar metadados)
  2429440537465806.txt        (copy do anúncio, opcional)
        │
        ▼
run.py ──► Gemini Files API (upload do vídeo) ──► aguarda processamento
        └► generate_content(  vídeo + prompt_v4.txt,
                              model = gemini-flash-latest,
                              temperature = 0,
                              response_mime_type = application/json,
                              response_schema = Extracao (schema.py) )
        │
        ▼
out_v4/
  2429440537465806.json       { _video, _prompt, _modelo, _fecha,
                                extraccion: { ...42 atributos... } }
        │
        ├──► resumen.py       (discriminação: quantos valores distintos por campo)
        ├──► consistencia.py  (reprodutibilidade: N execuções do mesmo vídeo)
        └──► dashboard.py     (painel Streamlit)
```

O nome do arquivo é o **ID da peça** (ex.: da Meta Ad Library), para poder cruzar
depois com metadados externos (gasto, impressões, quem pagou).

## 3. Componentes

| Arquivo | Função |
|---|---|
| `prompt_v4.txt` | Instruções + **significado** de cada um dos 42 campos e seus valores permitidos. É onde vive a semântica. |
| `schema.py` | Modelo Pydantic `Extracao` — o **contrato de forma** (nomes, tipos, enums). Passado como `response_schema`. |
| `run.py` | Orquestrador: upload → inferência → escrita do JSON. Pula os já processados (resumável); `--force` reprocessa. |
| `resumen.py` | Análise de **discriminação** por campo (offline, não usa API). |
| `consistencia.py` | Mede **reprodutibilidade**: roda cada vídeo N vezes e reporta estabilidade por campo. Faz throttling e retry (rate-limit/503). |
| `dashboard.py` | Painel **Streamlit** (visão geral, conteúdo×investimento simulado, tabela, detalhe com vídeo). |
| `docs/` | Metodologia, procedência campo-a-campo, decisões, sourcing. |

## 4. O modelo e a chamada

- **Modelo:** `gemini-flash-latest` (multimodal — processa o vídeo diretamente,
  não só transcrição). Configurável com `--modelo`. `gemini-2.5-pro` dá mais
  qualidade mas exige billing.
- **Files API:** o vídeo é enviado, o Gemini o processa de forma assíncrona
  (`run.py` espera o estado ficar ativo) e depois é deletado da conta ao terminar.
- **`temperature = 0`:** busca determinismo — duas execuções do mesmo vídeo
  deveriam dar o mesmo resultado (ver §7: na prática, só os campos fechados são
  estáveis).
- **`response_schema` (structured output):** o esquema Pydantic é passado à API,
  que **restringe a geração** ao formato — nomes de campo fixos, tipos corretos e
  valores dentro do enum. Converte o esquema de *promessa* (texto do prompt) em
  *contrato* (código). O prompt continua definindo o **significado**; o schema fixa
  a **forma**.

## 5. O esquema (42 atributos)

Quase tudo é **fechado** (enum) ou **booleano** — por design, porque só campos
fechados são reprodutíveis e agregáveis (§7). Ancorado em codebooks reconhecidos:

- **Internacional:** Wesleyan Media Project (tom, videostyle, apelos emocionais,
  música), Comparative Agendas Project (tema — com capítulo brasileiro), Geer
  (negatividade).
- **Brasil:** Cervi (estrutura partidária, número de urna), Figueiredo/Doxa e
  Benoit (função aclamação/ataque/defesa), delegação a *surrogates* no HGPE.

Cada campo é marcado como **canônico**, **adaptação** ou **hipótese a validar**.
Procedência campo-a-campo em `schema_v3.md`. `schema.py` e `prompt_v4.txt` devem
ser mantidos alinhados manualmente.

## 6. Garantias de qualidade de dados

- **`response_schema`** elimina na origem: nomes de chave divergentes
  (ex.: `orator_tipo` vs `orador_tipo`), envelope em lista (`[{...}]`) e valores
  fora do enum.
- **Normalização defensiva:** `run.py`, `resumen.py` e `dashboard.py` toleram JSON
  antigos com envelope em lista.
- **Resumável:** peças já processadas são puladas; dá para cortar e retomar.

## 7. Metodologia de validação

Três testes, de mais barato a mais valioso:

1. **Discriminação** (`resumen.py`): um campo que devolve sempre o mesmo valor não
   informa. Barato, sem API.
2. **Reprodutibilidade** (`consistencia.py`): roda o mesmo vídeo N vezes a
   `temperature=0`. **Achado central:** o Gemini NÃO é 100% determinístico —
   campos de **texto livre e listas variam** entre execuções; campos **fechados
   (enum/booleano) ficaram ~90%+ estáveis**. Conclusão: só o fechado é agregável.
3. **Concordância humana** (pendente): % de acordo com codificação humana — o
   número que mais vale, ainda não medido.

## 8. Limitações e escala

- **Amostra:** a prova de conceito foi feita com 10 peças e modelo de baixo custo.
- **Sourcing de vídeo** é o gargalo real (as plataformas de transparência não
  entregam o vídeo em escala) — ver `sourcing_video.md`.
- **Throughput:** ~30 s/vídeo sequencial → inviável em escala. O trabalho é
  *massivamente paralelo*; escala via **concorrência** (dezenas de execuções
  simultâneas), **Batch Mode do Gemini** (mais barato para backfill),
  **deduplicação** de creativos repetidos, **compressão** antes do upload, e
  **tier pago** (habilita os limites por minuto). Estimativa: de semanas para
  horas.

## 9. Como rodar

```bash
pip install google-genai
export GEMINI_API_KEY=...          # de aistudio.google.com/apikey

# extração dos vídeos em videos/ -> out_v4/
python run.py --prompt prompt_v4.txt --out out_v4
python run.py --prompt prompt_v4.txt --out out_v4 --force   # reprocessa tudo

# análise
python resumen.py out_v4                                    # discriminação
python consistencia.py --n 5 --videos <pasta>               # reprodutibilidade

# painel
pip install -r requirements-dashboard.txt
python -m streamlit run dashboard.py
```

## 10. Mapa de documentos

- `resumo_executivo.md` — pitch de negócio (1 página).
- `research_codebooks.md` — canon internacional (WMP, CAP, Videostyle, Geer, Ridout).
- `research_brasil.md` — canon brasileiro (Cervi, Figueiredo, Benoit, HGPE).
- `schema_v3.md` — procedência campo-a-campo (42 atributos, v3 + adições v4).
- `decisiones.md` — registro de decisões (o quê, o porquê, a evidência).
- `sourcing_video.md` — como (não) se obtém o vídeo; veredicto por via.
- `arquitetura.md` — este documento.
