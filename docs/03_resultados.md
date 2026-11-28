# Results

All numbers in this document come from the artifacts in
`reports/tables/` and are reproducible with the commands in `README.md`.

---

## 1. From raw data to panel

| Stage | Result |
|---|---:|
| Raw rows (6 CSVs) | 6.671.150 |
| Regular + CATIVO rows | 2.116.425 |
| `Energia TUSD (kWh)` rows | 302.717 |
| Panel cells | 55.140 |
| Potential units | 833 |
| Units with analyzable classes | 734 |
| **Included units** | **700** |
| Distributors | 101 |
| Included consumption | 1.587,2 TWh |
| Coverage of filtered consumption | 99,4 % |

The 34 excluded units total 10,2 TWh (0,6 %) and have coverage < 95 %.

---

## 2. Experimental design

- **504 runs** = 18 pipelines × 4 algorithms × k = 2…8.
- Runtime: 3,1 min.
- All logged in MLflow (`ANEEL_Clustering_DoE`).
- 68 candidates after interpretability filters.

### 2.1 Top of the ranking

| run_key | k | Silhouette (common) | Davies–Bouldin | Stability | Balance | Score |
|---|---:|---:|---:|---:|---:|---:|
| `serie68\|winsor_z_fila\|kmeans\|k3` | 3 | 0,2553 | 1,876 | 0,928 | 0,402 | 0,902 |
| `serie68\|z_fila\|kmeans\|k3` | 3 | 0,2548 | 1,885 | 0,911 | 0,425 | 0,894 |
| `serie68\|log_z_fila\|kmeans\|k3` | 3 | 0,2519 | 1,910 | 0,935 | 0,423 | 0,889 |
| `pca2_serie\|none\|kmeans\|k3` | 3 | 0,2548 | 1,879 | 0,897 | 0,439 | 0,878 |
| `pca3_serie\|none\|kmeans\|k3` | 3 | 0,2548 | 1,882 | 0,900 | 0,442 | 0,868 |

**Reading.** The top three positions are the same representation
(`serie68`) with different normalizations. PCA is close in silhouette but
loses stability and adds no interpretability. Hierarchical algorithms perform
worse in mean stability (Ward 0,557; Average 0,672; Complete 0,521)
compared with KMeans (0,845).

### 2.2 The maximum silhouette is not the answer

The grid maximum is **0,312** with `k = 2` (`pca2_serie` or `serie68`). It is
discarded because:

- with two groups, contraction cannot be distinguished from stability/growth;
- balance is high but the interpretation is trivial (“high vs low”);
- the score penalizes `k < 3` by design.

The most illustrative case of the common space is
`descriptores | robust_columna | average | k = 2`: silhouette **0,980** in its
own space and **0,027** in the reference space. Had ranking used the own metric,
a geometry artifact would have been chosen. This is made explicit in the
defense: **we did not choose the highest number, we chose the best documented
trade-off.**

---

## 3. Final model

`serie68 | winsor_z_fila | kmeans | k = 3`

| Metric | Value |
|---|---:|
| Silhouette (own space) | 0,2635 |
| Silhouette (common space) | 0,2553 |
| Inertia | 26.027,4 |
| Stability 100 subsamples | **0,883** (sd 0,113) |
| Seed stability | 0,967 |
| Cramér's V vs class | 0,568 (p = 2,9e-89) |
| Cramér's V after removing class | 0,195 (p = 3,7e-07) |
| ARI original vs adjusted | 0,333 |

---

## 4. Archetypes

| | Contracción sostenida | Base estable | Crecimiento acelerado |
|---|---:|---:|---:|
| Units | 366 | 187 | 147 |
| % of units | 52,3 % | 26,7 % | 21,0 % |
| Total consumption (TWh) | 629,8 | 710,0 | 247,3 |
| % of consumption | 39,7 % | 44,7 % | 15,6 % |
| Mean CV | 0,329 | 0,190 | 0,213 |
| Trend (%/month) | **−1,125** | +0,377 | +0,417 |
| 12-month growth | **−43,0 %** | +27,7 % | +38,4 % |
| Seasonal amplitude | 0,347 | 0,375 | 0,336 |
| Seasonality strength | 0,178 | 0,445 | 0,311 |
| Annual autocorrelation | 0,615 | 0,685 | 0,504 |
| Consumers (avg.) | 12,2 M | 58,4 M | 15,8 M |

![Centroids](../reports/figures/08_centroides.png)

### 4.1 Contracción sostenida (366 units, 39,7 % of consumption)

- Trend −1,12 %/month and a 43 % drop in the last 12 months.
- 100 % of the units in the group have a negative trend.
- Highest CV (0,329): the decline is not clean; it has noise and seasonality.
- Composition: Industrial 91 (24,9 %), Rural 79 (21,6 %), Comercial 77 (21,0 %),
  Serviço público 63 (17,2 %), Iluminação pública 44 (12,0 %).
- It is the most numerous group but not the one with the largest consumption:
  they are small/medium segments, many of them in distributors in the Northeast
  and the South.

### 4.2 Base estable (187 units, 44,7 % of consumption)

- Trend +0,38 %/month, growth +27,7 %, high annual persistence (0,685).
- Lowest CV (0,190): predictable behavior.
- Composition: Residencial 81 (43,3 %), Poder público 57 (30,5 %),
  Comercial 20 (10,7 %).
- It concentrates 58,4 M consumers: the bulk of the residential base.
- **It does not mean “without risk”**: several large distributors have this group
  as dominant and still have a negative weighted trend (see §6).

### 4.3 Crecimiento acelerado (147 units, 15,6 % of consumption)

- Trend +0,42 %/month, growth +38,4 %, but high volatility (yoy_std 0,495).
- Composition: Iluminação pública 56 (38,1 %), Poder público 36 (24,5 %),
  Serviço público 21 (14,3 %).
- Dominated by EQUATORIAL GO (17,8 %), ENEL CE (15,5 %) and EQUATORIAL PA (12,7 %).
- Growth is concentrated in public consumption, not in industry or residential.

### 4.4 Composition by class

| Class | Contracción | Base estable | Crecimiento |
|---|---:|---:|---:|
| Comercial | 77 | 20 | 4 |
| Iluminação pública | 44 | 0 | 56 |
| Industrial | 91 | 0 | 6 |
| Poder público | 8 | 57 | 36 |
| Residencial | 4 | 81 | 16 |
| Rural | 79 | 14 | 8 |
| Serviço público | 63 | 15 | 21 |

![Composition](../reports/figures/10_composicion_clases.png)

Industrial, Rural and Comercial are concentrated in contraction; Residencial and
Poder público in the stable base; Iluminação pública in growth. The association
is strong (V = 0,568) but not perfect: there are 4 residential units in
contraction and 6 industrial ones in growth.

---

## 5. Statistical validation

### 5.1 Descriptors

| Descriptor | H | p | ε² | q FDR |
|---|---:|---:|---:|---:|
| `tendencia_pct_mes` | 504,8 | 2,4e-110 | **0,721** | 4,6e-109 |
| `crecimiento_12m` | 499,3 | 3,8e-109 | **0,714** | 3,6e-108 |
| `yoy_media` | 434,6 | 4,2e-95 | 0,621 | 2,6e-94 |
| `drawdown_max` | 202,3 | 1,2e-44 | 0,287 | 5,5e-44 |
| `fuerza_estacionalidad` | 175,4 | 8,0e-39 | 0,249 | 3,0e-38 |
| `ac1` | 147,6 | 9,0e-33 | 0,209 | 2,8e-32 |
| `tendencia_r2` | 125,2 | 6,4e-28 | 0,177 | 1,7e-27 |
| `valle_cos` | 119,7 | 1,0e-26 | 0,169 | 2,5e-26 |

All 19 descriptors survive FDR. The separation is one of **trajectory**, not of
seasonality or noise.

### 5.2 Just class?

- Cramér's V = 0,568 → strong association.
- After subtracting each class centroid and re-clustering: V = 0,195 and ARI = 0,333.
- Conclusion: class explains a relevant part, but the archetype retains its own
  structure. It is reported as a limitation.

### 5.3 Stability

![Stability](../reports/figures/12_estabilidad.png)

Mean ARI 0,883 with 100 subsamples. The distribution has no catastrophic tails:
even the worst subsamples retain a recognizable structure.

### 5.4 Independent verification in Orange

The final model was exported to `reports/orange/aneel_orange_serie68_z.csv`
(winsorized, row-standardized series) and rebuilt in Orange 3.41 on a separate
Python environment. The replica reproduces the project's partition:

| Check | Result |
|---|---:|
| ARI vs. project | **1,0** |
| Match after label mapping | 1,0 |
| Silhouette | 0,2635 (= project) |
| Sizes | 366 / 187 / 147 |

As a negative control, the same routine with the 19 descriptors produces
ARI = 0,036 and sizes 509 / 185 / 6. That 6-unit cluster is consistent with the
descriptor representation having been left out of the DoE because of minimum
size and balance. The exact replica uses the same scikit-learn KMeans as the
pipeline: **it validates the export and the configuration, not a different
algorithm**, and this is stated accordingly. Details in `docs/08_guia_orange.md`
and `reports/tables/orange_verificacion.json`.

---

## 6. Market context

| Series | 2021 (GWh/mes) | Últimos 12 m (GWh/mes) | Change |
|---|---:|---:|---:|
| **Regular CATIVO** | 24.677 | 21.521 | **−12,8 %** |
| Regular LIVRE | 12.588 | 16.779 | +33,3 % |
| GD energía inyectada | 972 | 8.429 | +767,3 % |
| GD energía consumida | 1.057 | 5.980 | +465,6 % |
| Regular SUPRIMENTO | 340 | 218 | −35,9 % |
| Regular DISTRIBUIÇÃO | 413 | 480 | +16,3 % |

![Market](../reports/figures/13_mercado_cativo_livre_gd.png)

The decline in cativo is not an artifact: it coincides with the growth of the
free market and of GD. The cativo market loses share to self-generation
alternatives and free contracts.

**Interpretive limit.** The panel measures billed consumption in the cativo
market. A segment that migrates to the free market “falls” in cativo even though
it keeps consuming. Hence we speak of **cativo exposure**, not of a drop in
physical consumption.

---

## 7. Exposure by distributor

| Dominant cluster | Distributors |
|---|---:|
| Base estable | 49 |
| Contracción sostenida | 36 |
| Crecimiento acelerado | 16 |

- 36 distributors have contraction as the dominant group.
- 33 are in the “contraction-volatile” quadrant and 17 in “contraction-stable”.
- The largest distributors (ELETROPAULO, CEMIG-D, CPFL-PAULISTA, COPEL-DIS,
  COELBA) have the stable base as dominant, but between 30 % and 48 % of their
  consumption is in the contraction group.

| Distributor | Consumption (TWh) | % in contraction | Weighted trend | Dominant cluster |
|---|---:|---:|---:|---|
| ELETROPAULO | 156,0 | 34,1 % | −0,06 %/month | Base estable |
| CEMIG-D | 123,0 | 42,1 % | −0,36 % | Base estable |
| CPFL-PAULISTA | 103,4 | 39,5 % | −0,37 % | Base estable |
| COPEL-DIS | 98,8 | 48,2 % | −0,45 % | Base estable |
| COELBA | 87,5 | 29,8 % | −0,23 % | Base estable |

**Honest nuance.** A distributor having dominant cluster “base estable” does not
imply that its consumption is growing: the weighted trend may be negative
because a few large segments decline. Hence **two views** are reported:

- **unit count** → how widespread the phenomenon is;
- **consumption-weighted** → how much it weighs economically.

A count-only reading underestimates risk; a consumption-only reading hides that
contraction affects the majority of segments.

![Exposure](../reports/figures/11_exposicion_distribuidoras.png)

---

## 8. Figures

| File | Content |
|---|---|
| `01_cobertura_temporal.png` | monthly consumption and excluded partial month |
| `02_unidades.png` | size distribution by unit |
| `03_doe_calidad_estabilidad.png` | 504 runs: silhouette vs stability |
| `04_doe_heatmap.png` | effect of representation × scaling |
| `05_curva_k.png` | inertia elbow and silhouette by k |
| `06_silueta.png` | silhouette by unit and archetype |
| `07_pca_scatter.png` | **PC1 vs PC2** (correction of the previous scatter) |
| `08_centroides.png` | normalized centroids of the 3 archetypes |
| `09_descriptores.png` | descriptor distributions by archetype |
| `10_composicion_clases.png` | composition by class |
| `11_exposicion_distribuidoras.png` | risk by distributor |
| `12_estabilidad.png` | ARI distribution in 100 subsamples |
| `13_mercado_cativo_livre_gd.png` | cativo vs libre vs GD |

---

## 9. What would change the conclusion

| Change | Expected effect |
|---|---|
| Include the free market in the same matrix | would mix universes; the contraction archetype would be diluted |
| Use `VlrMercado` without separating units | invalid result (error of the previous work) |
| Choose k by pure silhouette | k = 2, no decision value |
| No row normalization | clusters by size, not by behavior |
| Shorter window (2025-2026) | less power to distinguish trend from noise |
| Forward temporal validation | would measure real persistence of labels; pending |

---

## 10. Conclusion

1. Cativo can be segmented into three stable, actionable archetypes.
2. Most segments are in sustained contraction.
3. Contraction coincides with migration to the free market and GD.
4. The result is robust (0,883), significant (FDR) and not just the class.
5. The decision can be localized by distributor and by class.
6. The limits are declared and constrain interpretation.
