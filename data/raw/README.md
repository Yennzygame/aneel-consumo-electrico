# Raw data

This folder is not versioned: the six annual SAMP files from ANEEL total
~1,8 GB and GitHub rejects files larger than 100 MB.

## What to download

From ANEEL's open data portal
(<https://dadosabertos.aneel.gov.br/>), dataset **SAMP — Sistema de
Acompanhamento do Mercado de Energia Elétrica**, download the annual files
and save them with these names:

| File | Year | Approximate size |
|---|---:|---:|
| `samp-2021.csv` | 2021 | 251 MB |
| `samp-2022.csv` | 2022 | 258 MB |
| `samp-2023.csv` | 2023 | 297 MB |
| `samp-2024.csv` | 2024 | 352 MB |
| `samp-2025.csv` | 2025 | 371 MB |
| `samp-2026.csv` | 2026 | 262 MB |

The extraction was made with data available up to 2026-10-15. Month 2026-09
is partial and is excluded by the pipeline (window 2021-01 to 2026-08).

## Format

CSV with `;` separator, UTF-8 encoding, and 18 columns. The `VlrMercado`
column mixes units depending on `DscDetalheMercado` (R$, kWh, kW, %, counts);
the pipeline uses only `Energia TUSD (kWh)`.

## Verification

After copying the six files:

```powershell
python -m src.aneel_pipeline --step all
```

The pipeline validates that the expected years are present and builds
`data/processed/painel_mensal.csv`.
