# Changelog

## 0.7.3 — Sitaphal Display Override, Chip/Notice Cleanup, & `DISPLAY_OVERRIDES_PATH`

### Changed / Added Files
- `config.py` — Added `DISPLAY_OVERRIDES_PATH = BASE_DIR / "data" / "display_overrides.json"`.
- `data/display_overrides.json` — Created with one entry: `{"REM_SITAPHAL_LICE": "show_with_warning"}` (matched by `plant_or_material` = `Annona squamosa (Sitaphal / custard apple)`).
- `app/streamlit_app.py` — Removed the `"Historical record, not tested"` chip from all cards while keeping `Partly supported` and `Seek medical care`; placed `"Historical or folk records. Not tested treatments, not medical advice."` prominently above results on every Remedies view; wired `data/display_overrides.json` so `show_with_warning` rows render with their stored `safety_note` warning box at the top of the card, common/stored name, part used, `"Recorded for: head lice"`, `"Partly supported"` chip + `"Some published evidence exists. This is not advice to use it."`, stored `evidence_summary`, and source links, without counting them in hidden records.
- `tests/test_remedies_ui.py` — Added `test_head_lice_sitaphal_override_and_chip_counts`, updated missing-file tests to cover all 7 JSON data files, and asserted `"Historical record, not tested"` never appears.
- `CHANGELOG.md` — This entry.

## 0.7.2 — Fix Remedies Problem Filter, Region Default, Dev Expander, & Common Names Wiring

### Changed / Added Files
- `app/streamlit_app.py` — Fixed the Remedies problem filter so neither an empty query nor an unmatched query ever falls back to displaying all rows; search box wins when both search and dropdown are set (with an on-page notice); added `"N records found for <problem>"`; defaulted region filter to `"All"` (covering `goa_konkan` and `national`); moved total/chip/poisonous counts into a collapsed `"Developer info"` expander gated by `FOLKLENS_DEV=1`; updated per-problem hidden-records notice to `"N records for this problem are hidden because the plant is documented as hazardous or could not be identified."`; wired `data/common_names.json` via `_lookup_common_name()` to display common name as card title with stored name beneath (falling back to stored name when missing/null).
- `tests/test_remedies_ui.py` — Added `test_fever_never_returns_alfuli_and_headache_returns_coconut_with_region_all` and `test_common_names_and_dev_expander`.
- `CHANGELOG.md` — This entry.

## 0.7.1 — Config Audit, Safe JSON Loading, & Default Remedies Overview

### Changed / Added Files
- `config.py` — Added `COMMON_NAMES_PATH = BASE_DIR / "data" / "common_names.json"` (`HOME_CARE_PATH` and all other `config.<NAME>` references in `app/` and `core/` were already defined).
- `app/streamlit_app.py` — Hardened `_load_json_safe()` to never crash on missing, empty, or invalid JSON files and to display `"This data file is not available yet"` while keeping the rest of the page working; updated `_sanitize_group2_text()` to also strip `"as written"` and `"book says"`; added default Remedies overview showing total row count, chip counts, hidden-records line, and safe remedy entries.
- `tests/test_remedies_ui.py` — Added `test_missing_data_files_do_not_crash_remedies_and_find_by_problem` verifying no exception when each JSON data file is missing in turn.
- `CHANGELOG.md` — This entry.

## 0.7.0 — Method Descriptions Loader, Developer Preview Switch, & Problem-Category Remedies Layout

### Changed / Added Files
- `db/schema.sql` — Added `evidence_note`, `caution_note`, and `method_sources` columns to `remedies`.
- `config.py` — Added `METHOD_DESCRIPTIONS_PATH`, `PROBLEM_CATEGORIES_PATH`, `SYMPTOM_SYNONYMS_PATH`, `RED_FLAGS_PATH`, and `HOME_CARE_PATH`.
- `db/init.py` — Added `ALTER TABLE` migrations for `evidence_note`, `caution_note`, `method_sources`, `method_description`, and `method_checked`; updated `fetch_remedies()` to return all new fields; added `load_method_descriptions()` (matching by `plant_or_material` and `use_category_contains`, rejecting descriptions containing digits or units with a warning, never editing text) called at the end of `init_db()`.
- `data/method_descriptions.json` — Created empty JSON array (`[]`, no unverified descriptions invented).
- `data/problem_categories.json` — Generated `"draft, needs review"` mapping of all 53 remedy rows to 29 normalized problems (`unmapped=0`).
- `data/symptom_synonyms.json` — Added `"draft, needs review"` synonym mapping from everyday symptom words to the 29 normalized problems.
- `data/red_flags.json` — Added `"curated, needs review"` `"Get medical help if"` red-flag lists per normalized problem.
- `data/home_care.json` — Added `"draft, needs review"` authority home-care guidance for minor problems.
- `app/card.py` — Updated `METHOD_LINE_PREFIX` (`"How it is traditionally described:"`), `METHOD_FIXED_WARNING`, `format_remedy_card_data()`, and `render_method_description()` to enforce `method_checked`, `>= 2` sources, `has_safety_risk = false`, `name_uncertain = false`, and `serious_condition_flag = false`, plus `DEMO_SHOW_UNREVIEWED` preview switch (`"Draft, not reviewed"`), `evidence_note`, `caution_note`, and source links.
- `app/streamlit_app.py` — Replaced the Remedies (book) view with deterministic synonym/problem search, `"No record for <word> itself. Showing records for related symptoms: ..."` alias banner, `"No record found. Not enough data."` + available problems list, structured per-problem layout (heading + disclaimer, `"Get medical help if"`, Group 1 `"Plants with a described method"`, Group 2 `"Other plants recorded for this problem"` sanitized to exclude digits/cooking verbs/`cure`/`treat`/`relieves`, hidden-records line, collapsed `"Home care from health authorities"`), high-risk banner + collapsed groups, and cancer/tumour banner + red-flag box only.
- `tests/test_card.py` — Updated `_remedy_with_method()` to include 2 sources for the method-line gate test.
- `tests/test_remedies_ui.py` — Added tests for `load_method_descriptions()` digit/unit rejection, `method_checked` gating with `DEMO_SHOW_UNREVIEWED` off vs. on, Group 2 text sanitization, all 29 normalized problems rendering without error, `has_safety_risk` exclusion, `"diabetes"` not-found behavior, `"cancer"` no-plant-record rule, and synonym resolution.
- `CHANGELOG.md` — This entry.

## 0.6.0 — Optional `method_description` / `method_checked` on Remedy Cards

### Changed / Added Files
- `db/schema.sql` — Added nullable `method_description TEXT` and `method_checked INTEGER NOT NULL DEFAULT 0` (check 0/1) to `remedies`.
- `db/init.py` — Added `ALTER TABLE` migrations for both new `remedies` columns; `fetch_remedies()` now returns `method_description` (string, default `""`) and `method_checked` (bool).
- `ingest_book.py` — Added `method_description` / `method_checked` to `KNOWN_FRONTMATTER_KEYS`; added `parse_method_description()` which strips the field (with a warning) when it contains a digit, a unit (`mg`, `g`, `ml`, ounce, spoon, cup, drop, minutes, hours, days), a quantity, or cure/treat/relieves wording, and caps it at two sentences; remedy ingestion now stores both fields (`method_checked` stays false unless the extract marks it and the description survived validation).
- `app/card.py` — Added `METHOD_LINE_PREFIX`, `METHOD_FIXED_WARNING`, `_extract_page_value()`, `show_method` / `method_line` / `method_warning` / `page` card fields, and `render_method_description()`; remedy cards (and the shared renderer) show the method line only when description, checked flag, non-`TODO` page, `has_safety_risk = false`, `name_uncertain = false`, and `serious_condition_flag = false` all hold, with the fixed warning line underneath.
- `app/streamlit_app.py` — Imported and called `render_method_description()` on the Remedies (book) page card.
- `tests/test_card.py` — Added method-line gate tests (each failing condition hides the line; shown line always carries the fixed warning).
- `tests/test_book_ingest.py` — Added rejection tests for `method_description` containing numbers/units and a test that a clean description is stored with `method_checked = false`.
- `data/book_extracts/README.md` — Documented the optional `method_description` and `method_checked` front-matter fields and their validation rules.
- `CHANGELOG.md` — This entry.

## 0.5.0 — Book Extract Ingestion, Banner Mutual Exclusivity, & Year-Range Explanations

### Changed / Added Files
- `data/book_extracts/p2_*.md` — Generated 49 book extract markdown files from `gen_book_extracts_part2.py`.
- `db/schema.sql` & `db/init.py` — Added `serious_condition_flag` and `name_uncertain` columns to `remedies` (with lightweight `ALTER TABLE` migration for existing DBs).
- `ingest_book.py` — Added `KNOWN_FRONTMATTER_KEYS` check (warning on unknown keys), `rows_loaded` / `rows_skipped` reporting, and ingestion of `has_safety_risk`, `serious_condition_flag`, and `name_uncertain`.
- `app/card.py` — Enforced mutual exclusivity of `"Test not informative: rain occurred in nearly every year"` (`baseline >= 95%`) vs `"Result not distinguishable from chance"` (`p_adj >= 0.05` or `n/a`), added `"Some published evidence exists. This is not advice to use it."` under `"Partly supported"`, and added exact discovery/split year-range explanation (`77y` vs `76y`) on the card.
- `core/backtest.py` — Added code comments in `_evaluate_period_splits` explaining why `1951-1980` + `1981-2026` total 76 years while discovery `1940-2016` covers 77 years.
- `app/streamlit_app.py` — Updated Home tile to `"N beliefs (M testable)"` computed from SQLite, and added `"Some published evidence exists. This is not advice to use it."` under `"Partly supported"` on Remedies (book).
- `tests/test_compare.py` — Updated assertions for mutually exclusive banners.

## 0.4.0 — Demo-Ready UI & Agricultural Theme
- Added `.streamlit/config.toml`, 5-page navigation, Altair error-bar chart, Demo mode, and plant-grouped Remedies view.

## 0.3.0 — Approved Fixes & Side-by-Side Compare View
- Updated `core/astro.py`, `db/schema.sql`, `db/init.py`, seed JSONs, `core/backtest.py`, `app/card.py`, `app/streamlit_app.py`, `README.md`, `tests/`, and `VERIFICATION_REPORT.md`.

## 0.2.0 — Addendum (Karnataka Regions, Book Ingestion, Period Splits, Nakshatra Table)
- Added Karnataka/Goa/national regions, `source_type` and `source_quality`, `biotic_indicator_counts`, `nakshatra_dates`, `ingest_book.py`, `period_split` backtesting, and Karnataka default test points.

## 0.1.0 — Hackathon Prototype (Tasks 1–5)
- Initial SQLite schema, seed data, Lahiri astronomy module, Open-Meteo backtester, Streamlit Evidence Card UI, and unit tests.
