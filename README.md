# FolkLens

FolkLens is a deterministic prototype that tests Indian traditional weather and astronomical farming indicators against historical precipitation archives, and catalogues folk remedies with source-backed evidence labels and safety notes.

## Key Guardrails

1. **No LLM-generated statistics, evidence labels, or medical claims:** All numerical results come from deterministic Python code (`scipy` / `statsmodels` / `numpy`), and evidence labels come directly from SQLite records.
2. **Source traceability:** Every indicator and remedy includes citation metadata (plus URL/DOI where known) and `source_quality` (`primary_study` | `secondary_report` | `opinion`). Items without a published source default to `evidence_label = "not_yet_tested"` and `source_type = "farmer_reported"`.
3. **Remedy safety & no-dosing rule:** Remedies store only practice name, plant/material, part, use category, evidence label, evidence summary, and safety note. Dosing, preparation, and application instructions are never stored or displayed (and `ingest_book.py` strips them and logs a warning if found).
4. **Allowed evidence labels:** `supported`, `partly_supported`, `not_supported`, `not_yet_tested`, `unsafe_or_risky`. `"Not enough data"` is reported when `n_condition_met < 5`.
5. **Strict provenance separation:** Real historical archive numbers (`"real"`) and synthetic/test numbers (`"illustrative"`) are tagged separately and never mixed.

## Project Structure

- `config.py` — Pre-registered thresholds, windows, period splits (`1951-1980` vs `1981-present`), holdout length, and default test coordinates (Belagavi, Dharwad, Raichur, Tumakuru, Sirsi, Shivamogga, Junagadh, Hyderabad).
- `db/schema.sql` & `db/init.py` — SQLite schema (`sources`, `indicators`, `remedies`, `backtest_results`, `biotic_indicator_counts`, `nakshatra_dates`) and seed loader.
- `data/seed_indicators.json` & `data/seed_remedies.json` — Seed indicators, decision rules, and folk remedies.
- `data/seed_biotic_counts.json` — Biotic indicator summary counts (Tirlapur et al., IJTK 2022).
- `data/seed_nakshatra_dates.json` — Seeded approximate dates from Kanani Appendix 1 and The Better India.
- `data/book_extracts/` & `ingest_book.py` — Markdown extract ingestion script for *Ethnography of Goa, Daman and Diu*.
- `core/astro.py` — Lahiri sidereal `sun_nakshatra(date)`, `tithi(date, lat, lon)`, nakshatra comparison table builder (`pyswisseph` when available, `ephem` Lahiri fallback otherwise), and `moon_phase(date)` cross-check via `ephem`.
- `core/backtest.py` — Open-Meteo archive fetcher with local CSV/JSON caching, rule-driven indicator evaluation, Wilson 95% confidence intervals, permutation p-values, Benjamini-Hochberg FDR adjustment, period splits, and last-N-year holdout confirmation.
- `app/card.py` & `app/streamlit_app.py` — Evidence Card UI and Streamlit explorer (indicators, decision rules, remedies, biotic counts, nakshatra comparison table, and `"your own record"` stub).
- `tests/` — Pytest unit and integration tests.

## Setup & Run Steps

### 1. Create virtual environment and install dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

> **Note on `pyswisseph` (Windows):** `pyswisseph` distributes a source tarball without prebuilt Windows Python 3.12 wheels and requires Microsoft Visual C++ 14.0+ Build Tools to compile. If `pyswisseph` is not installed, `core/astro.py` automatically falls back to `ephem` with the standard Lahiri ayanamsa.

### 2. Initialize the SQLite database

```powershell
.\.venv\Scripts\python.exe -m db.init
```

### 3. Ingest book extracts (optional)

```powershell
.\.venv\Scripts\python.exe ingest_book.py
```

### 4. Run unit tests

```powershell
.\.venv\Scripts\python.exe -m pytest -s -v
```

### 5. Run the Open-Meteo archive backtester (CLI)

```powershell
.\.venv\Scripts\python.exe -m core.backtest
```

### 6. Launch the Streamlit app

```powershell
.\.venv\Scripts\streamlit.exe run app\streamlit_app.py
```
