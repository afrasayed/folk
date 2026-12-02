# Changelog

## 0.3.0 — Approved Fixes & Side-by-Side Compare View

### Changed / Added Files
- `core/astro.py` — Labeled fallback method `"approximate sidereal (ephem + Lahiri offset)"`, added `source_quality` support in `build_nakshatra_comparison_rows`, and handled year-boundary wraparound in `compute_all_nakshatra_spans`.
- `db/schema.sql` & `db/init.py` — Added `nakshatra_dates.source_quality` column and loader support.
- `data/seed_biotic_counts.json` — Replaced 404 DOI on Tirlapur et al. (IJTK 2022) with `https://krishi.icar.gov.in/ohs-2.3.1/index.php/record/view/678068`.
- `data/seed_remedies.json` — Updated `J Ethnic Foods (2022)` URL to Table 2 (`.../tables/2`) and fixed Dubawa article title punctuation (`"Can coconut, plantain leaf baths cure headaches?"`).
- `data/seed_indicators.json` — Updated citations/URLs for Kanani (`kanani.pr.pdf`, year left blank), The Better India (Amulya B, 13 Jul 2017, full title & URL), Akshaya Kalpa / Good Food Movement (Harshita Kale, 22 Nov 2025, full title), Deccan Herald (date removed, marked `"unverified: site blocks automated access"`), and added the Better India Pubba note to `IND_MAGHA_HUBBA_NORMAL` while keeping `nakshatra_standard="TODO_confirm"`.
- `data/seed_nakshatra_dates.json` — Added Better India `Magha` (`~17-29 Aug`) and `Uttara Phalguni` (`~13-26 Sep`, `secondary_report`) and transcribed all 27 Kanani Appendix 1 constellations from `kanani.pr.pdf` p. 18.
- `core/backtest.py` — Added permutation-null `baseline_hit_rate`, `n_years_possible`, `rain_threshold_mm`, and `window_used` to backtest results and CLI output.
- `app/card.py` — Added `"Result not distinguishable from chance"` notice when `p_adj >= 0.05`, displayed `baseline_hit_rate`, `n_years_possible`, `window_used`, `"approximate sidereal (ephem + Lahiri offset)"`, `"cached"` status tag, and `key_prefix` support so the same card renderer works side-by-side.
- `app/streamlit_app.py` — Added `"Compare"` tab with 2-column layout, `"Same indicator, two locations"` and `"Any two items"` modes, `@st.cache_data` per `(location, config)` with `save_to_db=False`, cached/fallback handling, and `"Different regions or sources. Do not merge."` notice.
- `README.md` — Updated astronomy fallback note to `"approximate sidereal (ephem + Lahiri offset)"`.
- `tests/test_compare.py` — Added `AppTest` verification for rendering two cards for the same indicator at two locations with all required fields.
- `tests/test_astro.py`, `tests/test_backtest.py`, `tests/test_card.py`, `tests/test_db.py` — Updated assertions for the new fields and 29 `nakshatra_dates` rows.
- `VERIFICATION_REPORT.md` — Appended the 6-site Karnataka backtest results table (`save_to_db=False`).

## 0.2.0 — Addendum (Karnataka Regions, Book Ingestion, Period Splits, Nakshatra Table)
- Added Karnataka/Goa/national regions, `source_type` and `source_quality`, `biotic_indicator_counts`, `nakshatra_dates`, `ingest_book.py`, `period_split` backtesting, and Karnataka default test points.

## 0.1.0 — Hackathon Prototype (Tasks 1–5)
- Initial SQLite schema, seed data, Lahiri astronomy module, Open-Meteo backtester, Streamlit Evidence Card UI, and unit tests.
