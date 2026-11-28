# Response to the critiques from the November 10 meeting

The meeting with the professor raised five objections. This document answers them
one by one, with the quotation, the diagnosis, the implemented correction and the
verifiable evidence.

---

## Critique 1 — “I don't understand what the unit of analysis is”

> *“I'm not managing to understand what each datum is: is it a consumer, a
> distributor, a pair, what is it? […] What is each row of the table?”*

### Diagnosis

The previous answer (“it is the distributor × class pair”) was correct but
insufficient: it did not say **what each row contains**, **what each column
represents** or **why this unit and not another**. In addition, the presentation
mixed the raw matrix with the normalized matrix and it was unclear what was
being clustered.

### Correction

1. **Formal and explicit definition:**

   ```
   unidad = distribuidora × clase de consumo
   X_u = [consumo_2021-01, …, consumo_2026-08] ∈ ℝ^68
   ```

   Each row is a **market segment**, not a consumer. Each column is a month.
   The value is billed consumption in the cativo market, in MWh.

2. **Complete data dictionary:** `docs/01_diccionario_datos.md` describes the
   18 raw columns, the 6 derived columns and the 19 features.

3. **Row funnel:** 6.671.150 → 2.116.425 → 302.717 → 55.140 → 700.

4. **Traceability in notebook:** `notebooks/01_calidad_y_unidad_analisis.ipynb`
   shows a raw row, the `VlrMercado` problem and the construction of the panel.

### Evidence

- 700 units, 101 distributors, 99,4 % of filtered consumption.
- Table of included units in `reports/tables/final_labels.csv`.
- Figure `02_unidades.png`.

### Oral response (20 s)

> “Each row is a segment: a distributor and a consumption class. It is not a
> consumer because ANEEL does not publish microdata. Each column is a month; the
> full row is the 68-month series for that segment. We cluster segments, not
> customers, and that is what makes it possible to decide on tariffs, retention
> and planning.”

---

## Critique 2 — “What is the point of clustering this? What do you do differently with each group?”

> *“If I cluster customers, I can run different campaigns. If I cluster students,
> I can design different journeys. For the unit you are clustering, what can you
> do differently? I'm not understanding the problem.”*

### Diagnosis

The previous project showed clusters but no consequences. “Three archetypes”
is not a decision. The bridge between result and action was missing.

### Correction

A **decision matrix** was built explicitly:

| Archetype | Signal | Priority | Action | Indicator |
|---|---|---|---|---|
| Contracción sostenida | −1,12 %/month; −43 % in 12 m | High | Review price/contract and free-market churn risk; prioritize retention in large segments | Δ quarterly consumption; cativo vs free share |
| Base estable | trend ~0; high persistence | Medium | Maintain and monitor regime changes | alert if absolute trend > 0,5 %/month |
| Crecimiento acelerado | +38 % in 12 m; Iluminação pública / Poder público | Medium-high | Ensure capacity and coverage; review projection | forecast error; % growth |

In addition, the view by distributor was added
(`reports/tables/final_exposicion_distribuidoras.csv`), which translates the
archetype into **cativo exposure**:

- 36 distributors have contraction as the dominant group.
- The five largest have between 30 % and 48 % of their consumption in contraction.
- The trend × volatility quadrant makes it possible to prioritize tariff review
  and network planning.

### Why the unit does support decisions

| Decision | How the archetype is used |
|---|---|
| Cativo market retention | identify contracting segments and their weight |
| Tariff review | compare distributors with similar archetype mixes |
| Network planning | separate accelerated growth from stable base |
| Demand forecasting | apply a trend assumption per archetype, not one global one |
| Regulatory monitoring | alert regime changes by segment |

### Evidence

- `docs/03_resultados.md` §4 and §7.
- `notebooks/04_resultados_y_decision.ipynb` §6.
- Figure `11_exposicion_distribuidoras.png`.

### Oral response (25 s)

> “The archetype is not a customer: it is a market segment. With it, a
> distributor knows what part of its cativo is in contraction, how much it weighs
> and in which class. That feeds three decisions: retention, tariff review and
> demand forecasting. The decision matrix is in the document, and so is the
> distributor dashboard.”

---

## Critique 3 — “Nine scenarios are insufficient”

> *“An experimentation plan for a data science project with nine runs is very
> little. It is not enough to guarantee robustness. […] You have to explain how
> many scenarios were actually run.”*

### Diagnosis

Correct. Nine runs do not allow separating representation, scaling, algorithm and
`k`. Moreover, the number was presented incorrectly: it spoke of “9 scenarios”
when in fact they were 9 combinations of a broader matrix.

### Correction

**504 runs** with a full factorial over 18 valid pipelines:

```
18 pipelines (representación × escalado)
× 4 algoritmos (KMeans, Ward, Average, Complete)
× 7 valores de k (2…8)
= 504
```

- All logged in MLflow (`ANEEL_Clustering_DoE`).
- Metrics in own space and in common reference space.
- 80/20 subsampling stability in all runs.
- Multicriteria ranking with interpretability filters (68 candidates).

### Evidence

| Element | Where |
|---|---|
| 504 raw runs | `reports/tables/doe_resultados.csv` |
| Ranking | `reports/tables/doe_ranking.csv` |
| Top 20 | `reports/tables/doe_top20.csv` |
| MLflow log | `mlflow.db` (experiment `ANEEL_Clustering_DoE`) |
| Analysis | `notebooks/03_doe_y_mlflow.ipynb` |
| Methodology | `docs/02_metodologia.md` §5 |

### Oral response (20 s)

> “The critique was correct. We went from 9 to 504 runs: 18 representation and
> scaling pipelines, times 4 algorithms, times k from 2 to 8. Every run is in
> MLflow with its metrics and its stability. We did not pick the first one that
> worked: there is a ranking and an explicit criterion.”

---

## Critique 4 — “The scatter plot had the same variable on X and Y”

> *“That chart had the same variable on the X axis and on the Y axis. What is
> the point of a chart that has the same variable on X and Y?”*

### Diagnosis

The previous chart plotted two columns that in practice represented the same
thing (or nearly), so the “perfect separation” was a visual artifact. It had no
interpretable axes and no justified projection.

### Correction

Figure `07_pca_scatter.png` now uses **PC1 vs PC2** of the row-standardized
series:

- PC1 and PC2 are orthogonal components, not the same variable.
- The percentage of explained variance is reported on the axes.
- The color is the archetype assigned by the final model.
- Separation is read as structure in the plane, not as identity of axes.

In addition, the main evidence of separation is no longer the scatter: it is the
**normalized centroids** (`08_centroides.png`) and the **descriptor
distributions** (`09_descriptores.png`), which show separation in the variables
that clustering actually uses.

### Evidence

- `reports/figures/07_pca_scatter.png` (PC1 vs PC2, with variance on axes).
- `reports/figures/08_centroides.png`.
- `notebooks/04_resultados_y_decision.ipynb` §1.
- Code: `src/select_final.py`, function `fig_pca`.

### Oral response (15 s)

> “You were right: the previous scatter had no interpretable axes. We replaced
> it with PC1 vs PC2, with explained variance on each axis and archetype color.
> But the strong evidence is not the scatter: it is the centroids and the
> descriptors, which show separation in the 68 dimensions the model uses.”

---

## Critique 5 (cross-cutting) — “These are time series and you clustered them without looking at temporality”

> *“I have the impression that your data are time series and you are clustering
> things that are actually time series, without looking at the temporality of
> that data.”*

### Diagnosis

The 69-column matrix **does** preserve temporality, but the presentation did not
make it evident and the normalization could be interpreted as a loss of the
sequence.

### Correction

1. **The main representation is the full 68-month series**, not a cross-sectional
   summary. Each column is a month and order matters.
2. **Explicit temporal features:** trend, 12-month growth, YoY, drawdown,
   autocorrelations, seasonality and circular encoding of the peak/trough.
3. **Temporal centroids:** `08_centroides.png` shows the mean trajectory of each
   archetype over the 68 months.
4. **The window is declared:** 2021-01 to 2026-08; 2026-09 is excluded as
   partial.
5. **Stability is measured by resampling units**, not months; it is declared as
   a limitation and forward temporal validation is proposed as future work.

### Evidence

- `notebooks/02_representaciones_y_normalizacion.ipynb` §1 and §2.
- `docs/01_diccionario_datos.md` §6.3.
- `reports/figures/08_centroides.png`.

### Oral response (20 s)

> “Yes, we did look at temporality: the unit is the full 68-month series and the
> features are trajectory-based, not cross-sectional. The clustering groups
> series shapes. The stability we report is by resampling units; forward temporal
> validation is the next step, and we declare it as a limit.”

---

## Before / after summary

| Critique | Before | Now |
|---|---|---|
| Unit of analysis | “pair” without operational definition | formal definition + 700 auditable units + dictionary |
| Usefulness | 3 clusters without consequences | decision matrix + exposure by distributor |
| DoE | 9 scenarios | 504 runs + common space + stability + MLflow |
| Scatter | duplicated / non-interpretable axes | PC1 vs PC2 + centroids + descriptors |
| Temporality | not made explicit | 68-month series + trajectory features + declared limit |

---

## What is acknowledged as a limitation (not hidden)

1. Class explains part of the structure (adjusted V 0,195; ARI 0,333).
2. Cativo measures billed consumption, not physical consumption.
3. No forward temporal validation yet.
4. The recommended action needs validation with the business.
5. Orange remains a visual verification in a separate environment, not the
   engine of the result.

Acknowledging these limits is part of the answer: the professor did not ask to
hide uncertainty, she asked for clarity about what is being clustered and why.
