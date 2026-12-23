# Data notes

## Fuel price series: two changes in what the series measure

Source: OpenDOSM / data.gov.my, dataset `fuelprice` (weekly). Raw file used in this project:
`data/raw/fuelprice_2026-10-06.parquet`, rows with `series_type == 'level'`. The cleaning script
(`src/01_clean_fuel.py`) uses the columns `ron95`, `ron97` and `diesel`.

### What changes in the data

| Date | Column used in this project | Value before -> after | New columns that start on the same date |
|---|---|---|---|
| 10 Jun 2024 | `diesel` | RM 2.15 -> RM 3.35 per litre | `diesel_skds` (RM 2.15) |
| 30 Sep 2025 | `ron95` | RM 2.05 -> RM 2.60 per litre | `ron95_budi95` (RM 1.99), `ron95_skps` (RM 2.05) |

Before these dates, `diesel` and `ron95` held one retail price. From these dates the data holds separate prices
for different groups of buyers, and the columns used in this project follow the higher price for the general
market. The new columns stay flat afterwards (RM 1.99, RM 2.05 and RM 2.15 up to Oct 2026).

`ron95` also rose for a second reason later: in Mar-Apr 2026 it went from RM 2.60 to RM 4.27, while
`ron97` (no separate subsidised column) went from RM 3.25 to RM 5.35 and `diesel` from RM 3.12 to RM 6.72.
That later rise is a real price movement of the general-market price.

As a result, the 12-month change of the monthly mean of `ron95` reaches about +95% by Aug 2026: roughly +27%
comes from the change in what the series measures (RM 2.05 -> RM 2.60) and the rest from the later price rise.

### What data.gov.my says (quoted from https://data.gov.my/data-catalogue/fuelprice, read on 9 Oct 2026)

Caveats on the dataset page:

> "On 10 June 2024, diesel subsidies were removed in Peninsular Malaysia, leading to a discontinuous jump from
> RM2.15 to RM3.35 per litre. Therefore, beginning 13 June 2024, the weekly price of diesel was announced
> separately for Peninsular Malaysia and East Malaysia (Sarawak, Sabah, W.P. Labuan)."

> "On 30 Sep 2025, the price of RON95 petrol was increased to RM2.60 for the general market, lowered to RM1.99
> (up to a maximum of 300 litres per month) for eligibles individuals under the BUDI 95 subsidy, and maintained
> at RM2.05 for commercial vehicles eligible under the Subsidised Petrol Control System (SPCS)."

Variable definitions on the dataset page:

| Variable | Title | Definition |
|---|---|---|
| `ron95` | RON95 Petrol Price | "Price per litre of RON95 petrol, in RM" |
| `ron95_budi95` | RON95 Petrol Price (BUDI 95) | "Price per litre of RON95 petrol under BUDI 95 subsidy, in RM" |
| `ron95_skps` | RON95 Petrol Price (SKPS) | "Price per litre of RON95 petrol under the Subsidised Petrol Control System (SKPS), in RM" |
| `diesel` | Price of Diesel (Peninsular Malaysia) | "Price per litre of diesel in Peninsular Malaysia, in RM" |
| `diesel_eastmsia` | Price of Diesel (East Malaysia) | "Price per litre of diesel in East Malaysia, in RM" |

`diesel_skds` and `diesel_budi` are in the downloaded data but are **not described** on the dataset page.
Their meaning is therefore not confirmed by the source; only their values are known (`diesel_skds` RM 2.15 from
10 Jun 2024; `diesel_budi` RM 2.10 from 1 Jul 2026).

### What this means for the results

- **"+ fuel and USD" input set** (`ron95_mean`, `ron97_mean`, `diesel_mean`, `usd_mean` and their monthly
  % changes): after these dates the fuel features follow the general-market price, not the one price that
  everyone paid before.
  - The diesel change (Jun 2024) falls inside the training data, in the 15-month validation period and in rolling
    window 3.
  - The RON95 change (Sep 2025) falls inside the test period (Oct 2024 - Aug 2026).
  - So the fuel features partly measure a change in subsidy policy, not only a change in fuel prices. The
    results for this input set (validation, rolling validation and final test) must be read with this in mind.
    They are reported unchanged.
- **Primary model (FAO and PPI)**: not affected. It uses no fuel price column. (The PPI series
  `ppi_refined_petrol_12m` is a producer price index from DOSM, a separate source, not the retail fuel file.)
- **Other comparison sets** (food only, + FAO, + PPI): not affected.
- No result file was changed because of this note.
