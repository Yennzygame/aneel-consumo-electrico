# Related work and positioning

This document summarizes the relevant literature streams, what each contributes,
and where this project fits. It is not intended as an exhaustive review: it aims
to justify the methodological decisions and delimit the research gap.

---

## 1. Load curve clustering

The classical *load profiling* literature groups demand curves for tariffs,
forecasting, and customer segmentation.

- **Chicco (2012)** reviews and compares methods for clustering load curves,
  with emphasis on the choice of distance measure, normalization, and the number
  of groups. It is the most direct reference for justifying that **row-wise
  normalization and comparison across representations** are not a detail, but a
  central methodological decision.
- **Chicco, Napoli & Piglione (2006)** compare clustering techniques for
  electricity customer classification and show that different algorithms can
  produce similar partitions if the representation is appropriate. This
  supports the idea that **representation matters more than the algorithm**,
  which is exactly what appears in this project's DoE.
- **Rhodes et al. (2014)** cluster residential profiles and discuss sensitivity
  to normalization and to the time window. Their conclusion is consistent with
  ours: normalizing changes the object of analysis from "how much" to "how".
- **Haben, Singleton & Grindrod (2016)** use smart meter data to identify
  behavioral patterns and discuss cluster stability. They provide the validation
  framework adapted here with ARI and subsampling.

**Difference from this project.** That literature works with hourly or daily
curves of individual customers or a sample of households. Here the unit is an
**aggregated utility × class segment**, with monthly granularity and a 68-month
horizon. The problem is not "which customer resembles which", but "which market
segment behaves the same way over time".

---

## 2. Time-series clustering

- **Liao (2005)** and **Aghabozorgi, Shirkhorshidi & Teh (2015)** systematize
  time-series clustering: representation, distance measure, prototype, and
  validation. This project draws on that taxonomy to justify the five compared
  representations (full series, seasonal profile, descriptors, series PCA, and
  seasonal PCA).
- **Paparrizos & Gravano (2015)** propose *k-Shape*, which aligns series and uses
  a shape-based measure. Their criticism of Euclidean distance is valid, but
  here the series are aligned by calendar month and normalized; there is no
  arbitrary offset that would justify dynamic time warping. It is left as an
  extension.
- **Teeraratkul, O'Neill & Lall (2017)** use shape-based approaches for clustering
  and prediction of load curves. They reinforce the idea that normalized shape
  is a valid and predictive representation.

**Difference.** Most of these works optimize the representation for short-term
forecasting. Here the goal is **to describe market trajectories and support
decisions**, so descriptor interpretability and partition stability weigh as much
as the separation metric.

---

## 3. Stability and selection of clustering models

- **Ben-David, von Luxburg & Pál (2006)** warn that stability alone does not
  identify the correct number of clusters. Therefore this project **does not use
  stability as the sole criterion**: it combines it with silhouette,
  Davies–Bouldin, Calinski–Harabasz, and balance in a multicriteria score.
- **von Luxburg (2010)** and **Hennig (2007)** provide frameworks for assessing
  stability by resampling. The 80/20 scheme with ARI follows that line.
- **Milligan & Cooper (1985)** compare procedures for deciding the number of
  groups; their conclusion is that no criterion dominates in all scenarios. This
  justifies the multicriteria approach and the publication of the full ranking.
- **Steinley (2006)** and **Jain (2010)** summarize the strengths and limitations
  of KMeans: efficiency, sensitivity to initialization, and the need to fix `k`.
  Here this is mitigated with `n_init=10`, a fixed seed, and comparison with
  hierarchical methods.

**Positioning.** The project does not propose a new algorithm. It proposes a
**reproducible selection framework** for an applied problem, with a broad DoE and
traceability. This is a methodological, not algorithmic, contribution.

---

## 4. Demand forecasting and planning

- **Hong & Fan (2016)** review probabilistic load forecasting and show that
  forecast quality depends on prior segmentation and pattern stability. The
  archetypes of this project are a natural input to that step.
- The expansion planning literature typically uses models aggregated by region
  or subsystem. This work offers a segmentation **across geography**, based on
  behavior, that can feed differentiated scenarios.

**Difference.** No forecasting model is built. What is built is the **typology**
that a forecasting model or expansion plan can use to avoid applying a single
assumption to the entire market.

---

## 5. Brazilian electricity market and open data

- **ANEEL/SAMP** publishes monthly market data by utility, class, market type,
  and detail. It is an open, auditable source with national coverage.
- The market is divided between **ACR** (regulated contracting environment,
  "cativo") and **ACL** (free contracting environment). Consumer migration to the
  ACL and **distributed generation** (energy compensation) are structural
  phenomena of the 2021-2026 period.
- The Brazilian literature typically analyzes the market by subsystem, state, or
  agent, not by **utility × class segment with a focus on trajectory**.

**Gap.** No work was found that:

1. uses Brazilian regulatory open data at the utility × class segment level;
2. covers a complete multi-year horizon (68 months);
3. systematically compares representations and algorithms with a broad DoE;
4. assesses stability by resampling and association with class;
5. translates archetypes into exposure by utility and decisions.

Together, these constitute the project's contribution.

---

## 6. Positioning table

| Stream | Unit | Horizon | Focus | This project |
|---|---|---|---|---|
| Classical load profiling | customer / hourly curve | days–weeks | tariff, segmentation | aggregated segment, 68 months |
| Smart meter clustering | household | hours–days | behavior | aggregated regulated market |
| Time-series clustering | generic series | variable | algorithm | comparison of representations |
| Demand forecasting | region / system | months–years | accuracy | typology for scenarios |
| ANEEL regulation | agent / subsystem | annual | compliance | segment × class, trajectory |

---

## 7. Contributions

1. **Empirical:** evidence of three stable archetypes in the Brazilian captive
   market and of widespread contraction consistent with migration to the
   free market/GD.
2. **Methodological:** DoE of 504 runs with comparison in a common space,
   stability by subsampling, and documented multicriteria selection.
3. **Applied:** decision matrix and exposure dashboard by utility.
4. **Reproducibility:** pipeline, executed notebooks, MLflow, regenerable figures
   and tables.

---

## 8. References

- Aghabozorgi, S., Shirkhorshidi, A. S., & Teh, Y. W. (2015). Time-series
  clustering – A decade review. *Information Systems*, 53, 16–38.
- ANEEL. *Sistema de Acompanhamento do Mercado de Energia Elétrica (SAMP)*.
  Dados abertos. https://dadosabertos.aneel.gov.br/
- Ben-David, S., von Luxburg, U., & Pál, D. (2006). A sober look at clustering
  stability. *Learning Theory (COLT)*.
- Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate.
  *Journal of the Royal Statistical Society B*, 57(1), 289–300.
- Caliński, T., & Harabasz, J. (1974). A dendrite method for cluster analysis.
  *Communications in Statistics*, 3(1), 1–27.
- Chicco, G. (2012). Overview and performance assessment of the clustering methods
  for electrical load pattern grouping. *Energy*, 42(1), 68–80.
- Chicco, G., Napoli, R., & Piglione, F. (2006). Comparisons among clustering
  techniques for electricity customer classification. *IEEE Transactions on Power
  Systems*, 21(2), 933–940.
- Davies, D. L., & Bouldin, D. W. (1979). A cluster separation measure. *IEEE
  Transactions on Pattern Analysis and Machine Intelligence*, 1(2), 224–227.
- Haben, S., Singleton, C., & Grindrod, P. (2016). Analysis and clustering of
  residential customers energy behavioral demand using smart meter data. *IEEE
  Transactions on Smart Grid*, 7(1), 136–144.
- Hennig, C. (2007). Cluster-wise assessment of cluster stability. *Computational
  Statistics & Data Analysis*, 52(1), 258–271.
- Hong, T., & Fan, S. (2016). Probabilistic electric load forecasting: A tutorial
  review. *International Journal of Forecasting*, 32(3), 914–938.
- Hubert, L., & Arabie, P. (1985). Comparing partitions. *Journal of
  Classification*, 2(1), 193–218.
- Jain, A. K. (2010). Data clustering: 50 years beyond K-means. *Pattern
  Recognition Letters*, 31(8), 651–666.
- Liao, T. W. (2005). Clustering of time series data—a survey. *Pattern
  Recognition*, 38(11), 1857–1874.
- Milligan, G. W., & Cooper, M. C. (1985). An examination of procedures for
  determining the number of clusters in a data set. *Psychometrika*, 50(2),
  159–179.
- Paparrizos, J., & Gravano, L. (2015). k-Shape: Efficient and accurate clustering
  of time series. *ACM SIGMOD*, 1855–1870.
- Rhodes, J. D., Cole, W. J., Upshaw, C. R., Edgar, T. F., & Webber, M. E. (2014).
  Clustering analysis of residential electricity demand profiles. *Applied
  Energy*, 135, 461–471.
- Rousseeuw, P. J. (1987). Silhouettes: a graphical aid to the interpretation and
  validation of cluster analysis. *Journal of Computational and Applied
  Mathematics*, 20, 53–65.
- Shcherbakov, M. et al. (2014). Lean Data Science Research Life Cycle.
  Methodological reference cited in the IND2622 course material.
- Steinley, D. (2006). K-means clustering: a half-century synthesis. *British
  Journal of Mathematical and Statistical Psychology*, 59(1), 1–34.
- Teeraratkul, T., O'Neill, D., & Lall, S. (2017). Shape-based approach to
  household electric load curve clustering and prediction. *IEEE Transactions on
  Smart Grid*, 9(5), 5196–5206.
- von Luxburg, U. (2010). Clustering stability: An overview. *Foundations and
  Trends in Machine Learning*, 2(3), 235–274.
