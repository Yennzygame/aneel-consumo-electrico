# Data dictionary and cleaning decisions

**Project:** electricity consumption archetypes of the cativo market (ANEEL/SAMP)
**Source:** open data from the *Sistema de Acompanhamento do Mercado de Energia
Elétrica* (SAMP), ANEEL.
**Generation cutoff:** 2026-10-15 (`DatGeracaoConjuntoDados`).

---

## 1. Raw file

6 annual CSVs (`samp-2021.csv` … `samp-2026.csv`), separator `;`, encoding
`latin1`, 18 columns and **6.671.150 rows**.

| # | Column | Type | Example | Use in the project |
|---|---|---|---|---|
| 1 | `DatGeracaoConjuntoDados` | date | 2026-10-15 | cutoff version control |
| 2 | `NumCNPJAgenteDistribuidora` | text | 05914650000166 | legal identification |
| 3 | `SigAgenteDistribuidora` | text | ERO | **unit key** |
| 4 | `NomAgenteDistribuidora` | text | ENERGISA RONDONIA… | readable name |
| 5 | `NomTipoMercado` | text | Regular | **filter** |
| 6 | `DscModalidadeTarifaria` | text | Convencional | tariff context |
| 7 | `DscSubGrupoTarifario` | text | B2 | tariff context |
| 8 | `DscClasseConsumoMercado` | text | Rural | **unit / class key** |
| 9 | `DscSubClasseConsumidor` | text | Não se aplica | not used |
| 10 | `DscDetalheConsumidor` | text | Não se aplica | not used |
| 11 | `IdeNucleoCeg` | text | 0 | not used |
| 12 | `NumCNPJAgenteAcessante` | text | 37121669900 | not used |
| 13 | `NomAgenteAcessante` | text | Não se aplica | not used |
| 14 | `DscPostoTarifario` | text | Não se aplica | not used |
| 15 | `DscOpcaoEnergia` | text | CATIVO | **filter** |
| 16 | `DscDetalheMercado` | text | Número de consumidores | **variable selector** |
| 17 | `DatCompetencia` | date | 2021-10-01 | **time axis** |
| 18 | `VlrMercado` | numeric text | 100249,000000 | **value** |

Each raw row is a cell of a cube: distributor × class × market type
× energy option × detail × month. **It is neither a consumer nor an independent
observation.**

---

## 2. The `VlrMercado` problem

`VlrMercado` is a generic container. Its unit is defined by
`DscDetalheMercado`:

| Detail (examples) | Unit | Use |
|---|---|---|
| `Energia TUSD (kWh)` | kWh | **project consumption variable** |
| `Energia TE (kWh)` | kWh | same kWh as TUSD; **do not sum** |
| `Receita Energia (R$)`, `ICMS (R$)`, `PIS/PASEP (R$)`, `COFINS (R$)` | R$ | monetary context |
| `Demanda Faturada (kW)`, `Demanda Contratada kW`, `Ultrapassagem Demanda (kW)` | kW | power context |
| `Desconto Demanda %`, `Desconto de energia compensada %` | % | excluded |
| `Número de consumidores`, `Número de Consumidores` | count | context / size filter |

**Decision.** For consumption, **only** `Energia TUSD (kWh)` is used. Adding TE and TUSD
doubles the kWh; adding R$, kW, % and counts produces a number without a unit.

### 2.1 Case-sensitive detail

ANEEL publishes two nearly identical labels:

- `Número de consumidores` (lowercase): used by the **CATIVO** market.
- `Número de Consumidores` (capitalized): used by **LIVRE, GERAÇÃO,
  DISTRIBUIÇÃO, SUPRIMENTO** and by the `Não se aplica` class.

Normalizing everything to lowercase would mix distinct universes and double-count
consumers. Therefore the pipeline does **not** normalize `DscDetalheMercado`; it
first filters `Regular + CATIVO` and then looks for the exact label.

---

## 3. Filters applied (in order)

| Step | Rule | Resulting rows |
|---|---|---:|
| 0 | Read 6 CSVs | 6.671.150 |
| 1 | `NomTipoMercado == "Regular"` | — |
| 2 | `DscOpcaoEnergia == "CATIVO"` | 2.116.425 |
| 3 | `DscDetalheMercado == "Energia TUSD (kWh)"` | 302.717 |
| 4 | Aggregate by distributor × class × month | 55.140 panel cells |
| 5 | Keep 7 market classes | 734 units |
| 6 | Coverage ≥ 95 % and imputable gaps ≤ 2 months | **700 units** |
| 7 | Window 2021-01 … 2026-08 | 68 months |

**Why other market types are excluded**

- `Refaturamento - Regular`: accounting adjustments, not consumption for the period.
- `Sistema de Compensação GD I/II/III`: distributed generation; analyzed separately
  as context, not as cativo consumption.
- `Sistema Isolado / Individual`: markets not connected to the distribution grid.
- `RTE`: special transaction records.

**Why 2026-09 is excluded**

The 2026-10-15 cutoff leaves September with 2,4 TWh versus ~20 TWh for a full
month (22.741 rows versus ~121.000). Including it would introduce an artificial
drop at the end of every series.

---

## 4. Consumption classes

Seven classes representing served market are kept:

```
Residencial, Comercial, Industrial, Rural,
Poder público, Iluminação pública, Serviço público
```

Excluded:

- `Não se aplica`: administrative aggregates without a class.
- `Consumo próprio`: energy consumed by the distributor itself, not served market.

`Serviço Público` → `Serviço público` is unified (capitalization difference).

---

## 5. Processed panel (`data/processed/painel_mensal.csv`)

| Column | Unit | Description |
|---|---|---|
| `unidad` | text | `agente \| clase` |
| `agente` | text | `SigAgenteDistribuidora` |
| `clase` | text | normalized consumption class |
| `mes` | `YYYY-MM` | reference month |
| `consumo_mwh` | MWh | sum of `Energia TUSD (kWh)` / 1000 |
| `n_consumidores` | count | `Número de consumidores` (cativo only) |

**Panel quality**

- 55.140 rows, 833 units, 105 agents, 2021-01 to 2026-09.
- 0 negative energy values (the 664.448 negatives in the raw data are in R$).
- 3 null consumption values (resolved or excluded in the matrix).
- 1.603,3 TWh total; 1.587,2 TWh in the 700 included units.

---

## 6. Matrices and features

### 6.1 `matriz_serie68_mwh.csv`

700 rows × 68 columns (`2021-01` … `2026-08`), values in MWh. Internal gaps
of up to 2 months interpolated linearly; if a NaN remains, the unit is excluded.

### 6.2 `matriz_estacional12_mwh.csv`

700 rows × 12 columns (`M01` … `M12`): average of each calendar month. Captures
seasonality, loses evolution.

### 6.3 `descriptores.csv`

19 shape descriptors + size metadata. Definitions (let $y_t$ be the unit's
series, $\bar y$ its mean, $T=68$):

| Descriptor | Formula / definition | Interpretation |
|---|---|---|
| `cv` | $\sigma(y)/\bar y$ | relative volatility |
| `tendencia_pct_mes` | $\hat\beta_{OLS}/\bar y \times 100$ | monthly percentage change |
| `tendencia_r2` | $R^2$ of the linear regression | strength of the trend |
| `amplitud_estacional` | $(\max_m \bar y_m - \min_m \bar y_m)/\bar y$ | relative seasonal range |
| `fuerza_estacionalidad` | $\mathrm{Var}(\hat y^{est}_t)/\mathrm{Var}(y_t)$ | how much seasonality explains |
| `ac1` | correlation $y_t, y_{t-1}$ | monthly persistence |
| `ac12` | correlation $y_t, y_{t-12}$ | annual persistence |
| `yoy_media` | mean of $y_t/y_{t-12}-1$ | year-over-year growth |
| `yoy_std` | standard deviation of that series | instability of growth |
| `drawdown_max` | $\max_t (1-y_t/\max_{s\le t} y_s)$ | largest drop from a maximum |
| `rango_p90_p10` | $(P_{90}-P_{10})/\bar y$ | robust dispersion |
| `iqr_relativo` | $(P_{75}-P_{25})/\bar y$ | robust dispersion |
| `share_bajo_80` | fraction of months with $y_t<0{,}8\bar y$ | time in a trough |
| `share_alto_120` | fraction of months with $y_t>1{,}2\bar y$ | time at a peak |
| `crecimiento_12m` | $\overline{y}_{[T-11,T]}/\overline{y}_{[1,12]}-1$ | regime change |
| `pico_sin`, `pico_cos` | $\sin/\cos(2\pi(m_{pico}-1)/12)$ | month of maximum, circular |
| `valle_sin`, `valle_cos` | idem for the minimum | month of minimum, circular |
| `total_mwh` | sum of the series | size (not used in clustering) |
| `consumidores_medios` | monthly average | base size (not used) |

**Why size is excluded from clustering.** If `total_mwh` were included, KMeans
would separate large from small and the result would not describe behavior. Size
is used afterwards to weight the economic impact of each archetype.

### 6.4 PCA

`pca_serie68.csv`: 10 components on the row-standardized series.
`pca_varianza.csv`: explained and cumulative variance.
`pca_estacional12.csv`: 6 components on the seasonal profile.

---

## 7. Quality and traceability rules

1. **Brazilian parsing:** values use a decimal comma and thousands dot
   (`1.234,56`). `parse_br` removes dots only when there is a comma.
2. **Invalid format:** 54.767 cells (0,8 %) are non-numeric and become NaN; they
   are not imputed at the raw level.
3. **Duplicates:** aggregated with `sum` by distributor × class × month; rows are
   not dropped blindly.
4. **Negatives:** kept in R$ (adjustments), but energy is verified to have no
   negatives (0 cases).
5. **Coverage:** measured before imputation; the threshold is 95 % of 68 months.
6. **Window:** trimmed after building the panel so months prior to the start of
   the analysis are not lost.
7. **Seed:** 42 for KMeans, PCA, subsampling and figures.
8. **Versioning:** each run records parameters, metrics and labels in
   MLflow (`mlflow.db`).
