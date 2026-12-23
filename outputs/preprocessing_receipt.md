# Preprocessing receipt

Study period: April 2017 to August 2026 (113 monthly rows). Each cleaning script reads the raw
file without changing it, keeps only the study period, checks the result with assert statements,
and saves it to `data/clean`. Each output was compared with an independent earlier cleaning made
in Google Colab (`reference/merged_all_monthly.csv`). Only the maximum absolute difference per
column was compared, and no model was fitted or evaluated in this comparison.

## Raw data

| Source | Raw file | Rows used | Raw coverage |
|---|---|---|---|
| CPI (DOSM) | `cpi_2d_inflation_2026-10-06.parquet` | division '01': 559 monthly rows | Feb 1980 - Aug 2026 |
| Retail fuel prices (data.gov.my) | `fuelprice_2026-10-06.parquet` | series_type 'level': 481 weekly rows | 30 Mar 2017 - 1 Oct 2026 |
| Producer Price Index (DOSM) | `ppi_2d_2026-10-06.parquet` | series 'abs': 3920 rows (28 divisions x 140 months) | Jan 2015 - Aug 2026 |
| FAO Food Price Index | `ffpi-data-2026-09.xlsx`, sheet Indices_Monthly | 440 monthly rows | Jan 1990 - Aug 2026 |
| USD/MYR exchange rate | `exchange-rates.csv` | first table: 2385 daily rows | 3 Jan 2017 - 1 Oct 2026 |

The CPI, fuel and PPI files were downloaded on 6 October 2026 from OpenDOSM / data.gov.my.
Observations after August 2026 (5 weekly fuel rows, 22 daily exchange-rate rows) remain in the
raw files but are removed during cleaning, so they never enter the model or its evaluation.

## Cleaning results

| Script | Output | Shape | Checks | Max difference vs Colab |
|---|---|---|---|---|
| `01_clean_cpi.py` | `cpi_monthly.csv` | 113 x 2 | 0 missing, 0 duplicate months, 0 skipped months; 5 spot checks | 0.000000 (2 columns) |
| `01_clean_fuel.py` | `fuel_monthly.csv` | 113 x 15 | 0 missing / duplicate / skipped; 1 empty month (2018-09) filled; 5 spot checks | 0.000000 (15 columns) |
| `01_clean_usd.py` | `usd_monthly.csv` | 113 x 5 | 1 exact duplicate row removed (2022-06-13); 0 missing / skipped; 3 spot checks | 0.000000 (5 columns) |
| `01_clean_fao.py` | `fao_monthly.csv` | 113 x 12 | header row located; no gaps in full history; 0 missing / skipped; 1 spot check | 0.000000 (12 columns) |
| `01_clean_ppi.py` | `ppi_monthly.csv` | 113 x 8 | no gaps in full history; 0 missing / skipped | 0.000000 (8 columns) |
| `02_merge.py` | `merged_all_monthly.csv` | 113 x 42 | all sources have the same 113 months; no duplicate column; 0 missing; 0 skipped | 0.000000 (42 columns, same order) |

Spot checks (all passed, tolerance 0.0001 unless stated):

- CPI: 2017-04 food_yoy 3.7, food_mom 0.1; 2026-08 food_yoy 1.9, food_mom 0.2; mean food_yoy 2.651327.
- Fuel: 2017-04 ron95_mean 2.220, ron95_pct 4.225352, diesel_vol 3.244880; 2018-09 ron97_mean 2.690,
  ron97_pct 1.586103 (expected about 1.586, tolerance 0.001).
- USD/MYR: 2017-04 usd_mean 4.405184, usd_pct -0.717056, usd_vol 0.207359.
- FAO: 2026-08 fao_all 133.288734.

## Variables (42 columns)

| Group | Columns |
|---|---|
| Target and CPI (2) | `food_yoy` (target: Food & Beverages CPI inflation, year-on-year %), `food_mom` |
| Fuel (15) | for each of ron95, ron97, diesel: `_mean`, `_min`, `_max`, `_pct`, `_vol` |
| USD/MYR (5) | `usd_mean`, `usd_min`, `usd_max`, `usd_pct`, `usd_vol` |
| FAO (12) | `fao_all`, `fao_meat`, `fao_dairy`, `fao_cereals`, `fao_oils`, `fao_sugar`, and the same six with `_12m` |
| PPI (8) | `ppi_crop_animal` (div. 01), `ppi_fishing` (03), `ppi_food_mfg` (10), `ppi_refined_petrol` (19), and the same four with `_12m` |

## Explanations of the non-obvious steps

**CPI.** Only division '01' (Food & Beverages) is kept. The division code is treated as text
('01'), not as the number 1. `inflation_yoy` becomes the target `food_yoy`. The 11 missing
year-on-year values in the raw file are all in 1980, because a year-on-year change needs one year of
earlier data. They lie outside the study period.

**Fuel: from weekly to monthly.** Fuel prices are announced weekly. For each fuel and month, the
average (`_mean`), lowest (`_min`) and highest (`_max`) weekly price are taken.

**Fuel: the empty month 2018-09.** There is no price record for September 2018. The last price
announced before the gap (30 August 2018) stayed in force until the next announcement (1 October
2018), so September 2018 takes that last announced price as its mean, minimum and maximum. The
previous month's average is not used, because no consumer paid that average price in September.
Volatility for this month is 0, because a single price has no spread.

**Monthly % change (`_pct`).** This is the % change of a month's average price versus the previous
month's average. It is calculated before the data are cut to the study period, so April 2017 is
compared with March 2017 and is not left empty. Example: ron95 averaged RM 2.13 in March 2017 and
RM 2.22 in April 2017, giving (2.22 - 2.13) / 2.13 x 100 = 4.23%.

**Volatility (`_vol`).** First, each week's (for USD: each trading day's) % change versus the
previous observation in the whole series is calculated. The first week of a month is therefore
compared with the last week of the previous month. The volatility is the sample standard deviation
of these changes within the month, and 0 if only one change exists. This definition reproduces the
reference value diesel_vol 2017-04 = 3.244880. Computing the changes only within each month gives
3.687595, which does not match.

**Why the exchange-rate file has three stacked tables.** The source file lists about nine currencies
per table and places three tables one under the other, each with its own header line (table 1:
USD, GBP, EUR, ...; table 2 from line 2388: THB, PHP, ...; table 3 from line 4775: VND, NZD, ...).
Reading the whole file as one table would turn the second and third header lines into data and put
other currencies' rates in the USD column. Only the first table (2385 data rows) is read. Dates use
the format '%d %b %Y' (for example '3 Jan 2017').

**Duplicate exchange-rate day.** 13 June 2022 appears twice with identical values. One copy is
removed so that this day is not counted twice in June 2022's average.

**12-month changes without losing months (FAO and PPI).** A 12-month change compares a month with
the same month one year earlier. If the data were cut to April 2017 first, the first 12 months of
the study period would have no earlier month to compare with and would be empty. The changes are
therefore calculated on the full history (FAO from January 1990, PPI from January 2015) and only then
cut to the study period, so April 2017 is compared with April 2016 and all 113 months have values.
The scripts check that the full history has no skipped months, so "12 rows earlier" always means
"one year earlier".

**FAO header row.** The sheet Indices_Monthly begins with title lines. The script searches for
the row whose first cell is 'Date' and uses it as the header (Excel row 3), then removes the empty
line below it.

**Why PPI uses only series 'abs'.** The PPI file stores three kinds of numbers in one column: the
index level itself ('abs'), a ready-made year-on-year growth rate ('growth_yoy') and a month-on-month
growth rate ('growth_mom'). Without filtering, each division would have three different values per
month. Only the index levels are kept, and the 12-month change is calculated with the same rule as
for FAO, so that all percentage changes in the dataset are produced in the same way.

**PPI divisions.** 01 crop and animal production (`ppi_crop_animal`), 03 fishing and aquaculture
(`ppi_fishing`), 10 manufacture of food products (`ppi_food_mfg`), 19 refined petroleum products
(`ppi_refined_petrol`).

**Merge.** The five cleaned tables are joined by month. Before joining, the script checks that each
table has exactly the same 113 months, so no month can be lost or added.
