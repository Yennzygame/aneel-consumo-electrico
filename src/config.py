"""Central configuration for the ANEEL / IND2622 project.

All paths are relative to the project root so that the pipeline is
reproducible on another machine.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
REPORTS_DIR = ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
TABLES_DIR = REPORTS_DIR / "tables"
ORANGE_DIR = REPORTS_DIR / "orange"
MODELS_DIR = ROOT / "models"
DOCS_DIR = ROOT / "docs"

for _d in (PROCESSED_DIR, FIGURES_DIR, TABLES_DIR, ORANGE_DIR, MODELS_DIR, DOCS_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Time window
# ---------------------------------------------------------------------------
# 2026-09 is excluded: the data cut (2026-10-15) leaves that month partial
# (2,4 TWh vs ~20 TWh for a full month).
MES_INICIO = "2021-01"
MES_FIN = "2026-08"
MESES = pd.period_range(MES_INICIO, MES_FIN, freq="M")
MESES_STR = [str(m) for m in MESES]
N_MESES = len(MESES_STR)

# ---------------------------------------------------------------------------
# Business filters
# ---------------------------------------------------------------------------
TIPO_MERCADO = "Regular"          # excludes rebilling, GD, isolated, RTE
OPCION_ENERGIA = "CATIVO"         # regulated captive market
DETALLE_ENERGIA = "Energia TUSD (kWh)"   # TE is identical; never add both
DETALLE_CONSUMIDORES = "Número de consumidores"

# Classes representing market segments. "No se aplica" is excluded
# (administrative aggregates), as is "Consumo propio" (not a served market).
CLASES = [
    "Residencial",
    "Comercial",
    "Industrial",
    "Rural",
    "Poder público",
    "Iluminação pública",
    "Serviço público",
]
MAPA_CLASES = {"Serviço Público": "Serviço público"}

# ---------------------------------------------------------------------------
# Reproducibility
# ---------------------------------------------------------------------------
RANDOM_STATE = 42
K_RANGE = list(range(2, 9))

# ---------------------------------------------------------------------------
# MLflow
# ---------------------------------------------------------------------------
MLFLOW_DB = ROOT / "mlflow.db"
MLARTIFACTS_DIR = ROOT / "mlartifacts"
EXPERIMENTO_DOE = "ANEEL_Clustering_DoE"
EXPERIMENTO_FINAL = "ANEEL_Clustering_Final"
