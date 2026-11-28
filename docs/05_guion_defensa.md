# Defense script — 12 minutes

**Project:** archetypes of electricity consumption in the captive market (ANEEL/SAMP)
**Course:** IND2622 · Prof. Dra. Fernanda Baião

Golden rule: each minute answers a question. If time runs short, details are
sacrificed — never the unit of analysis or the DoE.

---

## 0:00–0:40 · Opening

> "Good morning. This project clusters the monthly electricity consumption of the
> Brazilian captive market into behavioral archetypes, independent of segment
> size. The unit of analysis is the utility × consumption class segment, not the
> individual consumer. The result is three stable archetypes that support
> prioritizing retention, tariff review, and planning. The entire analysis is
> reproducible and tracked."

**Slide 1:** title, authors, research question in one line.

---

## 0:40–2:00 · Problem and client

> "ANEEL and the utilities analyze the market by region or by state. This hides
> the fact that two concessions in the same state can have opposing dynamics.
> The question is: what temporal archetypes exist, regardless of scale? The
> client is ANEEL and the strategy departments of the utilities. The concrete
> decision is where to prioritize retention, how to compare concessions in
> tariff reviews, and which demand assumption to use in planning."

**Slide 2:** problem, client, decision, question.

Do not go into algorithms yet.

---

## 2:00–3:30 · Unit of analysis (the most important slide)

> "Each row is a segment: a utility and a consumption class. For example,
> LIGHT | Industrial. It is not a consumer because ANEEL does not publish
> microdata. Each column is a month; the full row is the 68-month series. The
> value is billed consumption in the captive market, in MWh.
>
> The unit is clusterable because each row describes the same type of object:
> a market segment with a time series. And it is actionable because tariff,
> retention, and planning decisions are made at exactly that level. We are not
> clustering customers: we are clustering segments."

**Slide 3:** diagram of one row → series → 700 rows; funnel 6,67 M → 700.

**If asked "why not a consumer?":** "Because open data does not exist at that
level; the minimum published is utility × class. Inventing a consumer would
falsify the unit."

---

## 3:30–5:00 · Data and quality

> "Six CSVs, 6,67 million rows, 18 columns, 2021 to 2026. The most important
> quality finding: `VlrMercado` is not a single variable. Its unit depends on
> the detail: reais, kWh, kW, percentages, and counts. Previous work summed
> everything; that produced a unitless number and a silhouette of 0,89 that was
> an artifact. Here we use only Energia TUSD in kWh, which is consumption.
> Energia TE is the same kWh and adding it would double-count.
>
> After filtering for Regular market and CATIVO, we aggregate by segment and
> month. We require 95 % coverage. This leaves 700 segments, 101 utilities,
> 99,4 % of consumption. We exclude 2026-09 because the data cutoff leaves it
> partial."

**Slide 4:** table of `VlrMercado` units, funnel, coverage.

**Numbers to know by heart:** 6.671.150 rows · 700 units · 68 months · 99,4 %.

---

## 5:00–7:00 · Design of experiments

> "The criticism of the nine scenarios was correct. We designed a factorial
> with 504 runs: 18 representation and scaling pipelines, by 4 algorithms, by k
> from 2 to 8. The representations are full 68-month series, 12-month seasonal
> profile, 19 descriptors, and PCA. The algorithms are KMeans, Ward, Average,
> and Complete.
>
> To compare fairly, each partition is evaluated in its own space and in a
> common reference space of 68 months. If we measured only in 2 dimensions, PCA
> would win by geometry, not by quality. We also measured stability: we
> retrained on 80 % of the data and measured agreement with ARI.
>
> Selection is not the maximum silhouette. It is a multicriteria score: 35 %
> separation, 25 % stability, 15 % Davies–Bouldin, 10 % Calinski, 10 % balance,
> and 5 % parsimony. We discarded k=2 because it cannot distinguish contraction
> from stability and growth."

**Slide 5:** matrix 18 × 4 × 7 = 504; metrics; selection criterion.

**If asked "why didn't you test more algorithms?":** "We tested the two families
relevant to this problem, partitional and hierarchical, with four linkage
criteria. Adding DBSCAN or Gaussian mixtures is future work; it would not change
the conclusion about representation."

---

## 7:00–9:30 · Results

> "The final model is 68-month series, winsorized and row-standardized, KMeans
> with k=3. Silhouette 0,26, stability 0,883 with 100 subsamples.
>
> Three archetypes. Contracción sostenida: 366 segments, 39,7 % of consumption,
> trend of minus 1,1 % per month, a 43 % drop over 12 months. Base estable: 187
> segments, 44,7 % of consumption, near-zero trend, high persistence. Crecimiento
> acelerado: 147 segments, 15,6 %, 38 % growth, public lighting and public
> authorities.
>
> The separation is by trajectory: the trend, growth, and drawdown descriptors
> have the largest effect sizes, and all survive FDR correction.
>
> Is it just the consumption class? Cramér's V 0,57, but removing the class mean
> effect lowers it to 0,195 and the ARI between partitions is 0,333. There is own
> structure, and we declare it as a limitation.
>
> Is the contraction real? The cativo falls 12,8 %, the libre grows 33 %, and GD
> increases 8,7-fold. This is consistent with migration, not a data error."

**Slide 6:** centroids of the three archetypes.
**Slide 7:** archetype table + composition by class.
**Slide 8:** captive/free/GD market.

Do not read the table: point to the shape of the curves.

---

## 9:30–11:00 · Decision and exposure

> "The result translates into a decision matrix. Contracción: high priority,
> review price and contract, risk of migration to the free market. Base estable:
> maintain and monitor regime changes. Crecimiento: secure capacity and review
> projections.
>
> At the utility level, 36 have contraction as their dominant group. The five
> largest have between 30 and 48 % of their consumption in contraction. That is
> the dashboard an analyst uses: not 'there are three groups', but 'this utility
> has this percentage of its cativo at risk, in these classes'."

**Slide 9:** decision matrix.
**Slide 10:** table/heatmap of exposure by utility.

---

## 11:00–12:00 · Limitations and closing

> "Three limitations. First, we measure billed consumption in the cativo, not
> physical consumption: a drop may be migration to the libre. Second, the class
> explains part of the structure. Third, validation is by resampling units;
> forward-in-time validation is missing, and that is the next step.
>
> What has been demonstrated is: the unit is clear and actionable, the
> experiment is broad and reproducible, the archetypes are stable and
> significant, and the interpretation is consistent with the market. Thank you."

**Slide 11:** limitations + future work.
**Slide 12:** "Thank you / questions".

---

## Difficult questions and short answers

| Question | Answer |
|---|---|
| "Why 700 and not 833?" | 99 are unserved classes; 34 do not reach 95 % coverage. 99,4 % of consumption remains. |
| "Why k=3 and not k=2, which has a better silhouette?" | k=2 only separates high/low; it does not distinguish contraction, stability, and growth. The score penalizes k<3 by design. |
| "Isn't the score arbitrary?" | The weights are a declared preference. The full ranking is published and can be recomputed with different weights. |
| "Why didn't you use all of 2021-2026 including September?" | September 2026 is partial due to the cutoff: 2,4 TWh vs ~20 TWh. Including it creates an artificial drop. |
| "Aren't the clusters just the class?" | V=0,57, but adjusting for class lowers it to 0,195 and ARI=0,333. There is residual structure; it is a limitation, not an identity. |
| "Why didn't you validate with future data?" | Declared limitation. The window ends at 2026-08; backtesting is future work. |
| "Is Orange part of the result?" | No. It is independent visual verification. The result is produced in Python and tracked in MLflow. The replica on the exported CSV gives ARI = 1,0; this validates the export, not a different algorithm. |
| "How do I know there is no information leakage?" | The clustering does not use the label or the class as a feature. The class is used only for subsequent validation. |
| "What if the price changes?" | The archetype describes consumption, not price. A price change may shift migration; that is why the decision is about monitoring, not prediction. |
| "What is the scientific contribution?" | A reproducible framework for clustering regulatory time series at the segment level, with a broad DoE, a common comparison space, and statistical validation. |

---

## Phrases not to say

- "The silhouette of 0,89 proves that the groups are perfect." → It was an
  artifact from summing incompatible units.
- "We chose k=3 because it was the best." → It was chosen by a multicriteria
  criterion; the best silhouette was k=2.
- "The clusters are independent of the class." → No: there is an association; it
  is declared.
- "This predicts demand." → No: it describes historical archetypes. Prediction
  is future work.
- "The data are about consumers." → They are segments aggregated by utility and
  class.

---

## Last-minute checklist

- [ ] `reports/tables/final_resumen.json` open in case an exact number is requested.
- [ ] `reports/figures/08_centroides.png` and `13_mercado...png` ready.
- [ ] Notebook 04 executed (do not open an empty one).
- [ ] `reports/html/04_resultados_y_decision.html` open as a fallback if Jupyter fails.
- [ ] `reports/tables/orange_verificacion.json` at hand (ARI = 1,0) in case Orange comes up.
- [ ] `mlflow ui` tested before the session.
- [ ] Have the table of 504 runs and the ranking at hand.
- [ ] Know by heart: 700 units, 68 months, 504 runs, 0,883 stability,
      −12,8 % cativo.
- [ ] Always close with the three limitations: billed cativo, partial class
      effect, pending temporal validation.
