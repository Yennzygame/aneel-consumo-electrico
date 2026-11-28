# Electricity consumption archetypes in the Brazilian mercado cativo

**ANEEL / SAMP · IND2622 — Ciência de Dados para Processos de Negócio · PUC-Rio**

Ronald Alvarez · Yennzy Barrera

**Repository:** https://github.com/Yennzygame/aneel-consumo-electrico

![Repository QR code](docs/qr_repositorio.png)

---

## 1. What this project does

It groups the monthly electricity consumption of the Brazilian **regulated mercado cativo** into
temporal behavior archetypes that are independent of segment size, and
translates those archetypes into inputs for retention, planning, and
regulatory monitoring decisions.

**Research question.** What temporal behavior archetypes can be identified
empirically in the Brazilian mercado cativo, independently of consumption
scale, and what do they imply for the management of distribution utilities?

**Unit of analysis.** Market segment:

```
unidad = SigAgenteDistribuidora | DscClasseConsumoMercado
```

This is not an individual consumer: it is the monthly aggregate that ANEEL publishes by
class within each distribution utility. Its mathematical representation is a time
series of 68 months per unit.

**Short answer.** Three stable archetypes:

| Archetype | Units | % consumption | Trend | 12-month growth | Reading |
|---|---:|---:|---:|---:|---|
| Contracción sostenida | 366 | 39,7 % | −1,12 %/month | −43,0 % | Most segments lose consumption |
| Base estable | 187 | 44,7 % | +0,38 %/month | +27,7 % | Few large, persistent segments |
| Crecimiento acelerado | 147 | 15,6 % | +0,42 %/month | +38,4 % | Iluminación pública y poder público |

The contraction of the cativo (−12,8 % between 2021 and the last 12 months) coincides with
a mercado libre growing +33,3 % and distributed generation multiplying
by 8,7. This is a structural shift, not a data error.

### 1.1. Dataset and where to obtain it

The raw dataset consists of the six annual files of the **SAMP — Sistema de
Acompanhamento de Informações de Mercado para Regulação Econômica**, published
by ANEEL on the Open Data Portal.

**Official dataset page:**
<https://dadosabertos.aneel.gov.br/dataset/samp>

| Year | Expected file in `data/raw/` | Direct download |
|---:|---|---|
| 2021 | `samp-2021.csv` | [samp-2021.csv][samp2021] |
| 2022 | `samp-2022.csv` | [samp-2022.csv][samp2022] |
| 2023 | `samp-2023.csv` | [samp-2023.csv][samp2023] |
| 2024 | `samp-2024.csv` | [samp-2024.csv][samp2024] |
| 2025 | `samp-2025.csv` | [samp-2025.csv][samp2025] |
| 2026 | `samp-2026.csv` | [samp-2026.csv][samp2026] |

[samp2021]: https://dadosabertos.aneel.gov.br/dataset/3e153db4-a503-4093-88be-75d31b002dcf/resource/84906f77-0bb4-4527-b9a0-cb6c2b525661/download/samp-2021.csv
[samp2022]: https://dadosabertos.aneel.gov.br/dataset/3e153db4-a503-4093-88be-75d31b002dcf/resource/7e097631-46ad-4051-8954-9ef8fb594fdc/download/samp-2022.csv
[samp2023]: https://dadosabertos.aneel.gov.br/dataset/3e153db4-a503-4093-88be-75d31b002dcf/resource/b9ad890b-d500-4294-bd36-1108acc54832/download/samp-2023.csv
[samp2024]: https://dadosabertos.aneel.gov.br/dataset/3e153db4-a503-4093-88be-75d31b002dcf/resource/ff80dd21-eade-4eb5-9ca8-d802c883940e/download/samp-2024.csv
[samp2025]: https://dadosabertos.aneel.gov.br/dataset/3e153db4-a503-4093-88be-75d31b002dcf/resource/6fac5605-5df0-469d-be08-04ee22934f60/download/samp-2025.csv
[samp2026]: https://dadosabertos.aneel.gov.br/dataset/3e153db4-a503-4093-88be-75d31b002dcf/resource/56f1c242-5017-4cef-a365-0a96fffb0f2b/download/samp-2026.csv

The six CSV files total ~1,8 GB and each one exceeds GitHub's 100 MB limit;
therefore they are **not versioned** in `data/raw/`. What is versioned is the
processed dataset in `data/processed/` (monthly panel, matrices, descriptors, and
PCA), which makes it possible to reproduce the analysis without downloading the
raw files again. The extraction used data available up to 2026-10-15; 2026-09 was
partial and was excluded, so the final window is
2021-01 to 2026-08. Dataset license: ODbL (*Open Data Commons Open Database
License*).

After copying the six files into `data/raw/` with those names, the panel is rebuilt
with `python -m src.aneel_pipeline --step all` (see §4.2). Format and verification
details are in `data/raw/README.md`.

---

## 2. Methodological results that must be defensible

| Element | Result |
|---|---|
| Raw data | 6.671.150 rows, 18 columns, 6 CSV files (2021-01 to 2026-09) |
| Analyzed window | 2021-01 to 2026-08 (68 months; 2026-09 is partial) |
| Coverage | 833 units → 734 with analyzable classes → **700 included** (99,4 % of consumption) |
| Experimental design | **504 runs** = 18 pipelines × 4 algorithms × k = 2…8 |
| Comparison | metrics in each pipeline's space **and** in a common reference space of 68 months |
| Stability | 80/20 subsampling, **ARI = 0,883** with 100 repetitions |
| Orange verification | exact replica of the final model: **ARI = 1,0**, sizes 366/187/147 |
| Final model | `serie68 \| winsor_z_fila \| kmeans \| k=3` |
| Silhouette | 0,2635 in its space · 0,2553 in the common space |
| Association with class | Cramér's V = 0,568 · after removing the class effect = 0,195 · ARI = 0,333 |
| Descriptor separation | all significant after FDR; ε² up to 0,72 |

**Key correction relative to the previous work.** `VlrMercado` is not a single
variable: its unit depends on `DscDetalheMercado` (R$, kWh, kW, %, counts).
The previous project summed all units; the silhouette = 0,8899 was an
artifact. Here only `Energia TUSD (kWh)` is used; `Energia TE (kWh)`
contains the same kWh and summing it would double-count it.

### 2.1. Scientific experiment plan: where it is and how to use it

The scientific experiment plan is available in the repository in three
complementary forms:

1. **Executable definition.** `src/doe.py` declares the factors and levels
   (18 valid representation/scaling pipelines, 4 algorithms and k = 2…8) and
   builds the full grid of 504 scenarios. It also computes the evaluation
   metrics and writes them to `reports/tables/doe_resultados.csv`.
2. **Standalone Excel artifact.** `reports/tables/plano_experimento.xlsx`
   consolidates the plan and the executed log. Its sheets are:
   - `Plan_Summary`: objective, design, metrics, filters and selection score;
   - `Factors_Levels`: factors, levels and justification;
   - `Pipelines`: the 18 valid representation/scaling pipelines;
   - `Scenarios`: the 504 executed scenarios with all evaluation metrics;
   - `Ranking_68_Candidates`: the multicriteria ranking after interpretability
     filters;
   - `MLflow_Log`: run_id, start time and status for each official scenario.
3. **Narrative description.** `docs/02_metodologia.md` explains why each
   experimental decision was made and how the selection criterion works.

To regenerate the Excel plan without rerunning any experiment:

```powershell
python tools/gerar_plano_experimento.py
```

To rerun the full experiment from scratch (only if needed):

```powershell
python -m src.doe --full --force
python -m src.select_final --auto
```

The raw execution log is in `mlflow.db` under the experiment
`ANEEL_Clustering_DoE`. It contains 512 records; the 8 re-executed `run_key`
values are resolved by keeping the most recent run, so the Excel log has 504
official rows.

---

## 3. Repository map

```
.
├── data/
│   ├── raw/                     # 6 original ANEEL/SAMP CSV files (not versioned)
│   └── processed/               # panel, matrices, descriptors, PCA, metadata
├── src/
│   ├── config.py                # paths, filters, window, seeds
│   ├── aneel_pipeline.py        # ingestion → panel → matrices → features
│   ├── doe.py                   # 504 runs + MLflow + stability
│   ├── select_final.py          # selection, archetypes, tests, 13 figures
│   └── analisis_mercado.py      # cativo vs libre vs GD
├── tools/
│   ├── orange_check.py          # model verification in Orange 3
│   ├── verificar_entregables.py # audit of figures and artifacts
│   └── gerar_plano_experimento.py # regenerates the Excel experiment plan
├── notebooks/                   # 5 executed notebooks, English markdown
│   ├── 01_calidad_y_unidad_analisis.ipynb
│   ├── 02_representaciones_y_normalizacion.ipynb
│   ├── 03_doe_y_mlflow.ipynb
│   ├── 04_resultados_y_decision.ipynb
│   └── 05_orange_verificacion.ipynb
├── docs/                        # English guides: dictionary, methodology, results, defense, draft, Orange
├── reports/
│   ├── figures/                 # 13 PNG figures
│   ├── tables/                  # metrics, rankings, labels, profiles, experiment plan workbook
│   ├── orange/                  # CSV files ready for Orange
│   ├── html/                    # notebooks exported to HTML
│   └── diagnostico/             # raw data profiling
├── models/modelo_final.joblib   # serialized pipeline + labels
├── mlflow.db                    # SQLite tracking (DoE and final experiments)
├── requirements.txt
└── run_all.ps1                  # full reproduction in PowerShell
```

---

## 4. How to reproduce it

### 4.1 Requirements

```powershell
python -m pip install -r requirements.txt
```

Tested with Python 3.15.0, pandas 3.0.6, scikit-learn 1.9.1, MLflow 3.18.0,
matplotlib 3.11.2 (Windows 11).

### 4.2 Full pipeline

```powershell
# 1. Unit × month panel, matrices, and features (~1 min)
python -m src.aneel_pipeline --step all

# 2. DoE of 504 runs with MLflow (~3-4 min)
python -m src.doe --full

# 3. Final model, archetypes, tests, and figures (~1 min)
python -m src.select_final --auto

# 4. Context: mercado cativo/libre/GD (~1,5 min)
python -m src.analisis_mercado
```

Or all at once:

```powershell
.\run_all.ps1
```

Steps 1–4 are idempotent: if an artifact exists, it is reused. Use
`--force` to force recalculation.

### 4.3 Notebooks

```powershell
python -m nbconvert --to notebook --execute --inplace notebooks\01_calidad_y_unidad_analisis.ipynb
# ... repeat for 02–05
```

The notebooks are already executed with their outputs. They can be opened with Jupyter,
VS Code, or `jupyter lab`.

### 4.4 MLflow

```powershell
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Open `http://127.0.0.1:5000`.

- Experiment `ANEEL_Clustering_DoE`: 504 runs of the grid.
- Experiment `ANEEL_Clustering_Final`: run of the selected model.

### 4.5 Verification in Orange

Orange runs in a separate environment (Python 3.14 + Orange 3.41) so that Qt
dependencies are not mixed with the main environment. The replica of the final model
reproduces the exact partition (ARI = 1,0; sizes 366/187/147; silhouette
0,2635) using the CSV `aneel_orange_serie68_z.csv`. An alternative based on the 19
descriptors yields ARI = 0,036 and a cluster of 6 units, which confirms that
that representation was not suitable for the problem.

```powershell
& "C:\Users\yennz\AppData\Local\Temp\opencode\venv-orange\Scripts\python" tools\orange_check.py
```

The result is saved in `reports/tables/orange_verificacion.json`. The step-by-step
workflow is in `docs/08_guia_orange.md`.

### 4.6 Seeds and determinism

`RANDOM_STATE = 42` in `src/config.py`. KMeans uses `n_init=10`; stability uses
subsamples generated with `numpy.random.default_rng(42)`. Ward/Average/Complete
are deterministic. The figures use the `Agg` backend.

### 4.7 Deliverable verification

```powershell
python -m tools.verificar_entregables
```

It audits that the artifacts exist, that the DoE has 504 unique runs, that the
final model tops the ranking, that the sizes 366/187/147 match across
`final_resumen.json`, `final_labels.csv`, and the Orange replica, and that the notebooks
have outputs. It exits with code ≠ 0 if anything is out of sync.

To export the notebooks to HTML:

```powershell
python -m nbconvert --to html --output-dir reports\html notebooks\*.ipynb
```

---

## 5. Documentation

| Document | Contents |
|---|---|
| [`docs/01_diccionario_datos.md`](docs/01_diccionario_datos.md) | Columns, units, filters, quality, and cleaning decisions |
| [`docs/02_metodologia.md`](docs/02_metodologia.md) | Unit of analysis, features, DoE, metrics, selection, and robustness |
| [`docs/03_resultados.md`](docs/03_resultados.md) | Tables, figures, interpretation, and limitations |
| [`docs/04_respuesta_criticas.md`](docs/04_respuesta_criticas.md) | Point by point: the 5 critiques from the 10-nov meeting |
| [`docs/05_guion_defensa.md`](docs/05_guion_defensa.md) | 12-minute script with timings and difficult questions |
| [`docs/06_trabajos_relacionados.md`](docs/06_trabajos_relacionados.md) | Literature and research gap |
| [`docs/07_borrador_articulo.md`](docs/07_borrador_articulo.md) | SBPO/ENEGEP draft (≤ 15 pages) |
| [`docs/08_guia_orange.md`](docs/08_guia_orange.md) | Step-by-step Orange 3 workflow and verification |

---

## 6. Main artifacts

| File | Contents |
|---|---|
| `reports/tables/doe_resultados.csv` | 504 runs × 22 metric columns |
| `reports/tables/doe_ranking.csv` | Multicriteria ranking and score |
| `reports/tables/final_resumen.json` | Metrics and profiles of the final model |
| `reports/tables/final_labels.csv` | Label and descriptors per unit (700 rows) |
| `reports/tables/final_perfil_clusters.csv` | Archetype table |
| `reports/tables/final_tests_descriptores.csv` | Kruskal–Wallis + FDR + ε² |
| `reports/tables/final_exposicion_distribuidoras.csv` | Exposure by distribution utility (101) |
| `reports/tables/mercado_variacion.csv` | cativo, libre, and GD: 2021 vs last 12 m |
| `reports/figures/01…13_*.png` | Visual evidence of the pipeline |
| `reports/orange/aneel_orange.csv` | 700 × 41 for Orange (descriptors + label) |
| `reports/orange/aneel_orange_serie68.csv` | 700 × 72 (raw 68-month series + metadata + label) |
| `reports/orange/aneel_orange_serie68_z.csv` | 700 × 73 (winsorized series and z per row: exact replica of the model) |
| `reports/tables/orange_verificacion.json` | Orange replica (ARI = 1,0) and alternative with descriptors |

---

## 7. Stated limitations

1. The panel measures **billed consumption in the cativo**, not total physical consumption or
   self-consumption. A segment may decline because it migrated to the mercado libre.
2. Consumption class explains part of the structure: adjusted Cramér's V 0,195
   and ARI 0,333. The archetypes describe trajectories; they do not replace the class.
3. Excluded are 34 segments with coverage < 95 % (0,6 % of consumption).
4. The action recommended for each archetype requires validation by business
   specialists; the project delivers the signal and the dashboard, not the final policy.
5. The data end in 2026-08; they do not incorporate later changes.

---

## 8. Academic context

Final project for **IND2622 — Ciência de Dados para Processos de Negócio**
(Prof. Dra. Fernanda Baião, PUC-Rio). Reference methodology: *Lean Data
Science Research Life Cycle* (Shcherbakov et al., 2014), with experiment
traceability (MLflow) and independent visual verification (Orange).
