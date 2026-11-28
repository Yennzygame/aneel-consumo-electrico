# Methodology and experimental design

This document explains **why** each methodological decision is the way it is, not
just what was done. It is intended to defend the work in an academic review and
to allow another person to reproduce it.

---

## 1. Research framework

The *Lean Data Science Research Life Cycle* (Shcherbakov et al., 2014) is adopted:

```
Problem understanding
        ↓
Data acquisition and profiling
        ↓
Internal research cycle  ← DoE + MLflow
        ↓
Visualization and post-processing
        ↓
Business actions
        ↓
Feedback
```

The **internal cycle** is the methodological core: an algorithm is not chosen for
convenience; a factorial experiment is designed, every run is logged and
selection uses an explicit criterion.

---

## 2. Unit of analysis

### 2.1 Conceptual definition

> **Market segment:** the combination of a distributor and a consumption class,
> observed monthly.

```
u = (SigAgenteDistribuidora, DscClasseConsumoMercado)
X_u = [consumo_{2021-01}, …, consumo_{2026-08}] ∈ ℝ^68
```

It is not a consumer: ANEEL does not publish microdata by meter. It is the monthly
aggregate that the regulator does publish and on which tariff, planning and
monitoring decisions are made.

### 2.2 Why this unit and not another

| Alternative | Problem |
|---|---|
| Individual consumer | does not exist in the open data |
| Distributor | mixes residential, industrial and rural; loses the heterogeneity that motivates the study |
| Class at national level | erases differences between concessions |
| State / region | geographic criterion that the project seeks to overcome |
| **Distributor × class** | finest granularity published, comparable across concessions and actionable |

### 2.3 Decision usefulness

The archetype makes it possible to answer:

- Which segments of a distributor are losing consumption?
- How much cativo consumption is exposed to contraction?
- Which classes explain the decline: industrial, rural, commercial?
- Where to prioritize retention versus migration to the free market?
- Which distributors require a demand forecast review?

The unit is not a customer to whom marketing is directed, but a **market
segment** to which a monitoring policy, a retention priority or a planning
hypothesis is assigned. That is the distinction the professor asked to make
explicit.

---

## 3. Data preparation

1. **Chunked ingestion** (400.000 rows) to avoid loading 6,67 M × 18 columns into
   memory.
2. **Brazilian parsing** of `VlrMercado`.
3. **Market filter**: `Regular` + `CATIVO`.
4. **Variable selection**: only `Energia TUSD (kWh)`.
5. **Aggregation** by unit × month (sum of kWh, sum of consumers).
6. **Panel** of 55.140 cells and 833 units.
7. **Class filter** (7 classes of served market) → 734 units.
8. **Coverage ≥ 95 %** and internal gaps ≤ 2 months → **700 units**.
9. **Linear interpolation** only of small internal gaps.
10. **Final window** 2021-01 … 2026-08 (68 months).

Interpolation is applied after deciding inclusion: a unit with more than 2
consecutive missing months is excluded, not invented.

---

## 4. Representations

Five families are compared, not one:

| Representation | Dimension | Captures | Limitation |
|---|---:|---|---|
| `serie68` | 68 | full shape, trend, seasonality, shocks | high dimensionality |
| `estacional12` | 12 | average seasonal pattern | loses evolution |
| `descriptores` | 19 | interpretable shape summary | loses temporal detail |
| `pca2/pca3_serie` | 2–3 | compressed shape | loses unexplained variance |
| `pca2/pca3_estacional` | 2–3 | compressed seasonality | loses trend |

### 4.1 Normalization

**Row-wise** normalization removes the consumption level:

$$
z_{u,t} = \frac{y_{u,t} - \bar y_u}{s_u}
$$

Thus two segments with the same shape but a 1000× difference in MWh become
comparable. The following are also tested:

- `log_z_fila`: compresses skewness before standardizing.
- `minmax_fila`: maps each series to [0, 1].
- `winsor_z_fila`: clips the extreme 1 % of each series before standardizing;
  reduces the effect of outlier peaks.
- `z_columna`: standardizes each month against the cross-section (competes, but
  does not remove size).
- `robust_columna`, `minmax_columna`, `winsor_z_columna`: variants for
  descriptors.

**Not all combinations are valid.** Applying a row z-score to a vector of
heterogeneous descriptors (trend, drawdown, sines/cosines) makes no sense: it
would destroy each descriptor's information. Hence the DoE uses 18 valid
pipelines, not 40 blind combinations.

---

## 5. Experimental design

### 5.1 Factors

| Factor | Levels | Rationale |
|---|---|---|
| Representation × scaling | 18 pipelines | test full shape, summary and compression |
| Algorithm | KMeans, Ward, Average, Complete | partitional vs hierarchical; different linkage criteria |
| Number of clusters | k = 2…8 | reasonable range for actionable segmentation |

**Total: 18 × 4 × 7 = 504 runs.**

### 5.2 Why 504 and not 9

The 10-Nov critique was correct: 9 runs do not allow separating the effect of
representation, algorithm, `k` and scaling. With 504 runs:

- each factor is evaluated with the others controlled;
- a ranking can be built and sensitivity analyzed;
- interactions are detected (for example, PCA works well with KMeans but poorly
  with Average);
- the conclusion does not depend on a single lucky choice.

It is not claimed that 504 is a full factorial of all possible levels: it is a
**full factorial over 18 valid pipelines**, which is the defensible design space.
Adding invalid pipelines would only inflate the number.

### 5.3 Comparison in a common space

A classic problem: silhouette in 2 dimensions (PCA) tends to be higher than in
68 dimensions, not because the partition is better, but because the geometry is
simpler. To avoid this, each partition is evaluated in:

1. **Own space** (`*_espacio`): the geometry used for clustering.
2. **Common reference space** (`*_ref`): the 68-month series standardized by row,
   identical for all runs.
3. **PCA-10 reference space** (`silhouette_ref_pca10`): additional dimensionality
   control.

Selection uses the common space. This is a key decision for a fair comparison.
The effect can be extreme: `descriptores | robust_columna |
average | k = 2` obtains silhouette 0,980 in its own space and 0,027 in the
common space. Ranking by the own metric would have selected a geometry artifact.

### 5.4 Metrics

| Metric | Formula / idea | Direction |
|---|---|---|
| Silhouette | $(b_i-a_i)/\max(a_i,b_i)$ averaged | ↑ |
| Davies–Bouldin | average of $(S_i+S_j)/M_{ij}$ | ↓ |
| Calinski–Harabasz | $\frac{tr(B)/(k-1)}{tr(W)/(n-k)}$ | ↑ |
| Inertia (WCSS) | sum of distances to the centroid | ↓ (KMeans only) |
| Balance | $n_{\min}/n_{\max}$ | ↑ |
| Singletons | clusters of size 1 | = 0 |
| Stability | mean ARI in 80/20 subsampling | ↑ |

### 5.5 Stability

For each run:

1. The 700 units are shuffled with seed 42 + r.
2. Train on 80 %.
3. Held-out units are assigned to the nearest centroid.
4. ARI is computed against the full partition.
5. Repeat 10 times in the DoE and 100 times for the final model.

This answers a question silhouette does not: *does the partition survive if
20 % of the data changes?*

### 5.6 Logging

Each run is logged in MLflow (`mlflow.db`) with:

- parameters: representation, scaling, algorithm, k, features, samples, seed;
- metrics: all of the above;
- tags: stage, run_key;
- run name: `representacion|escalado|algoritmo|kN`.

---

## 6. Model selection

### 6.1 Interpretability filters

Before scoring, the following are discarded:

- `k < 3` or `k > 6`;
- minimum cluster < 3 % of units;
- solutions with singletons;
- `silhouette_ref < 0,10`.

**68 candidates** remain out of 504.

**Why `k = 2` is excluded.** With two groups one can only say “high vs low”,
which is precisely the criterion the project wants to overcome. The decision
needs to distinguish contraction, stability and growth. In addition, the score
penalizes the lack of parsimony with an explicit function.

### 6.2 Multicriteria score

$$
\text{score} = 0{,}35\,s_{sil} + 0{,}25\,s_{est} + 0{,}15\,s_{DB}
+ 0{,}10\,s_{CH} + 0{,}10\,s_{bal} + 0{,}05\,s_{pars}
$$

where each $s$ is the percentile rank (1 = best) and $s_{pars}=1-(k-3)/3$.

The weights reflect the problem's priorities:

- 35 % separation (clustering quality);
- 25 % stability (credibility);
- 15 % Davies–Bouldin and 10 % Calinski (internal consistency);
- 10 % balance (actionability);
- 5 % parsimony (interpretability).

These are not “optimal” weights: they are an explicit statement of preferences.
Any reviewer can change them and recompute the ranking with
`src/select_final.puntuar_doe`.

### 6.3 Result

| Criterion | Value |
|---|---|
| Model | `serie68 \| winsor_z_fila \| kmeans \| k=3` |
| Silhouette (own space) | 0,2635 |
| Silhouette (common space) | 0,2553 |
| Davies–Bouldin (common) | 1,876 |
| Calinski–Harabasz (common) | 230,8 |
| Stability (10 rep.) | 0,928 |
| Stability (100 rep.) | **0,883** (sd 0,113) |
| Balance | 0,40 |
| Smallest cluster | 21 % |

The grid's maximum silhouette is 0,312 with `k = 2`, but it is not an actionable
solution. Among `k ≥ 3`, the selected model is the best trade-off, not the
maximum of a single metric.

---

## 7. Statistical validation of the archetypes

### 7.1 Are the groups distinct?

Kruskal–Wallis per descriptor (does not assume normality):

$$
H = \frac{12}{N(N+1)}\sum_j \frac{R_j^2}{n_j} - 3(N+1)
$$

with Benjamini–Hochberg FDR correction. Effect size:

$$
\varepsilon^2 = \frac{H - (k-1)}{N - k}
$$

Result: all 19 descriptors significant after FDR; the largest effects are
trend (0,72), 12-month growth (0,71), mean YoY (0,62) and drawdown (0,29).

### 7.2 Are the groups just the consumption class?

Three tests:

1. **Cramér's V** between archetype and class: 0,568 (strong association).
2. **Re-clustering after removing the class mean effect**: each unit has its class
   centroid subtracted and KMeans is run again.
3. **ARI** between the original and adjusted partitions: 0,333.

Interpretation: class explains part of the structure, but not all. The adjusted
Cramér's V drops to 0,195 and own structure survives. This is a declared
limitation, not a hidden result.

### 7.3 Is the contraction real?

Compared with market context:

| Series | 2021 | Last 12 m | Change |
|---|---:|---:|---:|
| Cativo regular | 24.677 GWh/mes | 21.521 GWh/mes | −12,8 % |
| Libre | 12.588 | 16.779 | +33,3 % |
| GD injected | 972 | 8.429 | +767 % |
| GD consumed | 1.057 | 5.980 | +466 % |

The decline in cativo coincides with migration to the free market and
self-generation. It is consistent with a structural change in the market.

---

## 8. Threats to validity

| Threat | How it is mitigated | Remaining limit |
|---|---|---|
| Poorly defined unit | formal definition + 700 auditable units | no consumer microdata |
| Scale dominates | row normalization + common-space comparison | shape does not capture level |
| Overfitting to the algorithm | 4 algorithms × 7 k × 18 pipelines | not all existing algorithms are tested |
| Instability | 80/20 subsampling with 100 repetitions | not forward temporal validation |
| Disguised class | Cramér's V + ARI after removing class effect | residual association 0,195 |
| Partial data | exclusion of 2026-09 and coverage ≥ 95 % | 34 units excluded |
| Causal interpretation | we speak of “compatible with migration”, not cause | no free-market contract data |

**Natural future work:** temporal validation (*backtesting*: train on 2021-2024
and evaluate label stability in 2025-2026), a migration prediction model and
validation with ANEEL/distributor specialists.

---

## 9. Reproducibility

- Global seed 42.
- Idempotent pipeline per stage.
- 504 runs logged in MLflow.
- Figures and tables regenerable with `python -m src.select_final --auto`.
- Notebooks run end to end.
- Environment documented in `requirements.txt`.
- `run_all.ps1` reproduces everything on Windows/PowerShell.

---

## 10. Methodological references

- Shcherbakov, M. et al. (2014). *Lean Data Science Research Life Cycle.*
- Rousseeuw, P. (1987). Silhouettes: a graphical aid to cluster analysis.
- Davies, D. & Bouldin, D. (1979). A cluster separation measure.
- Caliński, T. & Harabasz, J. (1974). A dendrite method for cluster analysis.
- Hubert, L. & Arabie, P. (1985). Comparing partitions (ARI).
- Benjamini, Y. & Hochberg, Y. (1995). Controlling the false discovery rate.
- Cramér, H. (1946). *Mathematical Methods of Statistics.*
