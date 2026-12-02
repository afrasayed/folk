# Changelog

## 0.2.0 — Addendum (Karnataka Regions, Book Ingestion, Period Splits, Nakshatra Table)

### Updated / Added Files
- `db/schema.sql` — Added canonical `region` values (`coastal_karnataka`, `malnad`, `north_interior`, `south_interior`, `goa_konkan`, `national`, etc.), `entry_kind` (`indicator` | `decision_rule`), expanded `source_type` values (`historical_ethnography`, `peer_reviewed`, `news_feature`, `opinion`, `farmer_reported`, `ngo_publication`), `sources.source_quality` (`primary_study` | `secondary_report` | `opinion`), `backtest_results.period_splits_json` & `region`, and new tables `biotic_indicator_counts` and `nakshatra_dates`.
- `db/init.py` — Updated seed loader for `region`, `entry_kind`, `source_quality`, `biotic_indicator_counts`, and `nakshatra_dates`.
- `config.py` — Added `DEFAULT_PERIOD_SPLITS` (`1951-1980`, `1981-present`) and Karnataka default test locations (Belagavi, Dharwad, Raichur, Tumakuru, Sirsi, Shivamogga).
- `data/seed_indicators.json` — Added `IND_MALE_NAKSHATRA_SEQUENCE`, `IND_MAGHA_HUBBA_NORMAL` (`Hubba` -> `TODO_confirm`, `testable_from_archive=false`), `IND_UTTARA_RAIN_RELIABLE`, `IND_MRIGASHIRA_ARDRA_DELAY_RAGI` (`entry_kind="decision_rule"`), and `IND_RED_SKY_NO_RAIN`.
- `data/seed_remedies.json` — Added `region` and `source_quality` metadata.
- `data/seed_biotic_counts.json` — Added Tirlapur et al. (IJTK 2022) counts (`insects: 19`, `birds: 17`, `animals: 10`).
- `data/seed_nakshatra_dates.json` — Seeded Kanani Appendix 1 and Better India approximate nakshatra dates for astronomical comparison.
- `data/book_extracts/README.md` — Created book extract directory and documentation (no fabricated extracts).
- `ingest_book.py` — Markdown extract ingestion script with `historical_ethnography` attribution, `not_yet_tested` default, and dosing/preparation/application stripping with warning logs.
- `core/astro.py` — Added `compute_all_nakshatra_spans` and `build_nakshatra_comparison_rows` with `flag_over_2_days`.
- `core/backtest.py` — Added `nakshatra_occurrence` evaluator (`IND_UTTARA_RAIN_RELIABLE`) and `period_split` evaluation alongside overall results.
- `app/card.py` & `app/streamlit_app.py` — Added decision-rule rendering, period-split display, region filters, custom lat/lon inputs, and Biotic Indicator Counts & Nakshatra Dates Table tabs.
- `tests/test_book_ingest.py` — Tests empty folder README creation and dosing/prep stripping with warning logs.
- `tests/test_db.py`, `tests/test_astro.py`, `tests/test_backtest.py`, `tests/test_card.py` — Expanded test coverage for all addendum items.

## 0.1.0 — Hackathon Prototype (Tasks 1–5)
- Initial SQLite schema, seed data, Lahiri astronomy module, Open-Meteo backtester, Streamlit Evidence Card UI, and unit tests.
