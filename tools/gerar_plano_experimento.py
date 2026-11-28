# -*- coding: utf-8 -*-
"""Build a standalone Excel artifact for the scientific experiment plan.

The script only reads existing artifacts. It does not run experiments and does
not modify the MLflow database. Output:
    reports/tables/plano_experimento.xlsx

Sheets
------
Plan_Summary      : objective, factors, design, metrics, selection rule
Factors_Levels    : factors, their levels and justification
Pipelines         : the 18 valid representation/scaling pipelines
Scenarios         : the 504 executed scenarios with all evaluation metrics
Ranking           : the multicriteria ranking of the 68 shortlisted candidates
MLflow_Log        : official run_id, start time and status for each scenario
"""
from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")

import mlflow
import pandas as pd
from mlflow.tracking import MlflowClient
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "reports" / "tables"
OUT = TABLES / "plano_experimento.xlsx"

# ---------------------------------------------------------------------------
# Read existing artifacts
# ---------------------------------------------------------------------------
doe = pd.read_csv(TABLES / "doe_resultados.csv").sort_values("run_key").reset_index(drop=True)
ranking = pd.read_csv(TABLES / "doe_ranking.csv").sort_values("score", ascending=False).reset_index(drop=True)
doe.insert(0, "scenario_id", range(1, len(doe) + 1))
scenario_by_key = dict(zip(doe["run_key"], doe["scenario_id"]))

mlflow.set_tracking_uri(f"sqlite:///{(ROOT / 'mlflow.db').as_posix()}")
client = MlflowClient()
experiment = client.get_experiment_by_name("ANEEL_Clustering_DoE")
runs = client.search_runs([experiment.experiment_id], max_results=5000) if experiment else []

# Keep the most recent execution for each run_key (8 run_keys were re-executed).
official: dict[str, object] = {}
known_keys = set(doe["run_key"])
for run in runs:
    key = run.data.tags.get("run_key")
    if key not in known_keys:
        continue
    previous = official.get(key)
    if previous is None or (run.info.start_time or 0) > (previous.info.start_time or 0):
        official[key] = run

# ---------------------------------------------------------------------------
# Sheet contents
# ---------------------------------------------------------------------------
summary_rows = [
    ("Experiment", "ANEEL_Clustering_DoE"),
    ("Objective", "Compare time-series clustering configurations and select a stable, interpretable model of electricity-consumption segments"),
    ("Unit of analysis", "Distribution utility x tariff/consumption class, represented by a 68-month series (2021-01 to 2026-08)"),
    ("Design", "Full factorial over valid pipelines, algorithms and k"),
    ("Factors", "Representation x scaling (18 pipelines), algorithm (4), number of clusters k (7 levels)"),
    ("Total scenarios", len(doe)),
    ("Candidates after interpretability filters", len(ranking)),
    ("Algorithms", "kmeans, ward, average, complete"),
    ("k values", "2, 3, 4, 5, 6, 7, 8"),
    ("Random seed", 42),
    ("Stability protocol", "80/20 resampling, 10 repetitions in the grid; seed stability for kmeans"),
    ("Common reference space", "68 months, winsorized at 1% and z-scored by row"),
    ("Evaluation metrics - own space", "silhouette, Davies-Bouldin, Calinski-Harabasz, inertia"),
    ("Evaluation metrics - common space", "silhouette, Davies-Bouldin, Calinski-Harabasz"),
    ("Additional metrics", "silhouette on PCA-10, min/max cluster share, balance, singleton count, stability mean/std/seed"),
    ("Interpretability filters", "3 <= k <= 6, min cluster share >= 3%, no singletons, common silhouette >= 0.10"),
    ("Selection score", "0.35 silhouette + 0.25 stability + 0.15 Davies-Bouldin + 0.10 Calinski-Harabasz + 0.10 balance + 0.05 parsimony"),
    ("Score construction", "Each term converted to a percentile; parsimony = 1 - (k - 3) / 3"),
    ("Selected configuration", "serie68|winsor_z_fila|kmeans|k3"),
    ("MLflow runs in database", len(runs)),
    ("Official unique scenarios", len(official)),
    ("Re-executed run_keys", len(runs) - len(official)),
    ("Source results", "reports/tables/doe_resultados.csv"),
    ("Source ranking", "reports/tables/doe_ranking.csv"),
    ("Execution log", "mlflow.db (experiment ANEEL_Clustering_DoE)"),
    ("Regenerate experiment", "python -m src.doe --full --force"),
    ("Regenerate ranking", "python -m src.select_final --auto"),
    ("Regenerate this workbook", "python tools/gerar_plano_experimento.py"),
    ("Note", "This workbook was assembled from existing artifacts; no experiment was executed to build it."),
]
summary = pd.DataFrame(summary_rows, columns=["Item", "Description"])

factors = pd.DataFrame(
    [
        ("Representation x scaling", "18 valid pipelines", 18,
         "Compare full series, seasonal profile, descriptors and PCA compression"),
        ("Algorithm", "kmeans, ward, average, complete", 4,
         "Compare centroid partitioning with three hierarchical linkage criteria"),
        ("Number of clusters", "k = 2, 3, 4, 5, 6, 7, 8", 7,
         "Range with interpretable archetypes for consumption behaviour"),
    ],
    columns=["Factor", "Levels", "Count", "Justification"],
)

pipelines = (
    doe[["representacion", "escalado"]]
    .drop_duplicates()
    .sort_values(["representacion", "escalado"])
    .reset_index(drop=True)
)
pipelines.insert(0, "pipeline_id", range(1, len(pipelines) + 1))
pipelines.columns = ["Pipeline_ID", "Representation", "Scaling"]

scenario_columns = {
    "scenario_id": "Scenario_ID",
    "run_key": "Run_Key",
    "representacion": "Representation",
    "escalado": "Scaling",
    "algoritmo": "Algorithm",
    "k": "k",
    "n_features": "N_Features",
    "n_samples": "N_Samples",
    "silhouette_espacio": "Silhouette_Own",
    "davies_bouldin_espacio": "Davies_Bouldin_Own",
    "calinski_espacio": "Calinski_Harabasz_Own",
    "inercia": "Inertia",
    "silhouette_ref": "Silhouette_Common",
    "davies_bouldin_ref": "Davies_Bouldin_Common",
    "calinski_ref": "Calinski_Harabasz_Common",
    "silhouette_ref_pca10": "Silhouette_PCA10",
    "min_cluster_share": "Min_Cluster_Share",
    "max_cluster_share": "Max_Cluster_Share",
    "balance": "Balance",
    "n_singletons": "N_Singletons",
    "estabilidad_media": "Stability_Mean",
    "estabilidad_std": "Stability_Std",
    "estabilidad_semilla": "Stability_Seed",
}
scenarios = doe[list(scenario_columns)].rename(columns=scenario_columns)

ranking_columns = {k: v for k, v in scenario_columns.items() if k != "scenario_id"}
ranking_columns.update(
    {
        "s_sil": "Score_Silhouette",
        "s_db": "Score_Davies_Bouldin",
        "s_ch": "Score_Calinski_Harabasz",
        "s_est": "Score_Stability",
        "s_bal": "Score_Balance",
        "s_pars": "Score_Parsimony",
        "score": "Final_Score",
    }
)
ranking = ranking[[c for c in ranking_columns if c in ranking.columns]].rename(columns=ranking_columns)
ranking.insert(0, "Scenario_ID", ranking["Run_Key"].map(scenario_by_key))
ranking.insert(1, "Rank", range(1, len(ranking) + 1))

log_rows = []
for row in doe.itertuples():
    run = official.get(row.run_key)
    rep, esc, alg, k_value = row.run_key.split("|")
    started = (
        pd.to_datetime(run.info.start_time, unit="ms").strftime("%Y-%m-%d %H:%M:%S")
        if run and run.info.start_time
        else ""
    )
    log_rows.append(
        {
            "Scenario_ID": row.scenario_id,
            "Run_Key": row.run_key,
            "Representation": rep,
            "Scaling": esc,
            "Algorithm": alg,
            "k": k_value,
            "Run_ID": run.info.run_id if run else "",
            "Start_Time": started,
            "Status": run.info.status if run else "",
            "Experiment_ID": run.info.experiment_id if run else "",
        }
    )
log = pd.DataFrame(log_rows)

# ---------------------------------------------------------------------------
# Write workbook
# ---------------------------------------------------------------------------
with pd.ExcelWriter(OUT, engine="openpyxl") as writer:
    summary.to_excel(writer, sheet_name="Plan_Summary", index=False)
    factors.to_excel(writer, sheet_name="Factors_Levels", index=False)
    pipelines.to_excel(writer, sheet_name="Pipelines", index=False)
    scenarios.to_excel(writer, sheet_name="Scenarios", index=False)
    ranking.to_excel(writer, sheet_name="Ranking_68_Candidates", index=False)
    log.to_excel(writer, sheet_name="MLflow_Log", index=False)

    book = writer.book
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(color="FFFFFF", bold=True)
    for name in book.sheetnames:
        sheet = book[name]
        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions
        for cell in sheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
        for column_cells in sheet.columns:
            letter = get_column_letter(column_cells[0].column)
            longest = max(
                (len(str(cell.value)) for cell in column_cells if cell.value is not None),
                default=10,
            )
            sheet.column_dimensions[letter].width = min(max(longest + 2, 12), 48)

print("Experiment plan written:", OUT)
print("Scenarios:", len(scenarios), "| ranking rows:", len(ranking), "| MLflow log rows:", len(log))
