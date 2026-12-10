#!/usr/bin/env python3
"""
adretina - painel de demonstração.

Lê os JSON extraídos (out_v4/) e mostra os atributos de forma visual,
somando uma camada de DADOS SIMULADOS (investimento, impressões,
alcance, público) para ilustrar o produto final: conteúdo cruzado com
métricas de mídia que o mercado já possui ou pode obter.

Uso:
    pip install -r requirements-dashboard.txt
    python -m streamlit run dashboard.py
"""

import hashlib
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# ----------------------------------------------------------------------
# Rótulos em português (valores fechados do schema -> texto legível)
# ----------------------------------------------------------------------

AD_TONE = {"promote": "Promoção", "attack": "Ataque",
           "contrast": "Contraste", "unclear": "Indefinido"}

FUNCAO = {"aclamacao": "Aclamação", "ataque": "Ataque", "defesa": "Defesa"}

PER_PLY = {"personal_characteristics": "Imagem (características pessoais)",
           "policy_matters": "Tema (políticas públicas)",
           "both": "Tema e imagem", "none": "Nenhum"}

CAP = {
    "macroeconomics": "Macroeconomia", "civil_rights": "Direitos civis",
    "health": "Saúde", "agriculture": "Agricultura", "labor": "Trabalho",
    "education": "Educação", "environment": "Meio ambiente",
    "energy": "Energia", "immigration": "Imigração",
    "transportation": "Transporte", "law_crime_family": "Lei e crime",
    "social_welfare": "Bem-estar social", "housing_community": "Habitação",
    "domestic_commerce": "Comércio e economia", "defense": "Defesa",
    "technology_science": "Ciência e tecnologia",
    "foreign_trade": "Comércio exterior",
    "international_affairs": "Assuntos internacionais",
    "government_operations": "Operações de governo",
    "public_lands": "Terras públicas", "culture": "Cultura",
    "none": "Nenhum",
}

ORADOR = {"candidato": "Candidato", "surrogate": "Garoto-propaganda/ator",
          "lideranca_partidaria": "Liderança partidária",
          "membro_coligacao": "Membro da coligação", "cidadao": "Cidadão",
          "jornalista": "Jornalista", "voz_off": "Voz em off",
          "outro": "Outro"}

TIPO_ATAQUE = {"none": "Sem ataque", "politico": "Político",
               "pessoal": "Pessoal", "misto": "Misto"}

VOICE = {"none": "Sem locução", "female": "Feminina",
         "male": "Masculina", "both": "Ambas"}

GEO = {"national": "Nacional", "state": "Estadual",
       "municipal": "Municipal", "unclear": "Indefinido"}

FORMATO = {"monologue_to_camera": "Monólogo à câmera", "interview": "Entrevista",
           "news_report": "Reportagem", "produced_spot": "Spot produzido",
           "tv_clip": "Clipe de TV",
           "third_party_testimonial": "Depoimento de terceiros",
           "selfie": "Selfie", "other": "Outro"}

ORIGEM = {"original": "Original (do anunciante)",
          "appropriated": "Apropriado (de terceiros)",
          "mixed": "Misto (próprio + terceiros)"}

APPEALS = {
    "appeal_fear": "Medo", "appeal_enthusiasm": "Entusiasmo",
    "appeal_anger": "Indignação", "appeal_pride": "Orgulho",
    "appeal_humor": "Humor", "appeal_sadness": "Tristeza",
}

HIPOTESES = {
    "apela_religiao": "Apelo religioso",
    "ancla_lider_nacional": "Âncora em líder nacional",
    "apela_assistencialismo": "Assistencialismo",
    "referencia_regional": "Referência regional",
}

# Paleta e cores semânticas ---------------------------------------------
PALETTE = px.colors.qualitative.Bold
TONE_COLORS = {"Promoção": "#27AE60", "Ataque": "#E74C3C",
               "Contraste": "#F39C12", "Indefinido": "#95A5A6"}
FUNCAO_COLORS = {"Aclamação": "#27AE60", "Ataque": "#E74C3C",
                 "Defesa": "#2E86DE"}


def rotulo(mapa, valor):
    return mapa.get(valor, valor if valor not in (None, "") else "—")


def barh(series, title, cmap=None, xlab="Anúncios"):
    d = series.rename_axis("cat").reset_index(name="n")
    kw = {"color_discrete_map": cmap} if cmap else \
        {"color_discrete_sequence": PALETTE}
    fig = px.bar(d, x="n", y="cat", orientation="h", color="cat",
                 title=title, text="n", **kw)
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(showlegend=False, yaxis_title="", xaxis_title=xlab,
                      height=max(260, 42 * len(d) + 120),
                      margin=dict(l=10, r=30, t=50, b=10),
                      template="plotly_white")
    fig.update_yaxes(categoryorder="total ascending")
    return fig


def donut(series, title, cmap):
    fig = px.pie(values=series.values, names=series.index, hole=0.55,
                 title=title, color=series.index, color_discrete_map=cmap)
    fig.update_traces(textposition="inside", textinfo="percent+label",
                      sort=False)
    fig.update_layout(height=340, margin=dict(l=10, r=10, t=50, b=10),
                      template="plotly_white", showlegend=False)
    return fig


# ----------------------------------------------------------------------
# Carga de dados
# ----------------------------------------------------------------------

@st.cache_data
def carregar(pasta: str) -> pd.DataFrame:
    p = Path(pasta)
    linhas = []
    for arq in sorted(p.glob("*.json")):
        try:
            d = json.loads(arq.read_text(encoding="utf-8"))
        except Exception:
            continue
        ext = d.get("extraccion", d)
        if isinstance(ext, list):  # o modelo às vezes devolve [{...}]
            ext = ext[0] if ext and isinstance(ext[0], dict) else {}
        reg = {"_arquivo": arq.stem,
               "_video": d.get("_video", arq.stem)}
        reg.update(ext)
        reg.update(mock_metrica(arq.stem))
        linhas.append(reg)
    return pd.DataFrame(linhas)


def mock_metrica(chave: str) -> dict:
    """Métricas SIMULADAS, determinísticas por anúncio. NÃO são reais."""
    h = int(hashlib.md5(chave.encode()).hexdigest(), 16)
    rnd = (h % 1000) / 1000.0
    rnd2 = ((h // 1000) % 1000) / 1000.0
    rnd3 = ((h // 1_000_000) % 1000) / 1000.0

    invest = int(8_000 + rnd * 240_000)
    impress = int(invest * (25 + rnd2 * 60))
    alcance = int(impress * (0.55 + rnd3 * 0.25))

    faixas = [18 + rnd * 10, 30 + rnd2 * 10, 25, 20 + rnd3 * 10]
    tot = sum(faixas)
    faixas = [round(100 * f / tot) for f in faixas]
    fem = round(38 + rnd2 * 24)
    return {
        "invest_mock": invest, "impressoes_mock": impress,
        "alcance_mock": alcance,
        "pub_18_24": faixas[0], "pub_25_34": faixas[1],
        "pub_35_44": faixas[2], "pub_45_mais": faixas[3],
        "pub_fem": fem, "pub_masc": 100 - fem,
    }


def brl(v):
    return f"R$ {v:,.0f}".replace(",", ".")


def compacto(v):
    if v >= 1_000_000:
        return f"{v/1_000_000:.1f}M"
    if v >= 1_000:
        return f"{v/1_000:.0f}k"
    return str(v)


def sim(v):
    return "✅ Sim" if v else "❌ Não"


# ----------------------------------------------------------------------
# App
# ----------------------------------------------------------------------

st.set_page_config(page_title="adretina — painel", layout="wide",
                   page_icon="📊")

st.sidebar.title("adretina")
st.sidebar.caption("Extração estruturada de propaganda política em vídeo")
pasta = st.sidebar.text_input("Pasta de resultados", "out_v4")
st.sidebar.markdown("---")
st.sidebar.info(
    "As métricas de **investimento, impressões, alcance e público** são "
    "**SIMULADAS** para ilustrar o produto final (dados que o mercado já "
    "mede). Os atributos de **conteúdo** são reais, extraídos pelo modelo."
)

with st.sidebar.expander("ℹ️ Glossário dos campos"):
    st.markdown(
        "**Tom (WMP)** — propósito do anúncio: promove, ataca ou contrasta.\n\n"
        "**Função (Benoit)** — aclamação (elogia-se), ataque ou defesa "
        "(responde a um ataque). Padrão brasileiro.\n\n"
        "**Foco (tema × imagem)** — o anúncio fala de *políticas públicas*, "
        "da *imagem pessoal* do candidato, ou de *ambos*.\n\n"
        "**Tema (CAP)** — área de política pública predominante (taxonomia "
        "Comparative Agendas Project).\n\n"
        "**Origem do material** — produzido pelo próprio anunciante "
        "(original), clipe de terceiros (apropriado) ou misto.\n\n"
        "**Campos com Sim/Não** — indicam *presença* de algo no anúncio "
        "(ex.: *Menciona sigla do partido?* = se a sigla aparece, não qual "
        "é). A sigla/partido em si viria dos metadados da fonte, não do vídeo.\n\n"
        "**Apelos de contexto BR** — hipóteses a validar, sem fonte "
        "acadêmica verificada ainda."
    )

df = carregar(pasta)

if df.empty:
    st.warning(
        f"Não há JSON em `{pasta}/`. Rode primeiro:\n\n"
        f"`python run.py --prompt prompt_v4.txt --out {pasta}`"
    )
    st.stop()

n = len(df)

st.title("📊 Propaganda política em vídeo — painel de conteúdo")
st.caption(f"{n} anúncios analisados · atributos ancorados em WMP, "
           "Comparative Agendas Project, Videostyle, Geer, Cervi e "
           "Figueiredo · **demonstração de capacidade**")

tab1, tab2, tab3, tab4 = st.tabs(
    ["Visão geral", "Conteúdo × Investimento (simulado)",
     "Anúncios", "Detalhe do anúncio"])

# ---------------------------------------------------------------- Visão geral
with tab1:
    pct_ataque = round(100 * (df["ad_tone"] == "attack").mean()) \
        if "ad_tone" in df else 0
    pct_neg = round(100 * df["is_negative"].fillna(False).mean()) \
        if "is_negative" in df else 0
    tema_top = df["cap_major_topic"].map(lambda v: rotulo(CAP, v)).mode()[0] \
        if "cap_major_topic" in df else "—"

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Anúncios", n)
    c2.metric("% de ataque", f"{pct_ataque}%")
    c3.metric("% negativos (Geer)", f"{pct_neg}%")
    c4.metric("Tema dominante", tema_top)
    c5.metric("Investimento total*", brl(df["invest_mock"].sum()))

    st.markdown("---")
    col_a, col_b = st.columns(2)

    with col_a:
        if "cap_major_topic" in df:
            s = df["cap_major_topic"].map(lambda v: rotulo(CAP, v)) \
                .value_counts()
            st.plotly_chart(barh(s, "Temas de política pública (CAP)"),
                            use_container_width=True)
        pres = {lab: int(df[c].fillna(False).sum())
                for c, lab in APPEALS.items() if c in df}
        if pres:
            st.plotly_chart(
                barh(pd.Series(pres).sort_values(), "Apelos emocionais (WMP)"),
                use_container_width=True)

    with col_b:
        if "ad_tone" in df:
            s = df["ad_tone"].map(lambda v: rotulo(AD_TONE, v)).value_counts()
            st.plotly_chart(donut(s, "Tom — WMP (ad_tone)", TONE_COLORS),
                            use_container_width=True)
        if "funcao_mensagem" in df:
            s = df["funcao_mensagem"].map(lambda v: rotulo(FUNCAO, v)) \
                .value_counts()
            st.plotly_chart(
                donut(s, "Função — Benoit (funcao_mensagem)", FUNCAO_COLORS),
                use_container_width=True)

    st.markdown("---")
    col_c, col_d = st.columns(2)
    with col_c:
        if "orador_tipo" in df:
            s = df["orador_tipo"].map(lambda v: rotulo(ORADOR, v)) \
                .value_counts()
            st.plotly_chart(barh(s, "Quem fala (videostyle / Cervi)"),
                            use_container_width=True)
    with col_d:
        pres = {lab: int(df[c].fillna(False).sum())
                for c, lab in HIPOTESES.items() if c in df}
        if pres:
            st.plotly_chart(
                barh(pd.Series(pres).sort_values(),
                     "Contexto brasileiro (hipóteses a validar)"),
                use_container_width=True)
        st.caption("⚠️ Campos-hipótese: sem fonte acadêmica verificada.")

# --------------------------------------------- Conteúdo × Investimento (mock)
with tab2:
    st.subheader("Conteúdo cruzado com métricas de mídia")
    st.warning("🔶 Investimento, impressões e alcance são **DADOS "
               "SIMULADOS**. Ilustram o produto final: os atributos de "
               "conteúdo (reais) cruzados com o que o mercado já mede.")

    c1, c2, c3 = st.columns(3)
    c1.metric("Investimento total", brl(df["invest_mock"].sum()))
    c2.metric("Impressões totais", compacto(df["impressoes_mock"].sum()))
    c3.metric("Alcance total", compacto(df["alcance_mock"].sum()))

    col_a, col_b = st.columns(2)
    with col_a:
        if "cap_major_topic" in df:
            g = df.assign(Tema=df["cap_major_topic"].map(
                lambda v: rotulo(CAP, v))).groupby("Tema")["invest_mock"] \
                .sum().sort_values()
            st.plotly_chart(barh(g, "Investimento por tema (simulado)",
                                 xlab="Investimento (R$)"),
                            use_container_width=True)
    with col_b:
        if "ad_tone" in df:
            g = df.assign(Tom=df["ad_tone"].map(
                lambda v: rotulo(AD_TONE, v))).groupby("Tom")["invest_mock"] \
                .sum().sort_values()
            st.plotly_chart(barh(g, "Investimento por tom (simulado)",
                                 cmap=TONE_COLORS, xlab="Investimento (R$)"),
                            use_container_width=True)

    st.info("**Exemplo de leitura para o cliente:** \"O tema *Saúde* "
            "concentrou o maior investimento e as peças de *ataque* tiveram "
            "o maior alcance por real investido\" — o tipo de cruzamento que "
            "só é possível com o conteúdo estruturado.")

# ---------------------------------------------------------------- Anúncios
with tab3:
    st.subheader("Todos os anúncios")
    view = pd.DataFrame()
    if "ad_summary" in df:
        view["Resumo"] = df["ad_summary"]
    if "ad_tone" in df:
        view["Tom"] = df["ad_tone"].map(lambda v: rotulo(AD_TONE, v))
    if "cap_major_topic" in df:
        view["Tema"] = df["cap_major_topic"].map(lambda v: rotulo(CAP, v))
    if "is_negative" in df:
        view["Negativo"] = df["is_negative"].map(lambda v: "🔴" if v else "🟢")
    view["Investimento*"] = df["invest_mock"].map(brl)
    view["Impressões*"] = df["impressoes_mock"].map(compacto)
    st.dataframe(view, use_container_width=True, height=430,
                 column_config={"Resumo": st.column_config.TextColumn(
                     width="large")})
    st.caption("* simulado · Selecione um anúncio na aba **Detalhe do "
               "anúncio** para ver o vídeo e todos os atributos.")

# ---------------------------------------------------------- Detalhe do anúncio
with tab4:
    idx = st.selectbox(
        "Escolha um anúncio", range(n),
        format_func=lambda i: (df.iloc[i].get("ad_summary")
                               or df.iloc[i]["_arquivo"])[:90])
    row = df.iloc[idx]

    col_vid, col_meta = st.columns([1, 1])

    with col_vid:
        vid = Path("videos") / str(row["_video"])
        if vid.exists():
            st.video(str(vid))
        else:
            st.info(f"🎬 Vídeo não encontrado em `videos/{row['_video']}`.\n\n"
                    "No produto final, aqui vai o player ou o link para a peça.")

    with col_meta:
        st.markdown(f"#### {row.get('ad_summary', row['_arquivo'])}")
        m1, m2 = st.columns(2)
        m1.metric("Tom (WMP)", rotulo(AD_TONE, row.get("ad_tone")))
        m2.metric("Função (Benoit)", rotulo(FUNCAO, row.get("funcao_mensagem")))
        m3, m4 = st.columns(2)
        m3.metric("Tema (CAP)", rotulo(CAP, row.get("cap_major_topic")))
        m4.metric("Âmbito", rotulo(GEO, row.get("geo_scope"))
                  + (f" · {row.get('geo_unit')}" if row.get("geo_unit") else ""))
        st.markdown("**Métricas de mídia (simuladas)** 🔶")
        s1, s2, s3 = st.columns(3)
        s1.metric("Investimento", brl(row["invest_mock"]))
        s2.metric("Impressões", compacto(row["impressoes_mock"]))
        s3.metric("Alcance", compacto(row["alcance_mock"]))

    st.markdown("---")
    emo = [lab for c, lab in APPEALS.items() if row.get(c)]
    hip = [lab for c, lab in HIPOTESES.items() if row.get(c)]

    g1, g2, g3 = st.columns(3)
    with g1:
        st.markdown("**Conteúdo / mensagem**")
        kv1 = pd.DataFrame([
            ("É negativo? (critica outro ator)", sim(row.get("is_negative"))),
            ("Tipo de ataque", rotulo(TIPO_ATAQUE, row.get("tipo_ataque"))),
            ("Foco (tema × imagem)", rotulo(PER_PLY, row.get("per_ply"))),
            ("Faz promessa futura?", sim(row.get("contains_promise"))),
            ("Reivindica conquista passada?",
             sim(row.get("contains_past_accomplishment"))),
            ("Tem endosso de terceiro?",
             sim(row.get("contains_endorsement"))),
        ], columns=["Atributo", "Valor"])
        st.dataframe(kv1, hide_index=True, use_container_width=True)
    with g2:
        st.markdown("**Quem fala / produção**")
        kv2 = pd.DataFrame([
            ("Orador principal", rotulo(ORADOR, row.get("orador_tipo"))),
            ("Gênero do orador", row.get("genero_orador", "—")),
            ("Candidato fala à câmera?", sim(row.get("f_camera"))),
            ("Locução em off", rotulo(VOICE, row.get("voice"))),
            ("Formato", rotulo(FORMATO, row.get("ad_format"))),
            ("Origem do material", rotulo(ORIGEM, row.get("material_origin"))),
            ("Apelos emocionais", ", ".join(emo) if emo else "—"),
        ], columns=["Atributo", "Valor"])
        st.dataframe(kv2, hide_index=True, use_container_width=True)
    with g3:
        st.markdown("**Estrutura BR / contexto**")
        kv3 = pd.DataFrame([
            ("Menciona coligação?", sim(row.get("coligacao_mencionada"))),
            ("Menciona sigla do partido?",
             sim(row.get("sigla_partido_mencionada"))),
            ("Mostra número de urna?",
             sim(row.get("numero_candidato_mostrado"))),
            ("Apelos de contexto BR", ", ".join(hip) if hip else "—"),
        ], columns=["Atributo", "Valor"])
        st.dataframe(kv3, hide_index=True, use_container_width=True)
