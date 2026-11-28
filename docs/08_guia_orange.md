# Orange 3 guide

Orange is used as **independent visual verification**, not as the engine of the
result. Clustering is produced in Python, tracked in MLflow, and validated with
statistical tests; Orange lets an analyst repeat the flow with nodes and confirm
that the structure appears without writing code.

---

## 1. Actual verification status

Orange was installed in a separate environment:

```
Python 3.14.7
Orange 3.41.0
```

and `tools/orange_check.py` was run. Result:

| Test | ARI vs project | Sizes | Silhouette | Interpretation |
|---|---:|---|---:|---|
| Replica of the final model (`aneel_orange_serie68_z.csv`) | **1,000** | 366 / 187 / 147 | 0,2635 | the normalized CSV and configuration reproduce the exact partition |
| Alternative with 19 descriptors + Normalize by column | 0,036 | 509 / 185 / 6 | — | descriptors are not a stable basis for k = 3 |

**Honest caveat.** Orange internally uses the same KMeans from scikit-learn, so
ARI = 1 validates the **export, normalization, and configuration**, not a
different algorithm. The value of the verification is that a third party can
open the CSV in Orange Canvas and obtain the same structure.

The full JSON is at `reports/tables/orange_verificacion.json`.

---

## 2. Delivered files

| File | Rows × columns | Purpose |
|---|---|---|
| `reports/orange/aneel_orange_serie68_z.csv` | 700 × 73 | **exact replica** of the final model (winsorized series and row-wise z-score) |
| `reports/orange/aneel_orange_serie68.csv` | 700 × 72 | raw series in MWh, for exploring scales |
| `reports/orange/aneel_orange.csv` | 700 × 41 | label + 19 descriptors + PC1–PC3 + 12 months |

Metadata columns in all three: `unidad`, `agente`, `clase`, `cluster`,
`cluster_nombre`.

---

## 3. Why no `.ows` is delivered

The `ferramenta_orange.ows` file from the previous project is in **Orange 2 XML**
and does not open in Orange 3. Converting it manually is prone to schema errors,
and a corrupt workflow is worse than none.

The alternative is to rebuild it in 2 minutes with the steps below. The CSV
already contains everything needed; the workflow adds no new information, only
the visual layout.

If an `.ows` is required for delivery, it can be saved from Orange Canvas after
following Option A and attached as evidence of the session.

---

## 4. Installing Orange (separate environment)

Do not install Orange in the project's main environment: the pipeline runs with
Python 3.15 / pandas 3.0 / scikit-learn 1.9, and Orange brings its own versions.

```powershell
py -3.14 -m venv .venv-orange
.venv-orange\Scripts\activate
python -m pip install orange3
```

Verify:

```powershell
python -c "import Orange; print(Orange.__version__)"
```

On this machine: `3.41.0`.

To run the verification:

```powershell
.venv-orange\Scripts\python tools\orange_check.py
```

---

## 5. Flow A — exact replica in Orange Canvas

1. **File**
   - Open `reports/orange/aneel_orange_serie68_z.csv`.
   - *Info* should show 700 instances and 73 variables.

2. **Select Columns**
   - **Target**: `cluster_nombre` (categorical, for coloring).
   - **Features**: the 68 columns `2021-01` … `2026-08`.
   - **Meta variables**: `unidad`, `agente`, `clase`, `cluster`.
   - **Do not** include `cluster_nombre` or `cluster` as features.

3. **k-Means**
   - Number of clusters: **3**
   - Initialization: **k-means++**
   - Number of initializations: **10**
   - Maximum iterations: 300
   - Random seed: **42**
   - *Do not* check "Normalize features".

4. **Distances**
   - Metric: **Euclidean**.
   - Connect from the output of **File** (not from k-Means).

5. **Silhouette**
   - Connect **Distances** → *Distances*.
   - Connect **k-Means** → *Cluster labels*.

6. **Scatter Plot**
   - Open `aneel_orange.csv` in a second **File**.
   - Axes: **PC1** and **PC2**.
   - Color: `cluster_nombre`.
   - This replaces the earlier scatter with duplicated axes.

7. **Box Plot**
   - Variable: `tendencia_pct_mes`.
   - Group by `cluster_nombre`.
   - It should show contraction separated from the rest.

8. **Data Table**
   - Review `unidad`, `cluster_nombre`, `tendencia_pct_mes`,
     `crecimiento_12m`.

### Expected result

| Orange cluster | Size | Equivalent |
|---|---:|---|
| 0 | 366 | Contracción sostenida |
| 1 | 187 | Base estable |
| 2 | 147 | Crecimiento acelerado |

Silhouette ≈ **0,2635**. ARI against `final_labels.csv` = **1,000**.

---

## 6. Flow B — control with descriptors

Useful for showing why the representation matters.

1. **File** → `reports/orange/aneel_orange.csv`.
2. **Select Columns**
   - Target: `cluster_nombre`.
   - Features: the 19 descriptors (`cv` … `valle_cos`).
   - Exclude `total_mwh`, `consumidores_medios`, `PC1`, `PC2`, `PC3`.
3. **Preprocess** → *Normalize Features* (by column).
4. **k-Means** → k = 3, seed 42.
5. **Silhouette** and **Scatter Plot**.

Observed result: a cluster of **6 units** and ARI = 0,036 against the final
model. This is not a failure of Orange: it is the same lesson from the DoE, where
descriptors with column-wise normalization were excluded for minimum size and
balance.

---

## 7. Why "Normalize by row" is not used in Orange

Orange normalizes **by column** (each feature across instances), not by row (each
series against its own mean). The final model needs the latter: column-wise
normalization mixes the scale of different months and does not remove segment
size.

That is why the pipeline exports `aneel_orange_serie68_z.csv` already normalized
by row. This is the correct way to replicate the result in Orange without relying
on an option the tool does not offer.

---

## 8. Troubleshooting

| Symptom | Likely cause | Solution |
|---|---|---|
| A single cluster with 700 units | `cluster` or `cluster_nombre` was left as a feature | check *Select Columns* |
| Clusters by size (giants vs small) | the MWh CSV was used, not the `_z` one | open `aneel_orange_serie68_z.csv` |
| Very high silhouette (0,8+) | evaluation is on 2 PCs or with duplicated axes | use *Distances* over the 68 features |
| k-Means does not converge | data contain NaN | the CSV has no NaN; check the import |
| Sizes do not match | different seed or `n_init` | seed 42, n_init 10 |
| Orange does not open the old `.ows` | it is Orange 2 XML | rebuild with this guide |

---

## 9. What Orange demonstrates and what it does not

**Demonstrates**

- The exported CSV is consistent and readable by an external tool.
- The k = 3 configuration reproduces the partition.
- An analyst without Python can see the groups and their descriptors.

**Does not demonstrate**

- That the algorithm is different: it is the same KMeans.
- That the partition is valid on its own: that is supported by the DoE, stability,
  and statistical tests.
- That the business decision is correct: that requires validation with experts.

Orange is a piece of traceability and communication, not the source of truth.
