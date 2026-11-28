# Temporal behavior archetypes of electricity consumption in the Brazilian captive market: a reproducible framework for clustering and model selection

**Ronald Alvarez · Yennzy Barrera**

IND2622 — Ciência de Dados para Processos de Negócio, PUC-Rio

*Draft for SBPO / ENEGEP — target length ≤ 15 pages*

---

## Summary

The Brazilian regulated captive market lost 12,8 % of its monthly consumption
between 2021 and the last twelve observed months, while the free market grew
33,3 % and distributed generation increased 8,7-fold. This paper asks which
temporal behavior archetypes exist within that market and how they translate into
decisions for distribution utilities. The unit of analysis is the
`distribuidora × clase de consumo` segment, observed as a 68-month monthly series
(2021-01 to 2026-08) built from ANEEL's open SAMP data. We design a factorial
experiment of 504 runs (18 representation and scaling pipelines × 4 algorithms ×
k = 2…8), tracked in MLflow, with metrics computed both in each pipeline's own
space and in a common 68-dimensional reference space, and with stability measured
by 80/20 subsampling. The selected model —full series, winsorization and row-wise
standardization, KMeans, k = 3— reaches silhouette 0,2635, ARI stability 0,883
over 100 repetitions, and three interpretable archetypes: sustained contraction
(366 segments, 39,7 % of consumption), stable base (187; 44,7 %), and accelerated
growth (147; 15,6 %). Association with consumption class is strong (Cramér's V =
0,568), but own structure survives after removing the class mean effect (V =
0,195; ARI = 0,333). Contraction is consistent with migration to the free market
and self-generation, not with a measurement error. The contribution is
methodological and applied: a reproducible framework for comparing
representations and a captive-market exposure view by utility.

**Keywords:** time-series clustering; electricity market; open data; design of
experiments; ANEEL.

## Abstract

The Brazilian regulated captive electricity market lost 12.8 % of its monthly
consumption between 2021 and the last twelve observed months, while the free
market grew 33.3 % and distributed generation increased 8.7-fold. This paper
asks which temporal behaviour archetypes exist within that market and how they
translate into decisions for distribution utilities. The unit of analysis is the
`utility × consumption class` segment, observed as a 68-month series (2021-01 to
2026-08) built from ANEEL's open SAMP data. We design a factorial experiment of
504 runs (18 representation/scaling pipelines × 4 algorithms × k = 2…8),
tracked in MLflow, with metrics computed both in each pipeline's own space and in
a common 68-dimensional reference space, plus stability measured by 80/20
subsampling. The selected model —full series, row-wise winsorised z-score,
KMeans, k = 3— reaches silhouette 0.2635, ARI stability 0.883 over 100
repetitions, and three interpretable archetypes: sustained contraction (366
segments, 39.7 % of consumption), stable base (187; 44.7 %) and accelerated
growth (147; 15.6 %). Association with consumption class is strong (Cramér's
V = 0.568) but own structure survives after removing the class mean effect
(V = 0.195; ARI = 0.333). Contraction is consistent with migration to the free
market and self-generation, not with a measurement error. The contribution is
methodological and applied: a reproducible framework for comparing
representations and a captive-market exposure view by utility.

**Keywords:** time-series clustering; electricity market; open data; design of
experiments; ANEEL.

---

## 1. Introduction

The Brazilian electricity sector is organized into two contracting environments:
the regulated contracting environment (ACR), where the consumer remains *cativo*
to their utility, and the free contracting environment (ACL), where they can
negotiate directly with generators and retailers. Since 2021, the expansion of
the ACL and of distributed generation (GD) has changed the composition of the
market billed by utilities. The relevant management question is not only how much
the cativo falls in aggregate, but **which segments fall, which remain stable,
and which grow**, and with what intensity.

The *load profiling* literature addresses shape questions for individual
customers using hourly or daily curves (Chicco, 2012; Haben et al., 2016). The
time-series clustering literature provides the framework for representation,
distance, and validation (Liao, 2005; Aghabozorgi et al., 2015), but it is rarely
applied to aggregated market segments over a multi-year horizon. ANEEL's open
data makes this exercise possible: the Sistema de Acompanhamento do Mercado de
Energia Elétrica (SAMP) publishes monthly market data by utility, consumption
class, market type, and detail.

This paper asks:

> Which temporal behavior archetypes can be identified empirically in the
> Brazilian captive market, independently of consumption scale, and what do they
> imply for utility management?

Answering it requires three decisions that the literature treats separately and
that are integrated here: (i) define an auditable unit of analysis; (ii)
systematically compare representations and algorithms instead of choosing one;
and (iii) verify that the partition is neither a reflection of consumption class
nor a normalization artifact.

The contributions are:

1. **Empirical.** Evidence of three stable archetypes in the Brazilian captive
   market and of widespread contraction consistent with migration to the free
   market and GD.
2. **Methodological.** A factorial design of 504 runs with evaluation in a common
   space, stability by resampling, and an explicit multicriteria ranking.
3. **Applied.** A decision matrix and a captive-market exposure view by utility
   that translates archetypes into management priorities.
4. **Reproducibility.** Pipeline, notebooks, experiment tracking, and regenerable
   figures and tables with a fixed seed.

The rest of the paper is organized as follows: Section 2 discusses related work;
Section 3 describes the data and unit of analysis; Section 4 presents the
experimental design and metrics; Section 5 reports results; Section 6 discusses
implications; Section 7 declares threats to validity; Section 8 concludes.

---

## 2. Related work

**Load curve clustering.** Chicco (2012) shows that normalization and the
distance measure weigh as much as the algorithm in the quality of clustering
electricity profiles. Chicco et al. (2006) compare customer classification
techniques and conclude that appropriate representations produce similar
partitions with different algorithms. Rhodes et al. (2014) and Haben et al.
(2016) apply clustering to residential profiles and discuss sensitivity to
normalization and cluster stability. That literature works with individual
customers and hourly curves; here the unit is a market aggregate with monthly
granularity.

**Time-series clustering.** Liao (2005) and Aghabozorgi et al. (2015)
systematize representation, distance, prototype, and validation. Paparrizos and
Gravano (2015) propose *k-Shape* for aligning series; in this problem the series
are aligned by calendar month and normalized, so the arbitrary offset that
motivates dynamic time warping does not arise. Teeraratkul et al. (2017)
reinforce that normalized shape is a valid and predictive representation.

**Selection and stability.** Ben-David et al. (2006) warn that stability alone
does not identify the correct number of groups; Hennig (2007) and von Luxburg
(2010) provide evaluation frameworks based on resampling; Milligan and Cooper
(1985) show that no criterion dominates in all scenarios. Hence this work
combines silhouette, Davies–Bouldin, Calinski–Harabasz, balance, and stability in
a multicriteria score rather than optimizing a single metric.

**Forecasting and planning.** Hong and Fan (2016) show that forecast quality
depends on prior segmentation and pattern stability. This work does not build a
forecast: it builds the typology that a forecasting model or expansion plan can
use to avoid applying a single assumption to the entire market.

**Gap.** No work was found that uses Brazilian regulatory open data at the
`distribuidora × clase` segment level, covers 68 months, systematically compares
representations and algorithms, assesses stability and association with class,
and translates the result into exposure by utility. Together, these constitute
the contribution.

---

## 3. Data and unit of analysis

### 3.1 Source

The six annual SAMP files (2021 to 2026) are used, with 6.671.150 rows and 18
columns. Each raw row describes a market record by utility, class, market type,
detail, and month. The analyzed window is 2021-01 to 2026-08 (68 months); 2026-09
is excluded because the data cutoff leaves that month partial (2,4 TWh versus ~20
TWh for a complete month).

### 3.2 The `VlrMercado` problem

`VlrMercado` is a generic column: its unit depends on `DscDetalheMercado`. It may
contain R$, kWh, kW, percentages, or counts. Summing it without separating the
detail mixes physical units and produces invalid results. This work uses
exclusively `Energia TUSD (kWh)`; `Energia TE (kWh)` contains the same kWh and
summing both would double-count consumption. Consumer counts are used only as a
size descriptor, never as consumption.

### 3.3 Unit of analysis

The unit is the **market segment**:

$$
u = (\text{SigAgenteDistribuidora},\ \text{DscClasseConsumoMercado}),
\qquad
X_u = [y_{u,2021\text{-}01}, \dots, y_{u,2026\text{-}08}] \in \mathbb{R}^{68}
$$

It is not an individual consumer: ANEEL does not publish microdata by meter. It
is the monthly aggregate that the regulator does publish and on which tariff,
planning, and monitoring decisions are made. Table 1 summarizes the row funnel.

**Table 1.** From raw data to the analysis matrix.

| Stage | Result |
|---|---:|
| Raw rows (6 CSVs) | 6.671.150 |
| `Regular` + `CATIVO` rows | 2.116.425 |
| `Energia TUSD (kWh)` rows | 302.717 |
| Panel cells (unit × month) | 55.140 |
| Potential units | 833 |
| Units with analyzable classes | 734 |
| **Included units** | **700** |
| Utilities | 101 |
| Included consumption | 1.587,2 TWh |
| Coverage of filtered consumption | 99,4 % |

Seven served-market classes are retained (Residencial, Comercial, Industrial,
Rural, Poder público, Iluminação pública, and Serviço público), unifying the
typographic variant `Serviço Público`. `No se aplica` (administrative aggregates)
and `Consumo propio` (not a served market) are excluded. Coverage ≥ 95 % and
internal gaps ≤ 2 months are required; 34 units are left out (10,2 TWh, 0,6 % of
filtered consumption). Only small internal gaps are linearly interpolated; a unit
with more than two consecutive missing months is excluded, not invented.

**Normalization caution.** `Número de consumidores` (CATIVO) and
`Número de Consumidores` (other markets) differ in capitalization and represent
different universes; they are not lowercased because doing so would mix
populations.

---

## 4. Methodology

### 4.1 Framework

We adopt the *Lean Data Science Research Life Cycle* (Shcherbakov et al., 2014).
The inner cycle —design of experiments, tracking, and selection— is the
methodological core: an algorithm is not chosen for convenience; a factorial
experiment is designed and selection is made with an explicit criterion.

### 4.2 Representations and scaling

Five representation families are compared (Table 2). The main normalization is
row-wise,

$$
z_{u,t} = \frac{\tilde{y}_{u,t} - \bar{y}_u}{s_u},
$$

where $\tilde{y}$ applies winsorization to the extreme 1 % of each series. This
removes the consumption level: two segments with the same shape but three orders
of magnitude apart become comparable. We also test `log_z_fila`, `minmax_fila`,
`z_columna`, and robust variants. Not all combinations are valid: applying a
row-wise z-score to heterogeneous descriptors would destroy their information,
so the design uses **18 valid pipelines**, not all possible combinations.

**Table 2.** Compared representations.

| Representation | Dimension | Captures | Limitation |
|---|---:|---|---|
| `serie68` | 68 | full shape, trend, seasonality, shocks | high dimensionality |
| `estacional12` | 12 | average seasonal pattern | loses evolution |
| `descriptores` | 19 | interpretable summary | loses temporal detail |
| `pca2/pca3_serie` | 2–3 | compressed shape | loses unexplained variance |
| `pca2/pca3_estacional` | 2–3 | compressed seasonality | loses trend |

The 19 descriptors include trend (slope and R²), 12-month growth, mean and
standard deviation of year-over-year variations, maximum drawdown, coefficient
of variation, p90–p10 range, relative IQR, proportion of months below the 80th
percentile and above the 120th percentile, autocorrelations, seasonal amplitude
and strength, and circular encoding of the peak and trough.

### 4.3 Design of experiments

**Table 3.** Design factors.

| Factor | Levels | Justification |
|---|---|---|
| Representation × scaling | 18 pipelines | full shape, summary, and compression |
| Algorithm | KMeans, Ward, Average, Complete | partitional vs hierarchical; different linkages |
| Number of clusters | k = 2…8 | reasonable range for actionable segmentation |

Total: 18 × 4 × 7 = **504 runs**, executed in 3,1 min and tracked in MLflow with
parameters, metrics, and tags. A nine-run design cannot separate the effects of
representation, scaling, algorithm, and k; with 504, each factor is evaluated
with the others controlled and interactions are detected —for example, PCA
competes well with KMeans and loses to Average—. We do not claim a factorial of
all imaginable levels: it is a full factorial over the defensible pipeline space.

### 4.4 Metrics and comparison in a common space

A classic problem is that silhouette in two dimensions (PCA) tends to be higher
than in 68 dimensions not because the partition is better, but because the
geometry is simpler. Therefore each partition is evaluated in:

1. the pipeline's **own space**, and
2. a **common reference space**: the row-standardized 68-month series, identical
   for all 504 runs,
3. plus an additional control in 10-component PCA.

We report silhouette, Davies–Bouldin, Calinski–Harabasz, inertia (KMeans only),
balance $n_{\min}/n_{\max}$, number of singletons, and stability.

### 4.5 Stability

For each run, the 700 units are shuffled with a fixed seed, the model is trained
on 80 %, the held-out units are assigned to the nearest centroid, and the
Adjusted Rand Index (Hubert and Arabie, 1985) is computed against the full
partition. This is repeated 10 times on the grid and 100 times for the final
model. This answers a question that silhouette does not: *does the partition
survive if 20 % of the data change?*

### 4.6 Selection

Before scoring, we discard solutions with k < 3 or k > 6, minimum cluster < 3 %
of units, singletons, or common-space silhouette < 0,10. This leaves 68
candidates. The score is

$$
\text{score} = 0{,}35\,s_{sil} + 0{,}25\,s_{est} + 0{,}15\,s_{DB}
+ 0{,}10\,s_{CH} + 0{,}10\,s_{bal} + 0{,}05\,s_{pars},
$$

where each $s$ is a percentile rank (1 = best) and
$s_{pars} = 1 - (k-3)/3$. The weights are not optimal: they are an explicit
declaration of preferences —35 % separation, 25 % stability, 15 %
Davies–Bouldin, 10 % Calinski, 10 % balance, 5 % parsimony— that any reviewer can
modify and recompute.

### 4.7 Statistical validation

Kruskal–Wallis is applied per descriptor (it does not assume normality) with
Benjamini–Hochberg FDR correction and effect size
$\varepsilon^2 = [H-(k-1)]/(N-k)$. To verify that the archetypes are not just
consumption class, Cramér's V is computed, each unit's class centroid is
subtracted and the units are re-clustered, and the ARI between the original and
adjusted partitions is measured.

---

## 5. Results

### 5.1 Design of experiments

Table 4 shows the top 5 of the ranking. The first three positions are the same
representation (`serie68`) with different normalizations. PCA is close in
common-space silhouette but loses stability and offers no interpretability.
Hierarchical algorithms perform worse in mean stability (Ward 0,557; Average
0,672; Complete 0,521) compared with KMeans (0,845).

**Table 4.** Top 5 of the 504-run ranking (common-space metrics).

| run_key | k | Silhouette | Davies–Bouldin | Stability | Balance | Score |
|---|---:|---:|---:|---:|---:|---:|
| `serie68\|winsor_z_fila\|kmeans\|k3` | 3 | 0,2553 | 1,876 | 0,928 | 0,402 | **0,902** |
| `serie68\|z_fila\|kmeans\|k3` | 3 | 0,2548 | 1,896 | 0,911 | 0,425 | 0,894 |
| `serie68\|log_z_fila\|kmeans\|k3` | 3 | 0,2519 | 1,891 | 0,935 | 0,423 | 0,889 |
| `pca2_serie\|none\|kmeans\|k3` | 3 | 0,2548 | 1,918 | 0,897 | 0,439 | 0,878 |
| `pca3_serie\|none\|kmeans\|k3` | 3 | 0,2548 | 1,932 | 0,900 | 0,442 | 0,868 |

The maximum silhouette on the grid is 0,312 with k = 2, but it is discarded: with
two groups only "high vs low" is distinguished, not contraction, stability, and
growth, and the score penalizes k < 3 by design. **We did not choose the maximum
of a metric; we chose the best documented trade-off.** This is a central
methodological point: maximum silhouette is not the answer when the goal is to
decide.

### 5.2 Final model

`serie68 | winsor_z_fila | kmeans | k = 3`.

**Table 5.** Metrics of the selected model.

| Metric | Value |
|---|---:|
| Silhouette (own space) | 0,2635 |
| Silhouette (common space) | 0,2553 |
| Davies–Bouldin (common) | 1,876 |
| Calinski–Harabasz (common) | 230,8 |
| Inertia | 26.027,4 |
| Stability (10 rep.) | 0,928 |
| Stability (100 rep.) | **0,883** (sd 0,113) |
| Seed stability | 0,967 |
| Balance | 0,402 |
| Minimum cluster | 21 % |

### 5.3 Archetypes

**Table 6.** Profile of the three archetypes.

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
| Seasonal strength | 0,178 | 0,445 | 0,311 |
| Annual autocorrelation | 0,615 | 0,685 | 0,504 |
| Consumers (avg.) | 12,2 M | 58,4 M | 15,8 M |

**Contracción sostenida** (366 units, 39,7 % of consumption). Trend −1,12
%/month and a 43 % drop over the last twelve months; 100 % of its units have a
negative trend. It is the most numerous group but not the one with the highest
consumption: these are small and medium segments, with a higher CV (0,329), that
is, a noisy and seasonal decline. Composition: Industrial 91, Rural 79, Comercial
77, Serviço público 63, Iluminação pública 44.

**Base estable** (187 units, 44,7 % of consumption). Trend +0,38 %/month, growth
+27,7 %, and high annual persistence (0,685). Lowest CV (0,190): predictable
behavior. Composition: Residencial 81, Poder público 57, Comercial 20. It
concentrates 58,4 million consumers: the bulk of the residential base. It does
not mean "without risk": several large utilities have this group as dominant and
still show a negative weighted trend.

**Crecimiento acelerado** (147 units, 15,6 % of consumption). Trend +0,42
%/month and growth +38,4 %, with high volatility (standard deviation of YoY
variations 0,495). Composition: Iluminação pública 56, Poder público 36, Serviço
público 21. It is dominated by EQUATORIAL GO (17,8 %), ENEL CE (15,5 %), and
EQUATORIAL PA (12,7 %). Growth is concentrated in public consumption, not in
industry or residential.

**Table 7.** Composition by consumption class.

| Class | Contracción | Base estable | Crecimiento |
|---|---:|---:|---:|
| Comercial | 77 | 20 | 4 |
| Iluminação pública | 44 | 0 | 56 |
| Industrial | 91 | 0 | 6 |
| Poder público | 8 | 57 | 36 |
| Residencial | 4 | 81 | 16 |
| Rural | 79 | 14 | 8 |
| Serviço público | 63 | 15 | 21 |

The association is strong (V = 0,568) but not perfect: there are four residential
units in contraction and six industrial units in growth.

### 5.4 Statistical validation

All 19 descriptors survive FDR (Table 8). The largest effect sizes correspond to
trend (0,721), 12-month growth (0,714), mean of YoY variations (0,621), and
drawdown (0,287). The separation is by **trajectory**, not by seasonality or
noise.

**Table 8.** Kruskal–Wallis by descriptor (excerpt).

| Descriptor | H | p | ε² | FDR q |
|---|---:|---:|---:|---:|
| `tendencia_pct_mes` | 504,8 | 2,4e-110 | **0,721** | 4,6e-109 |
| `crecimiento_12m` | 499,3 | 3,8e-109 | **0,714** | 3,6e-108 |
| `yoy_media` | 434,6 | 4,2e-95 | 0,621 | 2,6e-94 |
| `drawdown_max` | 202,3 | 1,2e-44 | 0,287 | 5,5e-44 |
| `fuerza_estacionalidad` | 175,4 | 8,0e-39 | 0,249 | 3,0e-38 |
| `ac1` | 147,6 | 9,0e-33 | 0,209 | 2,8e-32 |

**Just the class?** Cramér's V = 0,568 (p = 2,9e-89) indicates a strong
association. After subtracting each class centroid and re-clustering, V drops to
0,195 (p = 3,7e-07) and the ARI between partitions is 0,333. The class explains a
relevant part, but the archetype retains own structure. It is reported as a
limitation, not hidden.

**Stability.** Mean ARI 0,883 with 100 subsamples (sd 0,113). The distribution
has no catastrophic tails: even the worst subsamples retain a recognizable
structure. Seed stability is 0,967.

**Independent verification.** The same model exported and rebuilt in Orange 3
reproduces the partition exactly (ARI = 1,0; sizes 366/187/147; silhouette
0,2635). This replica validates the export and the configuration, not a different
algorithm —Orange uses the same KMeans from scikit-learn—. An alternative with
descriptors produces ARI = 0,036 and a cluster of 6 units, consistent with that
representation having been excluded from the grid due to minimum size and
balance. The verification confirms that the result does not depend on manual
configuration of the environment.

### 5.5 Market context

**Table 9.** Regular market and GD: 2021 versus the last 12 months.

| Series | 2021 (GWh/month) | Last 12 m (GWh/month) | Change |
|---|---:|---:|---:|
| **Regular CATIVO** | 24.677 | 21.521 | **−12,8 %** |
| Regular LIVRE | 12.588 | 16.779 | +33,3 % |
| GD energía inyectada | 972 | 8.429 | +767,3 % |
| GD energía consumida | 1.057 | 5.980 | +465,6 % |
| Regular SUPRIMENTO | 340 | 218 | −35,9 % |
| Regular DISTRIBUIÇÃO | 413 | 480 | +16,3 % |

The decline of the cativo is not an artifact: it coincides with the growth of the
free market and GD. The captive market loses share to self-generation and
free-contract alternatives. The panel measures **billed consumption in the
cativo**, not total physical consumption or self-consumption; a segment that
migrates to the libre "falls" in the cativo even though it keeps consuming. Hence
we speak of **captive-market exposure**, not a drop in physical consumption.

### 5.6 Exposure by utility

**Table 10.** Exposure of the five largest utilities.

| Utility | Consumption (TWh) | % in contraction | Weighted trend | Dominant cluster |
|---|---:|---:|---:|---|
| ELETROPAULO | 156,0 | 34,1 % | −0,06 %/month | Base estable |
| CEMIG-D | 123,0 | 42,1 % | −0,36 % | Base estable |
| CPFL-PAULISTA | 103,4 | 39,5 % | −0,37 % | Base estable |
| COPEL-DIS | 98,8 | 48,2 % | −0,45 % | Base estable |
| COELBA | 87,5 | 29,8 % | −0,23 % | Base estable |

Of the 101 utilities, 49 have Base estable as the dominant cluster, 36
contracción, and 16 crecimiento. The largest have Base estable as dominant, but
between 30 % and 48 % of their consumption is in the contraction group. We report
**two views**: unit count —how widespread the phenomenon is— and weighted
consumption —how much it weighs economically—. Reading only by count
underestimates risk; reading only by consumption hides that contraction affects
the majority of segments.

---

## 6. Discussion

### 6.1 Business interpretation

The result is not "the cativo is falling". It is more specific: **most segments
fall, but consumption is concentrated in stable segments**. That asymmetry is
what enables decision-making. Table 11 translates each archetype into a signal,
priority, action, and monitoring indicator.

**Table 11.** Decision matrix by archetype.

| Archetype | Signal | Priority | Action | Indicator |
|---|---|---|---|---|
| Contracción sostenida | −1,12 %/month; −43 % in 12 m | High | Review price/contract and risk of migration to the free market; prioritize retention in large segments | Δ quarterly consumption; share cativo vs libre |
| Base estable | trend ~0; high persistence | Medium | Maintain and monitor regime changes | alert if absolute trend > 0,5 %/month |
| Crecimiento acelerado | +38 % in 12 m; public lighting/public authorities | Medium-high | Secure capacity and coverage; review projections | forecast error; % growth |

The unit enables five concrete uses: captive-market retention (identify
contracting segments and their weight), tariff review (compare utilities with a
similar archetype mix), network planning (separate accelerated growth from stable
base), demand projection (apply a trend assumption per archetype, not a global
one), and regulatory monitoring (alert regime changes by segment). It is not a
customer to be marketed to: it is a segment to which a monitoring policy and
priority are assigned.

### 6.2 Why the experimental design matters

The ranking shows that representation matters more than the algorithm: the top
five positions share `serie68`, and KMeans dominates hierarchical methods in
stability. Had a single combination been chosen —as in a nine-run design— this
could not be asserted. The common space also avoids the illusion that PCA
"separates better" because its silhouette in two dimensions is higher (0,476
versus 0,264 in the own space): evaluated in 68 dimensions, PCA drops to 0,255
and loses stability. The extreme case is
`descriptores | robust_columna | average | k = 2`: silhouette 0,980 in its own
space and 0,027 in the common space. Without this correction we would have chosen
a geometry artifact, not a finding.

### 6.3 Positioning relative to the literature

Relative to classical *load profiling*, this work changes the unit —from customer
to market segment— and the horizon —from hours to 68 months—. Relative to
time-series clustering, it does not propose a new algorithm but a **reproducible
selection framework** with representation comparison, a common space, and
stability. Relative to the Brazilian regulatory literature, which typically
analyzes by subsystem, state, or agent, it contributes a behavior-based
segmentation across geography. The typology does not replace forecasting: it
feeds it with differentiated assumptions.

---

## 7. Threats to validity and limitations

**Table 12.** Threats and mitigations.

| Threat | Mitigation | Remaining limitation |
|---|---|---|
| Poorly defined unit | formal definition + 700 auditable units | no consumer microdata |
| Scale dominates | row-wise normalization + common space | shape does not capture level |
| Overfitting to the algorithm | 4 algorithms × 7 k × 18 pipelines | not all algorithms are tested |
| Instability | 80/20 subsampling with 100 repetitions | not forward-in-time validation |
| Disguised class | Cramér's V + ARI after removing class effect | residual association 0,195 |
| Partial data | exclusion of 2026-09 and coverage ≥ 95 % | 34 units excluded (0,6 %) |
| Causal interpretation | we speak of "consistent with migration" | no free-market contract data |

Three limitations deserve emphasis. First, consumption class explains part of
the structure: the archetypes describe trajectory, they do not replace class.
Second, the cativo measures billed consumption; migration to the libre and GD
explain the aggregate decline, but the panel does not allow causal attribution at
the segment level. Third, stability is measured by resampling units, not months:
forward-in-time validation —training on 2021-2024 and evaluating label persistence
in 2025-2026— is the natural next step, along with a predictive migration model
and validation with ANEEL and utility specialists.

---

## 8. Conclusions

The Brazilian captive market can be segmented into three stable and actionable
archetypes, independently of consumption scale. Contracción sostenida concentrates
the majority of segments (52,3 %) but not the majority of consumption (39,7 %);
Base estable concentrates consumption (44,7 %) in few large, persistent units;
Crecimiento acelerado is a minority and is dominated by public consumption.
Contraction coincides with migration to the free market and GD expansion, and is
robust to resampling (ARI 0,883), significant in descriptors (FDR), and distinct
from consumption class (adjusted V 0,195; ARI 0,333).

The main contribution is not a number of clusters, but a **reproducible framework
for decision-making**: an explicit unit of analysis, 504 tracked runs,
common-space metrics, stability by resampling, a multicriteria ranking, and
translation into exposure by utility. This framework is transferable to other
regulated markets and other time horizons. The decisions it enables —retention,
tariff review, planning, and projection— require validation with business
specialists; the project delivers the signal, the dashboard, and the traceability,
not the final policy.

---

## References

Aghabozorgi, S., Shirkhorshidi, A. S., & Teh, Y. W. (2015). Time-series
clustering – A decade review. *Information Systems*, 53, 16–38.

ANEEL. *Sistema de Acompanhamento do Mercado de Energia Elétrica (SAMP)*. Dados
abertos. https://dadosabertos.aneel.gov.br/

Ben-David, S., von Luxburg, U., & Pál, D. (2006). A sober look at clustering
stability. *Learning Theory (COLT)*.

Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate.
*Journal of the Royal Statistical Society B*, 57(1), 289–300.

Caliński, T., & Harabasz, J. (1974). A dendrite method for cluster analysis.
*Communications in Statistics*, 3(1), 1–27.

Chicco, G. (2012). Overview and performance assessment of the clustering methods
for electrical load pattern grouping. *Energy*, 42(1), 68–80.

Chicco, G., Napoli, R., & Piglione, F. (2006). Comparisons among clustering
techniques for electricity customer classification. *IEEE Transactions on Power
Systems*, 21(2), 933–940.

Davies, D. L., & Bouldin, D. W. (1979). A cluster separation measure. *IEEE
Transactions on Pattern Analysis and Machine Intelligence*, 1(2), 224–227.

Haben, S., Singleton, C., & Grindrod, P. (2016). Analysis and clustering of
residential customers energy behavioral demand using smart meter data. *IEEE
Transactions on Smart Grid*, 7(1), 136–144.

Hennig, C. (2007). Cluster-wise assessment of cluster stability. *Computational
Statistics & Data Analysis*, 52(1), 258–271.

Hong, T., & Fan, S. (2016). Probabilistic electric load forecasting: A tutorial
review. *International Journal of Forecasting*, 32(3), 914–938.

Hubert, L., & Arabie, P. (1985). Comparing partitions. *Journal of
Classification*, 2(1), 193–218.

Jain, A. K. (2010). Data clustering: 50 years beyond K-means. *Pattern
Recognition Letters*, 31(8), 651–666.

Liao, T. W. (2005). Clustering of time series data—a survey. *Pattern
Recognition*, 38(11), 1857–1874.

Milligan, G. W., & Cooper, M. C. (1985). An examination of procedures for
determining the number of clusters in a data set. *Psychometrika*, 50(2),
159–179.

Paparrizos, J., & Gravano, L. (2015). k-Shape: Efficient and accurate clustering
of time series. *ACM SIGMOD*, 1855–1870.

Rhodes, J. D., Cole, W. J., Upshaw, C. R., Edgar, T. F., & Webber, M. E. (2014).
Clustering analysis of residential electricity demand profiles. *Applied
Energy*, 135, 461–471.

Rousseeuw, P. J. (1987). Silhouettes: a graphical aid to the interpretation and
validation of cluster analysis. *Journal of Computational and Applied
Mathematics*, 20, 53–65.

Shcherbakov, M. et al. (2014). *Lean Data Science Research Life Cycle*.
Methodological reference for IND2622.

Steinley, D. (2006). K-means clustering: a half-century synthesis. *British
Journal of Mathematical and Statistical Psychology*, 59(1), 1–34.

Teeraratkul, T., O'Neill, D., & Lall, S. (2017). Shape-based approach to
household electric load curve clustering and prediction. *IEEE Transactions on
Smart Grid*, 9(5), 5196–5206.

von Luxburg, U. (2010). Clustering stability: An overview. *Foundations and
Trends in Machine Learning*, 2(3), 235–274.

---

## Manuscript preparation note

This draft is written in Spanish and uses Markdown tables and equations to
facilitate review. For submission to SBPO or ENEGEP:

1. **Language.** ENEGEP accepts Portuguese, Spanish, and English; SBPO accepts
   Portuguese and English. If the target is SBPO, translate the body into
   Portuguese or English and keep the abstract in the other language.
2. **Format.** Apply the official template (A4, margins, and fonts specified in
   the call) and check the page limit of the current edition.
3. **Figures.** Insert at minimum: `03_doe_calidad_estabilidad.png` (504 runs),
   `05_curva_k.png` (elbow and silhouette), `07_pca_scatter.png` (PC1 vs PC2),
   `08_centroides.png` (trajectories), `10_composicion_clases.png`, and
   `13_mercado_cativo_livre_gd.png`. Export at 300 dpi.
4. **Tables.** Tables 4, 6, 9, and 10 are essential; the others can move to
   supplementary material if the page limit is tight.
5. **Data and code.** Include the repository URL or a reproducibility appendix
   with the four pipeline commands and seed 42.
6. **Data citation.** Cite ANEEL/SAMP with the extraction date and the 2021-01 to
   2026-08 window, noting the exclusion of 2026-09 as a partial month.

**Estimated length of the current body:** 13–14 pages in single-column format
with the six indicated figures and Tables 4, 6, 9, and 10.
