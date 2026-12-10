#!/usr/bin/env python3
"""
Esquema formal de extraccion (schema v4) como modelo Pydantic.

Se pasa como response_schema a Gemini para FORZAR la estructura del
output: nombres de campo fijos, tipos correctos y valores cerrados
(enum). Elimina de raiz la deriva de nombres de clave (orator_tipo vs
orador_tipo), la envoltura en lista ([{...}]) y los valores inventados.

El SIGNIFICADO de cada campo sigue en prompt_v4.txt; este archivo fija
solo la FORMA. Ambos deben mantenerse alineados: si agregas/cambias un
campo en el prompt, cambialo tambien aca (y registralo en
docs/decisiones.md).
"""

from typing import Literal, Optional

from pydantic import BaseModel

# Taxonomia CAP (21 temas mayores + none). Definida una vez y reusada
# en tema principal y secundario.
CapTopic = Literal[
    "macroeconomics", "civil_rights", "health", "agriculture", "labor",
    "education", "environment", "energy", "immigration", "transportation",
    "law_crime_family", "social_welfare", "housing_community",
    "domestic_commerce", "defense", "technology_science", "foreign_trade",
    "international_affairs", "government_operations", "public_lands",
    "culture", "none",
]


class Extracao(BaseModel):
    # --- QA (no se agrega) ---
    ad_summary: str

    # --- Tono y negatividad (WMP / Benoit / Geer / Figueiredo) ---
    ad_tone: Literal["promote", "attack", "contrast", "unclear"]
    cnt_fin: Literal["finishes_promoting", "finishes_attacking", "na"]
    funcao_mensagem: Literal["aclamacao", "ataque", "defesa"]
    is_negative: bool
    tipo_ataque: Literal["none", "politico", "pessoal", "misto"]

    # --- Foco tema vs imagen (WMP) ---
    per_ply: Literal["personal_characteristics", "policy_matters",
                     "both", "none"]

    # --- Tema de politica publica (CAP) ---
    cap_major_topic: CapTopic
    cap_secondary_topic: CapTopic

    # --- Quien habla / videostyle (WMP / Cervi) ---
    f_mention: bool
    f_picture: bool
    f_narrate: bool
    f_camera: bool
    o_mention: bool
    o_picture: bool
    citizen_testimonial: bool
    voice: Literal["none", "female", "male", "both"]
    orador_tipo: Literal["candidato", "surrogate", "lideranca_partidaria",
                         "membro_coligacao", "cidadao", "jornalista",
                         "voz_off", "outro"]
    genero_orador: Literal["masculino", "feminino", "ambos", "na"]

    # --- Estructura partidaria brasilena (Cervi) ---
    coligacao_mencionada: bool
    sigla_partido_mencionada: bool
    numero_candidato_mostrado: bool

    # --- Apelaciones emocionales (WMP) ---
    appeal_fear: bool
    appeal_enthusiasm: bool
    appeal_anger: bool
    appeal_pride: bool
    appeal_humor: bool
    appeal_sadness: bool

    # --- Musica (WMP) ---
    music_ominous: bool
    music_uplifting: bool
    music_sad: bool

    # --- Material y formato ---
    material_origin: Literal["original", "appropriated", "mixed"]
    ad_format: Literal["monologue_to_camera", "interview", "news_report",
                       "produced_spot", "tv_clip", "third_party_testimonial",
                       "selfie", "other"]

    # --- Orientacion temporal y endoso (extensiones) ---
    contains_promise: bool
    contains_past_accomplishment: bool
    contains_endorsement: bool

    # --- Contexto brasileno (hipotesis, sin fuente verificada) ---
    apela_religiao: bool
    ancla_lider_nacional: bool
    apela_assistencialismo: bool
    referencia_regional: bool

    # --- Ambito geografico ---
    geo_scope: Literal["national", "state", "municipal", "unclear"]
    geo_unit: Optional[str] = None
