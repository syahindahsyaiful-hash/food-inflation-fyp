"""
All dashboard text in English (EN) and Malay (BM). Both dictionaries have exactly the same keys.

Words in {curly brackets} are filled in by the dashboard (for example {month} -> "Aug 2026").
Item names come from reference/pricecatcher_items.csv: English for all 33 items, Malay for the
6 card items. Group names are here (GROUPS), because they are shown as labels.

Usage in the dashboard:  t("card_latest_forecast", lang)  or  t("data_as_of", lang, month="Aug 2026")
For "N months ahead" use ahead(horizon, lang), which writes "1 month" correctly.
"""
import string

EN = {
    # ---- Header -------------------------------------------------------------------
    "title": "Food Inflation Forecast Dashboard",
    "subtitle": "Forecasting Malaysian Food Price Inflation Using Long Short-Term Memory (LSTM)",
    "data_as_of": "Data as of {month}",
    "forecast_horizon": "Forecast: {ahead}",
    "ahead": "{horizon} months ahead",
    "ahead_1": "1 month ahead",
    "theme_dark": "Dark",
    "theme_light": "Light",

    # ---- Sidebar ------------------------------------------------------------------
    "menu": "Menu",
    "page_overview": "Overview",
    "page_trend": "Food inflation trend",
    "page_factors": "FAO and PPI factors",
    "page_prices": "Food item prices",
    "page_performance": "Model performance",
    "page_about": "About and disclaimer",
    "disclaimer_title": "Disclaimer",
    "disclaimer_text": ("For early awareness only. This is not financial advice. "
                        "Forecasts are estimates, not guarantees."),

    # ---- Number cards (Overview) -------------------------------------------------------
    "card_latest_forecast": "Latest forecast",
    "card_latest_forecast_sub": "Food inflation in {month} ({ahead})",
    "card_direction": "Forecast direction",
    "card_direction_sub": "Compared with {month} ({value}%)",
    "card_fao": "FAO Food Price Index",
    "card_fao_sub": "Latest, {month}",
    "card_ppi": "PPI food manufacturing",
    "card_ppi_sub": "Latest, {month}",
    "card_test_mae": "Model error on test months (MAE)",
    "card_test_mae_sub": "{ahead}, Oct 2024 - Aug 2026",
    "direction_up": "Up",
    "direction_down": "Down",
    "direction_no_clear_change": "No clear change",
    "direction_note": "The expected change is smaller than the model's usual error.",

    # ---- Charts ---------------------------------------------------------------------------
    "chart_food_title": "Food inflation (yearly change, %)",
    "chart_factors_title": "World food prices and producer prices (12-month change, %)",
    "legend_actual": "Actual",
    "legend_forecast": "LSTM forecast",
    "legend_same_as_last": "Naïve baseline (same as last value)",
    "legend_fao": "FAO Food Price Index",
    "legend_ppi": "PPI ({name})",
    "forecast_zone": "Forecast",
    "horizon_button": "{horizon} mth",
    "horizon_label": "Months ahead",
    "axis_percent": "% (yearly change)",

    # ---- Model performance ---------------------------------------------------------
    "performance_title": "How accurate was the model on the test months?",
    "performance_note": ("Lower values mean smaller errors. The simple guess is shown next to the "
                         "model so you can judge for yourself."),
    "performance_result": ("In the final test (Oct 2024 - Aug 2026) the naïve baseline (same as last "
                           "value) was as good as or better than the LSTM at every horizon."),
    "col_model": "Model",
    "col_inputs": "Inputs",
    "col_horizon": "Months ahead",
    "col_mae": "MAE",
    "col_rmse": "RMSE",
    "col_mape": "MAPE (%)",
    "model_primary": "LSTM (FAO and PPI)",
    "model_same_as_last": "Naïve baseline (same as last value)",
    "also_tested": "also tested",
    "test_chart_title": "Test months: actual values, LSTM forecasts and same as last value",

    # ---- Early awareness summary -------------------------------------------------------
    "summary_title": "Early awareness summary",
    "summary_text": ("Food inflation was {last}% in {month}. The model expects about {forecast}% "
                     "in {target} ({ahead})."),
    "summary_up": "This points to a rise. Keep an eye on food prices.",
    "summary_down": "This points to a fall.",
    "summary_no_clear_change": ("This is no clear change: the expected change is smaller than the "
                                "model's usual error."),

    # ---- Food item prices (PriceCatcher) ---------------------------------------------------
    "prices_title": "Food item prices (PriceCatcher)",
    "prices_intro": ("Monthly median price in shops across Malaysia. For information only: these "
                     "prices are not used by the model, and there is no forecast here."),
    "prices_item": "Item",
    "prices_range": "Time range",
    "range_24": "Last 24 months",
    "range_all": "All (since Jan 2022)",
    "prices_unit": "RM per {unit}",
    "prices_partial": "{month} is partial (data up to {day}).",
    "prices_missing": "Months with fewer than 10 prices are left out.",
    "prices_click_hint": "Use the Show button under a small graph to see that item in the big graph.",

    # ---- Footer -----------------------------------------------------------------------
    "footer_sources_title": "Data sources",
    "footer_sources": ("OpenDOSM (CPI, PPI); data.gov.my (fuel prices); FAO Food Price Index; "
                       "Bank Negara Malaysia (USD/MYR exchange rates)."),
    "footer_model_title": "Model information",
    "footer_model": ("LSTM, window 12 months. Training Apr 2017 - Sep 2024, test Oct 2024 - "
                     "Aug 2026. The design was fixed before testing."),

    # ---- About and disclaimer ---------------------------------------------------------
    "about_title": "About this dashboard",
    "about_data_title": "Data",
    "about_data": ("Monthly data from April 2017 to August 2026: food inflation (CPI, Food and "
                   "Beverages), world food prices (FAO), producer prices (PPI), fuel prices and the "
                   "USD/MYR exchange rate. Food item prices come from PriceCatcher (33 items in 5 groups, "
                   "January 2022 to September 2026) and are shown for information only."),
    "about_method_title": "Method in simple words",
    "about_method": ("An LSTM is a small neural network that reads the last 12 months and predicts how "
                     "much food inflation will change. The model uses food inflation, world food prices "
                     "(FAO) and producer prices (PPI). It was trained on April 2017 - September 2024 and "
                     "tested once on October 2024 - August 2026. The design was fixed before the test. "
                     "For the future forecast, the same model was trained again on all months up to "
                     "August 2026."),
    "about_direction_title": "How the forecast direction is decided",
    "about_direction": ("If the expected change is smaller than the model's usual error on the test "
                        "months (MAE) for that horizon, the dashboard shows \"No clear change\". "
                        "Otherwise it shows \"Up\" or \"Down\"."),
    "about_limits_title": "Limitations",
    "about_limits": ("Small data (about 90 training months). The test period was calm. Results for 9 "
                     "and 12 months ahead rest on very few points and varied between random seeds. "
                     "Forecasts are estimates, not guarantees."),
    # ---- Overview (step 6) ---------------------------------------------------------
    "info_label": "More information: {name}",
    "card_forecast_spread": "Spread across 5 training runs: ±{spread}",
    "change_12m": "12-month change: {value}%",
    "card_test_mae_compare": "Naïve baseline (same as last value): {value}",
    "unit_points": "in percentage points",
    "prices_cards_title": "Selected food prices",
    "price_per": "per {unit}, {month}",
    "performance_table_title": "Model error on test months ({ahead})",
    "hover_spread": "spread across 5 training runs ±{spread}",
    "ppi_food_mfg_name": "food manufacturing",
    "axis_percent_12m": "% (12-month change)",
    "forecast_bars_note": "The bars on the forecast show the spread across 5 training runs.",
    "about_ppi_note": ("The model used four PPI series (12-month changes): crop and animal production, fishing and "
                       "aquaculture, food manufacturing, and refined petroleum products. The dashboard shows food "
                       "manufacturing as the main one."),

    # ---- Trend and factors pages (step 7) ---------------------------------------------
    "chart_food_full_title": "Food inflation since April 2017 (yearly change, %)",
    "chart_factors_full_title": "World food prices and producer prices since April 2017 (12-month change, %)",
    "fuel_chart_title": "RON95 petrol price (also tested, RM per litre, weekly)",
    "usd_chart_title": "USD/MYR exchange rate (also tested, RM per 1 USD, monthly average)",
    "fuel_series_changed": "price series changed",
    "legend_ron95_general": "RON95 (column used in this project)",
    "legend_ron95_budi95": "RON95 BUDI 95 price",
    "legend_ron95_skps": "RON95 SKPS price",
    "legend_usd": "USD/MYR",
    "axis_rm_litre": "RM per litre",
    "axis_rm_usd": "RM per 1 USD",
    "fuel_note": ("On 30 Sep 2025 the RON95 price was split: RM2.60 for the general market, RM1.99 under the BUDI 95 "
                  "subsidy and RM2.05 under SKPS (data.gov.my). The RON95 series used in this project follows the "
                  "general-market price from that date, so part of its rise is a change in what the series measures. "
                  "The primary model does not use fuel prices."),

    # ---- Food item prices page (step 8) ------------------------------------------------
    "show_button": "Show",
    "prices_big_title": "{item}: monthly median price (RM per {unit})",
    "prices_small_title": "Six key items",
    "partial_marker": "partial",
    "hover_n_prices": "{n} prices",
    "axis_rm": "RM",

    # ---- Model performance page (step 9) ----------------------------------------------
    "perf_page_title": "Results on the 23 test months (Oct 2024 - Aug 2026)",
    "perf_table_title": "All horizons and input sets: mean \u00b1 spread across 5 training runs",
    "set_food_only": "LSTM (food inflation only)",
    "set_fao": "LSTM (+ FAO)",
    "set_ppi": "LSTM (+ PPI 12-month changes)",
    "set_fuel_usd": "LSTM (+ fuel and USD)",
    "col_role": "Role",
    "role_primary": "primary",
    "role_comparison": "comparison",
    "role_reference": "reference",
    "legend_forecast_primary": "LSTM (FAO and PPI), mean of 5 runs",
    "legend_spread_band": "spread across 5 training runs",
    "perf_honest_title": "What the results show",
    "perf_honest_note": ("Before the test, in the rolling validation (three practice years), the LSTM with FAO and PPI had "
                         "the smallest errors at 6, 9 and 12 months ahead, so it was chosen as the primary model. The design "
                         "was fixed before the test and nothing was changed afterwards. In the final test, the simple guess "
                         "\"same as last value\" was as good as or better than every LSTM at every horizon, with one near-tie: "
                         "at {h} months ahead the food-only LSTM has a slightly smaller MAE ({lstm_mae} vs {sal_mae}) but a "
                         "larger RMSE ({lstm_rmse} vs {sal_rmse}). A likely reason: food inflation was calm in the test months "
                         "(between {low}% and {high}%), so \"no change\" was hard to beat, while the validation years included "
                         "the 2021-2022 price surge (up to {surge}%)."),

    # ---- Model performance: error-by-horizon chart -----------------------------------------
    "perf_metric_label": "Error measure",
    "metric_mae": "MAE (main)",
    "metric_rmse": "RMSE",
    "metric_mape": "MAPE (%)",
    "axis_error": "Error (lower is better)",
    "hover_better": "better than same as last value by {diff}",
    "hover_worse": "worse than same as last value by {diff}",
    "hover_equal": "equal to same as last value",
    "perf_chart_caption": ("Each line shows how far a model's forecasts were from the real values on the test months "
                           "(Oct 2024 - Aug 2026). Lower is better. The dashed line is a simple guess that repeats the "
                           "last known value. A model is only useful if its line is below the dashed line."),
    "perf_table_expander": "Show full table (mean \u00b1 spread across 5 training runs)",

    # ---- About page (step 9) --------------------------------------------------------------
    "about_sources_title": "Sources",
    "about_sources": ("Food inflation (CPI), producer prices (PPI), fuel prices and PriceCatcher: OpenDOSM / data.gov.my. "
                      "World food prices: FAO Food Price Index. Exchange rate: USD/MYR daily rates."),
    "col_expected_change": "Expected change",
    "col_usual_error": "Usual error (MAE on test months)",
    "col_shown": "Shown",
    "limit_small_data": "Small data: about 90 months for training, so the model has few examples to learn from.",
    "limit_calm_test": ("The test period was calm (food inflation between {low}% and {high}%), so the simple guess "
                        "\"same as last value\" was hard to beat."),
    "limit_long_horizons": ("Results for 9 and 12 months ahead rest on few points and varied between the 5 training runs."),
    "limit_fuel": ("Fuel prices changed meaning during the study. data.gov.my says: \"{q1}\" and \"{q2}\" Fuel prices were "
                   "only used in the \"also tested\" input set; the primary model does not use them."),
    "limit_future": ("The future forecast is a separate step after the final test: the same model was trained again on all "
                     "months up to Aug 2026. It does not change any test result."),
    "limit_prices": "PriceCatcher prices are for information only and are never used by the model.",

    "about_prices_note": ("PriceCatcher prices: unusual prices (below 0.3 times or above 3 times the "
                          "monthly median) are removed before the median is taken. Months with fewer "
                          "than 10 prices are left out. September 2026 is partial."),
}

BM = {
    # ---- Header -------------------------------------------------------------------
    "title": "Papan Pemuka Ramalan Inflasi Makanan",
    "subtitle": "Meramal Inflasi Harga Makanan Malaysia Menggunakan Long Short-Term Memory (LSTM)",
    "data_as_of": "Data setakat {month}",
    "forecast_horizon": "Ramalan: {ahead}",
    "ahead": "{horizon} bulan ke hadapan",
    "ahead_1": "1 bulan ke hadapan",
    "theme_dark": "Gelap",
    "theme_light": "Cerah",

    # ---- Sidebar ------------------------------------------------------------------
    "menu": "Menu",
    "page_overview": "Gambaran keseluruhan",
    "page_trend": "Trend inflasi makanan",
    "page_factors": "Faktor FAO dan IHPR",
    "page_prices": "Harga barangan makanan",
    "page_performance": "Prestasi model",
    "page_about": "Maklumat dan penafian",
    "disclaimer_title": "Penafian",
    "disclaimer_text": ("Untuk kesedaran awal sahaja. Ini bukan nasihat kewangan. "
                        "Ramalan ialah anggaran, bukan jaminan."),

    # ---- Number cards (Overview) -------------------------------------------------------
    "card_latest_forecast": "Ramalan terkini",
    "card_latest_forecast_sub": "Inflasi makanan pada {month} ({ahead})",
    "card_direction": "Arah ramalan",
    "card_direction_sub": "Berbanding {month} ({value}%)",
    "card_fao": "Indeks Harga Makanan FAO",
    "card_fao_sub": "Terkini, {month}",
    "card_ppi": "IHPR pembuatan makanan",
    "card_ppi_sub": "Terkini, {month}",
    "card_test_mae": "Ralat model pada bulan ujian (MAE)",
    "card_test_mae_sub": "{ahead}, Okt 2024 - Ogo 2026",
    "direction_up": "Naik",
    "direction_down": "Turun",
    "direction_no_clear_change": "Tiada perubahan jelas",
    "direction_note": "Perubahan yang dijangka lebih kecil daripada ralat biasa model.",

    # ---- Charts ---------------------------------------------------------------------------
    "chart_food_title": "Inflasi makanan (perubahan tahunan, %)",
    "chart_factors_title": "Harga makanan dunia dan harga pengeluar (perubahan 12 bulan, %)",
    "legend_actual": "Sebenar",
    "legend_forecast": "Ramalan LSTM",
    "legend_same_as_last": "Garis dasar naif (sama seperti nilai terakhir)",
    "legend_fao": "Indeks Harga Makanan FAO",
    "legend_ppi": "IHPR ({name})",
    "forecast_zone": "Ramalan",
    "horizon_button": "{horizon} bln",
    "horizon_label": "Bulan ke hadapan",
    "axis_percent": "% (perubahan tahunan)",

    # ---- Model performance ---------------------------------------------------------
    "performance_title": "Sejauh manakah ketepatan model pada bulan ujian?",
    "performance_note": ("Nilai yang lebih rendah bermaksud ralat yang lebih kecil. Tekaan mudah "
                         "dipaparkan di sebelah model supaya anda boleh menilai sendiri."),
    "performance_result": ("Dalam ujian akhir (Okt 2024 - Ogo 2026), garis dasar naif (sama seperti nilai "
                           "terakhir) sama baik atau lebih baik daripada LSTM pada setiap jangka masa."),
    "col_model": "Model",
    "col_inputs": "Input",
    "col_horizon": "Bulan ke hadapan",
    "col_mae": "MAE",
    "col_rmse": "RMSE",
    "col_mape": "MAPE (%)",
    "model_primary": "LSTM (FAO dan IHPR)",
    "model_same_as_last": "Garis dasar naif (sama seperti nilai terakhir)",
    "also_tested": "turut diuji",
    "test_chart_title": "Bulan ujian: nilai sebenar, ramalan LSTM dan sama seperti nilai terakhir",

    # ---- Early awareness summary -------------------------------------------------------
    "summary_title": "Ringkasan kesedaran awal",
    "summary_text": ("Inflasi makanan ialah {last}% pada {month}. Model menjangkakan kira-kira "
                     "{forecast}% pada {target} ({ahead})."),
    "summary_up": "Ini menunjukkan kenaikan. Perhatikan harga makanan.",
    "summary_down": "Ini menunjukkan penurunan.",
    "summary_no_clear_change": ("Ini bukan perubahan yang jelas: perubahan yang dijangka lebih kecil "
                                "daripada ralat biasa model."),

    # ---- Food item prices (PriceCatcher) ---------------------------------------------------
    "prices_title": "Harga barangan makanan (PriceCatcher)",
    "prices_intro": ("Harga median bulanan di kedai seluruh Malaysia. Untuk makluman sahaja: harga ini "
                     "tidak digunakan oleh model, dan tiada ramalan di sini."),
    "prices_item": "Barangan",
    "prices_range": "Tempoh masa",
    "range_24": "24 bulan terakhir",
    "range_all": "Semua (sejak Jan 2022)",
    "prices_unit": "RM setiap {unit}",
    "prices_partial": "{month} tidak lengkap (data sehingga {day}).",
    "prices_missing": "Bulan dengan kurang daripada 10 harga tidak dipaparkan.",
    "prices_click_hint": "Gunakan butang Papar di bawah graf kecil untuk melihat barangan itu dalam graf besar.",

    # ---- Footer -----------------------------------------------------------------------
    "footer_sources_title": "Sumber data",
    "footer_sources": ("OpenDOSM (IHP, Indeks Harga Pengeluar (IHPR)); data.gov.my (harga bahan api); Indeks Harga Makanan FAO; "
                       "Bank Negara Malaysia (kadar pertukaran USD/MYR)."),
    "footer_model_title": "Maklumat model",
    "footer_model": ("LSTM, tetingkap 12 bulan (model melihat 12 bulan terakhir). Latihan Apr 2017 - Sep 2024, ujian Okt 2024 - "
                     "Ogo 2026. Reka bentuk ditetapkan sebelum ujian."),

    # ---- About and disclaimer ---------------------------------------------------------
    "about_title": "Tentang papan pemuka ini",
    "about_data_title": "Data",
    "about_data": ("Data bulanan dari April 2017 hingga Ogos 2026: inflasi makanan (IHP, Makanan dan "
                   "Minuman), harga makanan dunia (FAO), Indeks Harga Pengeluar (IHPR), harga bahan api dan kadar "
                   "pertukaran USD/MYR. Harga barangan makanan diambil daripada PriceCatcher (33 barangan "
                   "dalam 5 kumpulan, Januari 2022 hingga September 2026) dan dipaparkan untuk makluman "
                   "sahaja."),
    "about_method_title": "Kaedah dalam bahasa mudah",
    "about_method": ("LSTM ialah rangkaian neural kecil yang membaca 12 bulan terakhir dan meramal "
                     "berapa banyak inflasi makanan akan berubah. Model ini menggunakan inflasi makanan, "
                     "harga makanan dunia (FAO) dan harga pengeluar (IHPR). Model dilatih dengan data April "
                     "2017 - September 2024 dan diuji sekali pada Oktober 2024 - Ogos 2026. Reka bentuk "
                     "ditetapkan sebelum ujian. Untuk ramalan masa depan, model yang sama dilatih semula "
                     "dengan semua bulan sehingga Ogos 2026."),
    "about_direction_title": "Bagaimana arah ramalan ditentukan",
    "about_direction": ("Jika perubahan yang dijangka lebih kecil daripada ralat biasa model pada bulan "
                        "ujian (MAE) untuk jangka masa itu, papan pemuka memaparkan \"Tiada perubahan "
                        "jelas\". Jika tidak, ia memaparkan \"Naik\" atau \"Turun\"."),
    "about_limits_title": "Had kajian",
    "about_limits": ("Data yang sedikit (kira-kira 90 bulan latihan). Tempoh ujian agak tenang. Keputusan "
                     "untuk 9 dan 12 bulan ke hadapan bergantung pada sangat sedikit titik data dan berbeza-beza "
                     "antara setiap larian latihan model. Ramalan ialah anggaran, bukan jaminan."),
    # ---- Overview (step 6) ---------------------------------------------------------
    "info_label": "Maklumat lanjut: {name}",
    "card_forecast_spread": "Sebaran merentas 5 larian latihan model: ±{spread}",
    "change_12m": "Perubahan 12 bulan: {value}%",
    "card_test_mae_compare": "Garis dasar naif (sama seperti nilai terakhir): {value}",
    "unit_points": "dalam mata peratusan",
    "prices_cards_title": "Harga makanan terpilih",
    "price_per": "setiap {unit}, {month}",
    "performance_table_title": "Ralat model pada bulan ujian ({ahead})",
    "hover_spread": "sebaran merentas 5 larian latihan model ±{spread}",
    "ppi_food_mfg_name": "pembuatan makanan",
    "axis_percent_12m": "% (perubahan 12 bulan)",
    "forecast_bars_note": "Bar pada ramalan menunjukkan sebaran merentas 5 larian latihan model.",
    "about_ppi_note": ("Model menggunakan empat siri IHPR (perubahan 12 bulan): pengeluaran tanaman dan haiwan, "
                       "perikanan dan akuakultur, pembuatan makanan, dan produk petroleum bertapis. Papan pemuka "
                       "memaparkan pembuatan makanan sebagai siri utama."),

    # ---- Trend and factors pages (step 7) ---------------------------------------------
    "chart_food_full_title": "Inflasi makanan sejak April 2017 (perubahan tahunan, %)",
    "chart_factors_full_title": "Harga makanan dunia dan harga pengeluar sejak April 2017 (perubahan 12 bulan, %)",
    "fuel_chart_title": "Harga petrol RON95 (turut diuji, RM seliter, mingguan)",
    "usd_chart_title": "Kadar pertukaran USD/MYR (turut diuji, RM bagi 1 USD, purata bulanan)",
    "fuel_series_changed": "siri harga berubah",
    "legend_ron95_general": "RON95 (lajur yang digunakan dalam projek ini)",
    "legend_ron95_budi95": "Harga RON95 BUDI 95",
    "legend_ron95_skps": "Harga RON95 SKPS",
    "legend_usd": "USD/MYR",
    "axis_rm_litre": "RM seliter",
    "axis_rm_usd": "RM bagi 1 USD",
    "fuel_note": ("Pada 30 Sep 2025 harga RON95 dipecahkan: RM2.60 untuk pasaran umum, RM1.99 di bawah subsidi BUDI 95 "
                  "dan RM2.05 di bawah SKPS (data.gov.my). Siri RON95 yang digunakan dalam projek ini mengikut harga "
                  "pasaran umum mulai tarikh itu, jadi sebahagian kenaikannya ialah perubahan pada apa yang diukur oleh "
                  "siri tersebut. Model utama tidak menggunakan harga bahan api."),

    # ---- Food item prices page (step 8) ------------------------------------------------
    "show_button": "Papar",
    "prices_big_title": "{item}: harga median bulanan (RM setiap {unit})",
    "prices_small_title": "Enam barangan utama",
    "partial_marker": "tidak lengkap",
    "hover_n_prices": "{n} harga",
    "axis_rm": "RM",

    # ---- Model performance page (step 9) ----------------------------------------------
    "perf_page_title": "Keputusan pada 23 bulan ujian (Okt 2024 - Ogo 2026)",
    "perf_table_title": "Semua jangka masa dan set input: purata \u00b1 sebaran merentas 5 larian latihan model",
    "set_food_only": "LSTM (inflasi makanan sahaja)",
    "set_fao": "LSTM (+ FAO)",
    "set_ppi": "LSTM (+ perubahan 12 bulan IHPR)",
    "set_fuel_usd": "LSTM (+ bahan api dan USD)",
    "col_role": "Peranan",
    "role_primary": "utama",
    "role_comparison": "perbandingan",
    "role_reference": "rujukan",
    "legend_forecast_primary": "LSTM (FAO dan IHPR), purata 5 larian",
    "legend_spread_band": "sebaran merentas 5 larian latihan model",
    "perf_honest_title": "Apa yang ditunjukkan oleh keputusan",
    "perf_honest_note": ("Sebelum ujian, dalam pengesahan bergulir (tiga tahun latihan), LSTM dengan FAO dan IHPR mempunyai "
                         "ralat paling kecil pada 6, 9 dan 12 bulan ke hadapan, jadi ia dipilih sebagai model utama. Reka "
                         "bentuk ditetapkan sebelum ujian dan tiada apa-apa diubah selepas itu. Dalam ujian akhir, tekaan mudah "
                         "\"sama seperti nilai terakhir\" sama baik atau lebih baik daripada setiap LSTM pada setiap jangka masa, "
                         "dengan satu keputusan yang hampir seri: pada {h} bulan ke hadapan, LSTM inflasi makanan sahaja "
                         "mempunyai MAE yang sedikit lebih kecil ({lstm_mae} berbanding {sal_mae}) tetapi RMSE yang lebih besar "
                         "({lstm_rmse} berbanding {sal_rmse}). Sebab yang mungkin: inflasi makanan agak tenang pada bulan ujian "
                         "(antara {low}% dan {high}%), jadi \"tiada perubahan\" sukar dikalahkan, manakala tahun pengesahan "
                         "merangkumi lonjakan harga 2021-2022 (sehingga {surge}%)."),

    # ---- Model performance: error-by-horizon chart -----------------------------------------
    "perf_metric_label": "Ukuran ralat",
    "metric_mae": "MAE (utama)",
    "metric_rmse": "RMSE",
    "metric_mape": "MAPE (%)",
    "axis_error": "Ralat (lebih rendah lebih baik)",
    "hover_better": "lebih baik daripada sama seperti nilai terakhir sebanyak {diff}",
    "hover_worse": "lebih buruk daripada sama seperti nilai terakhir sebanyak {diff}",
    "hover_equal": "sama dengan tekaan sama seperti nilai terakhir",
    "perf_chart_caption": ("Setiap garis menunjukkan sejauh mana ramalan model berbeza daripada nilai sebenar pada bulan "
                           "ujian (Okt 2024 - Ogos 2026). Lebih rendah lebih baik. Garis putus-putus ialah tekaan mudah "
                           "yang mengulang nilai terakhir. Model hanya berguna jika garisnya berada di bawah garis "
                           "putus-putus."),
    "perf_table_expander": "Tunjuk jadual penuh",

    # ---- About page (step 9) --------------------------------------------------------------
    "about_sources_title": "Sumber",
    "about_sources": ("Inflasi makanan (IHP), Indeks Harga Pengeluar (IHPR), harga bahan api dan PriceCatcher: OpenDOSM / "
                      "data.gov.my. Harga makanan dunia: Indeks Harga Makanan FAO. Kadar pertukaran: kadar harian USD/MYR."),
    "col_expected_change": "Perubahan dijangka",
    "col_usual_error": "Ralat biasa (MAE pada bulan ujian)",
    "col_shown": "Dipaparkan",
    "limit_small_data": ("Data yang sedikit: kira-kira 90 bulan untuk latihan, jadi model mempunyai sedikit contoh untuk "
                         "dipelajari."),
    "limit_calm_test": ("Tempoh ujian agak tenang (inflasi makanan antara {low}% dan {high}%), jadi tekaan mudah \"sama seperti "
                        "nilai terakhir\" sukar dikalahkan."),
    "limit_long_horizons": ("Keputusan untuk 9 dan 12 bulan ke hadapan bergantung pada sedikit titik data dan berbeza-beza "
                            "antara setiap larian latihan model."),
    "limit_fuel": ("Maksud siri harga bahan api berubah dalam tempoh kajian. data.gov.my menyatakan (dalam bahasa Inggeris): "
                   "\"{q1}\" dan \"{q2}\" Harga bahan api hanya digunakan dalam set input \"turut diuji\"; model utama tidak "
                   "menggunakannya."),
    "limit_future": ("Ramalan masa depan ialah langkah berasingan selepas ujian akhir: model yang sama dilatih semula dengan "
                     "semua bulan sehingga Ogos 2026. Ia tidak mengubah sebarang keputusan ujian."),
    "limit_prices": "Harga PriceCatcher untuk makluman sahaja dan tidak pernah digunakan oleh model.",

    "about_prices_note": ("Harga PriceCatcher: harga luar biasa (kurang daripada 0.3 kali atau lebih "
                          "daripada 3 kali median bulanan) dibuang sebelum median dikira. Bulan dengan "
                          "kurang daripada 10 harga tidak dipaparkan. September 2026 tidak lengkap."),
}

# The 5 PriceCatcher groups (labels shown in the item drop-down)
GROUPS = {
    "EN": {"Fresh food": "Fresh food", "Dry goods": "Dry goods", "Packaged goods": "Packaged goods",
           "Drinks": "Drinks", "Milk and baby products": "Milk and baby products"},
    "BM": {"Fresh food": "Barangan segar", "Dry goods": "Barangan kering",
           "Packaged goods": "Barangan berbungkus", "Drinks": "Minuman",
           "Milk and baby products": "Susu dan barangan bayi"},
}

# The 6 card labels
CARDS = {
    "EN": {"Rice": "Rice", "Chicken": "Chicken", "Eggs": "Eggs", "Cooking oil": "Cooking oil",
           "Fish": "Fish", "Vegetables": "Vegetables"},
    "BM": {"Rice": "Beras", "Chicken": "Ayam", "Eggs": "Telur", "Cooking oil": "Minyak masak",
           "Fish": "Ikan", "Vegetables": "Sayur-sayuran"},
}

# Units of the PriceCatcher items: official unit -> text shown
UNITS = {
    "EN": {"1kg": "1 kg", "30 biji": "30 eggs", "10 kg": "10 kg", "5 kg": "5 kg", "5 X 79g": "5 x 79 g",
           "425 g": "425 g", "500 g": "500 g", "100 beg": "100 bags", "200 g": "200 g", "1 liter": "1 litre",
           "650g": "650 g", "850g": "850 g"},
    "BM": {"1kg": "1 kg", "30 biji": "30 biji", "10 kg": "10 kg", "5 kg": "5 kg", "5 X 79g": "5 x 79 g",
           "425 g": "425 g", "500 g": "500 g", "100 beg": "100 uncang", "200 g": "200 g", "1 liter": "1 liter",
           "650g": "650 g", "850g": "850 g"},
}

# Exact wording from https://data.gov.my/data-catalogue/fuelprice (read 9 Oct 2026; see docs/data_notes.md).
# Kept in English in both languages because they are quotes.
FUEL_QUOTES = [
    ("On 10 June 2024, diesel subsidies were removed in Peninsular Malaysia, leading to a discontinuous jump from "
     "RM2.15 to RM3.35 per litre."),
    ("On 30 Sep 2025, the price of RON95 petrol was increased to RM2.60 for the general market, lowered to RM1.99 "
     "(up to a maximum of 300 litres per month) for eligibles individuals under the BUDI 95 subsidy, and maintained at "
     "RM2.05 for commercial vehicles eligible under the Subsidised Petrol Control System (SPCS)."),
]

# "i" information tooltips on the Overview page (exact wording approved by the student).
# Edit the wording here; the keys are used in dashboard_overview.py.
# "food_prices" is kept but not shown while the price cards are hidden (dashboard_settings.SHOW_FOOD_PRICES).
TOOLTIPS = {
    "EN": {
        "latest_forecast": ("The model's estimate of food inflation for the selected month ahead. \"Spread\" shows how much "
                            "the 5 training runs differed. A smaller spread means the runs agreed more."),
        "direction": ("Shows whether food inflation is expected to rise, fall or stay about the same compared with the "
                      "latest month. \"No clear change\" means the expected change is smaller than the model's usual error."),
        "fao": ("Measures world food prices (2014-2016 = 100). A higher value means world food is more expensive. "
                "The 12-month change compares it with the same month last year."),
        "ppi": ("The Producer Price Index for food manufacturing in Malaysia. It shows the prices that food producers "
                "charge before products reach shops."),
        "test_mae": ("The average difference between the model's forecasts and the real values on past test months, in "
                     "percentage points. Lower is better. \"Same as last value\" is a simple guess shown for comparison."),
        "food_chart": ("The white line is actual food inflation. The orange point is the LSTM forecast, with bars showing "
                       "the spread across 5 training runs. The dashed line repeats the last known value."),
        "factors_chart": ("Shows how world food prices (FAO) and Malaysian producer prices (PPI) changed compared with a "
                          "year earlier. These are early signs of cost pressure, not proof of what will happen to food "
                          "inflation."),
        "food_prices": ("Monthly median prices of common food items from PriceCatcher. The small line shows the recent "
                        "trend. These prices are for context only and are not used by the model."),
        "error_table": ("Compares the LSTM with a simple guess that repeats the last value, using MAE, RMSE and MAPE. "
                        "Lower numbers mean smaller errors."),
        "summary": ("A short plain-language summary of the latest value and the forecast. It is for awareness only, "
                    "not financial advice."),
        "perf_chart": ("Compares every model with a simple guess that repeats the last value. Lower lines mean "
                       "smaller errors."),
    },
    "BM": {
        "latest_forecast": ("Anggaran model bagi inflasi makanan untuk bulan hadapan yang dipilih. \"Spread\" menunjukkan "
                            "perbezaan antara 5 kali latihan model. Spread yang kecil bermaksud keputusan lebih konsisten."),
        "direction": ("Menunjukkan sama ada inflasi makanan dijangka naik, turun atau kekal hampir sama berbanding bulan "
                      "terkini. \"Tiada perubahan jelas\" bermaksud perubahan yang dijangka lebih kecil daripada ralat "
                      "biasa model."),
        "fao": ("Mengukur harga makanan dunia (2014-2016 = 100). Nilai lebih tinggi bermaksud makanan dunia lebih mahal. "
                "Perubahan 12 bulan membandingkannya dengan bulan yang sama tahun lepas."),
        "ppi": ("Indeks Harga Pengeluar bagi pembuatan makanan di Malaysia. Ia menunjukkan harga yang dikenakan oleh "
                "pengeluar makanan sebelum produk sampai ke kedai."),
        "test_mae": ("Purata perbezaan antara ramalan model dan nilai sebenar pada bulan ujian lepas, dalam mata peratusan. "
                     "Lebih rendah lebih baik. \"Sama seperti nilai terakhir\" ialah tekaan mudah sebagai perbandingan."),
        "food_chart": ("Garis putih ialah inflasi makanan sebenar. Titik oren ialah ramalan LSTM, dengan bar menunjukkan "
                       "perbezaan antara 5 kali latihan. Garis putus-putus mengulang nilai terakhir yang diketahui."),
        "factors_chart": ("Menunjukkan perubahan harga makanan dunia (FAO) dan harga pengeluar Malaysia (PPI) berbanding "
                          "setahun lepas. Ini tanda awal tekanan kos, bukan bukti apa yang akan berlaku kepada inflasi "
                          "makanan."),
        "food_prices": ("Harga median bulanan bagi barangan makanan biasa daripada PriceCatcher. Garis kecil menunjukkan "
                        "trend terkini. Harga ini sebagai konteks sahaja dan tidak digunakan oleh model."),
        "error_table": ("Membandingkan LSTM dengan tekaan mudah yang mengulang nilai terakhir, menggunakan MAE, RMSE dan "
                        "MAPE. Nombor lebih rendah bermaksud ralat lebih kecil."),
        "summary": ("Ringkasan mudah tentang nilai terkini dan ramalan. Ia untuk makluman awal sahaja, bukan nasihat "
                    "kewangan."),
        "perf_chart": ("Membandingkan setiap model dengan tekaan mudah yang mengulang nilai terakhir. Garis lebih "
                       "rendah bermaksud ralat lebih kecil."),
    },
}

# Short month names for dates such as "Aug 2026" / "Ogo 2026"
MONTHS = {
    "EN": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "BM": ["Jan", "Feb", "Mac", "Apr", "Mei", "Jun", "Jul", "Ogo", "Sep", "Okt", "Nov", "Dis"],
}

TEXT = {"EN": EN, "BM": BM}


def t(key, lang="EN", **values):
    """Text for a key in the chosen language, with {placeholders} filled in."""
    return TEXT[lang][key].format(**values)


def ahead(horizon, lang="EN"):
    """'1 month ahead' / '3 months ahead' (BM: '1 bulan ke hadapan' ...)."""
    return t("ahead_1", lang) if horizon == 1 else t("ahead", lang, horizon=horizon)


def day_label(date, lang="EN"):
    """'2025-09-30' -> '30 Sep 2025' (EN and BM)."""
    year, month, day = str(date)[:10].split("-")
    return f"{int(day)} {MONTHS[lang][int(month) - 1]} {year}"


def month_label(period, lang="EN"):
    """'2026-08' or a pandas Period -> 'Aug 2026' (EN) / 'Ogo 2026' (BM)."""
    year, month = str(period)[:7].split("-")
    return f"{MONTHS[lang][int(month) - 1]} {year}"


# ---- Self-check: same keys and same {placeholders} in both languages ------------------
def _placeholders(text):
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


assert EN.keys() == BM.keys(), f"Keys differ: {set(EN) ^ set(BM)}"
for _key in EN:
    assert _placeholders(EN[_key]) == _placeholders(BM[_key]), f"Placeholders differ for '{_key}'"
assert TOOLTIPS["EN"].keys() == TOOLTIPS["BM"].keys(), "Tooltip keys differ"
for _table in (GROUPS, CARDS, MONTHS, UNITS):
    assert len(_table["EN"]) == len(_table["BM"])
