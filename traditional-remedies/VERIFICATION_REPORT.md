# FolkLens Verification & Audit Report

**Audit Date:** 2026-12-02  
**Scope:** Audit-only verification of the FolkLens repository against the main build prompt and Karnataka/book-ingestion addendum. No source or data files were modified, created, or deleted during this pass other than this report.

---

## STEP 1 — Executed Commands & Real Outputs

### 1a. Initialize Database from Scratch (Temp Copy, Then Deleted)

**Command (PowerShell):**
```powershell
@'
import sqlite3, tempfile
from pathlib import Path
from db.init import init_db

p = Path(tempfile.gettempdir()) / "folklens_audit_step1a.db"
init_db(db_path=p, reset=True)
conn = sqlite3.connect(p)
tables = [
    r[0]
    for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall()
]
print("Tables:", tables)
for t in tables:
    cnt = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f"  {t}: {cnt}")
conn.close()
p.unlink(missing_ok=True)
print("Temp DB deleted:", not p.exists())
'@ | .\.venv\Scripts\python.exe -
```

**Real Output:**
```text
Tables: ['backtest_results', 'biotic_indicator_counts', 'indicators', 'nakshatra_dates', 'remedies', 'sources']
  backtest_results: 0
  biotic_indicator_counts: 3
  indicators: 15
  nakshatra_dates: 8
  remedies: 4
  sources: 13
Temp DB deleted: True
```

---

### 1b. Full Test Suite

**Command:**
```powershell
.\.venv\Scripts\python.exe -m pytest -s -v
```

**Real Output Summary:** **9 passed, 0 failed, 0 skipped** in `39.54s`:
- `tests/test_astro.py::test_sun_nakshatra_transitions_kanani_appendix1` — PASSED
- `tests/test_astro.py::test_tithi_and_moon_phase_crosscheck` — PASSED
- `tests/test_astro.py::test_nakshatra_dates_table_comparison_and_flagging` — PASSED
- `tests/test_backtest.py::test_backtest_adra_and_full_suite_illustrative` — PASSED
- `tests/test_backtest.py::test_open_meteo_local_cache` — PASSED
- `tests/test_book_ingest.py::test_empty_book_extracts_creates_readme_and_ingests_zero` — PASSED
- `tests/test_book_ingest.py::test_book_extract_ingestion_strips_dosing_and_logs_warning` — PASSED
- `tests/test_card.py::test_indicator_and_remedy_card_formatting` — PASSED
- `tests/test_db.py::test_init_db_loads_seed_and_addendum_data` — PASSED

---

### 1c. Astronomy Tests & Sun-Nakshatra Date Comparisons

**Output captured from `pytest -s -v` (`tests/test_astro.py`):**

1. **Kanani Appendix 1 transition comparison (reference year 2003, backend `ephem_lahiri_fallback`):**
```text
[astro backend: ephem_lahiri_fallback]
  Rohini       | expected ~2003-05-25 | actual 2003-05-26 | diff +1d | OK
  Mrigashira   | expected ~2003-06-08 | actual 2003-06-09 | diff +1d | OK
  Adra         | expected ~2003-06-22 | actual 2003-06-23 | diff +1d | OK
  Punarvasu    | expected ~2003-07-06 | actual 2003-07-07 | diff +1d | OK
  Pushya       | expected ~2003-07-20 | actual 2003-07-21 | diff +1d | OK
  Ashlesha     | expected ~2003-08-03 | actual 2003-08-04 | diff +1d | OK
```
Mismatches over 2 days: **none** (all 6 are `+1d`).

2. **`nakshatra_dates` table comparison (reference year 2026):**
```text
[nakshatra_dates comparison table, 2026]
  Kanani Appendix 1  | Mrigashira       | approx=2026-06-08..2026-06-21 | computed=2026-06-09..2026-06-22 | flag>2d=False
  Kanani Appendix 1  | Adra             | approx=2026-06-22..2026-07-05 | computed=2026-06-23..2026-07-06 | flag>2d=False
  Kanani Appendix 1  | Rohini           | approx=None..None | computed=2026-05-26..2026-06-08 | flag>2d=False
  Kanani Appendix 1  | Punarvasu        | approx=None..None | computed=2026-07-07..2026-07-20 | flag>2d=False
  Kanani Appendix 1  | Pushya           | approx=None..None | computed=2026-07-21..2026-08-03 | flag>2d=False
  Kanani Appendix 1  | Ashlesha         | approx=None..None | computed=2026-08-04..2026-08-17 | flag>2d=False
  The Better India   | Magha            | approx=None..None | computed=2026-08-18..2026-08-30 | flag>2d=False
  The Better India   | Uttara Phalguni  | approx=2026-09-13..2026-09-26 | computed=2026-09-14..2026-09-27 | flag>2d=False
```
Note: `pyswisseph` is **not installed** in `.venv` (no MSVC Build Tools 14.0+ on Windows to compile the C extension), so dates were computed using `ephem_lahiri_fallback` rather than `pyswisseph`. Also, `Rohini`, `Punarvasu`, `Pushya`, `Ashlesha` (Kanani) and `Magha` (Better India) have `approx=None..None` in `data/seed_nakshatra_dates.json` because those date ranges were not transcribed from the original sources.

---

### 1d & 1e. Backtester Execution (`IND_ADRA_NEXT3` and `IND_ROHINI_72` at Junagadh)

**Command (PowerShell, `save_to_db=False` to avoid modifying the repo DB):**
```powershell
@'
import json
from core.backtest import run_backtest_suite

suite = run_backtest_suite(
    location_name="Junagadh, Saurashtra (GAU)",
    lat=21.5222,
    lon=70.4579,
    save_to_db=False,
)
by_id = {r["indicator_id"]: r for r in suite}
print(json.dumps(by_id["IND_ADRA_NEXT3"], indent=2))
print(json.dumps(by_id["IND_ROHINI_72"], indent=2))
'@ | .\.venv\Scripts\python.exe -
```

**Real Output — 1d (`IND_ADRA_NEXT3`):**
```json
{
  "indicator_id": "IND_ADRA_NEXT3",
  "location": "Junagadh, Saurashtra (GAU)",
  "region": "saurashtra",
  "lat": 21.5222,
  "lon": 70.4579,
  "years_tested": "1940-2016",
  "n_condition_met": 67,
  "n_hits": 53,
  "hit_rate": 0.7910447761194029,
  "ci_low": 0.6792819349311752,
  "ci_high": 0.8712431481097087,
  "p_value": 0.16941529235382308,
  "p_adjusted": 0.46701649175412296,
  "method": "wilson_95 + permutation_2000 + fdr_bh",
  "rain_threshold_mm": 2.5,
  "config_json": {
    "rain_threshold_mm": 2.5,
    "moon_window_days": 1,
    "dry_spell_days": 72,
    "holdout_years": 10,
    "period_split": [["1951-1980", 1951, 1980], ["1981-present", 1981, null]],
    "n_resamples": 2000,
    "random_seed": 42,
    "confidence_level": 0.95,
    "fdr_alpha": 0.05,
    "status": "ok",
    "weather_source": "Open-Meteo Historical Weather Archive API",
    "extra": {"evaluated_years": 77, "baseline_consequent_rate": 0.7662337662337663}
  },
  "holdout_json": {
    "n_condition_met": 10,
    "n_hits": 10,
    "hit_rate": 1.0,
    "ci_low": 0.7224672001371107,
    "ci_high": 0.9999999999999999,
    "p_value": null,
    "status": "ok",
    "extra": {"evaluated_years": 10, "baseline_consequent_rate": 1.0},
    "years_tested": "2017-2026"
  },
  "period_splits_json": [
    {
      "period": "1951-1980",
      "years_tested": "1951-1980",
      "n_condition_met": 27,
      "n_hits": 22,
      "hit_rate": 0.8148148148148148,
      "ci_low": 0.6330131638145156,
      "ci_high": 0.9181929285702346,
      "p_value": 0.5002498750624688,
      "status": "ok"
    },
    {
      "period": "1981-present",
      "years_tested": "1981-2026",
      "n_condition_met": 40,
      "n_hits": 31,
      "hit_rate": 0.775,
      "ci_low": 0.6249690325768998,
      "ci_high": 0.8768390867645927,
      "p_value": 0.17341329335332334,
      "status": "ok"
    }
  ],
  "data_provenance": "real",
  "run_at": "2026-12-02T06:55:25.989370+00:00"
}
```

**Real Output — 1e (`IND_ROHINI_72`, `< 5` qualifying years):**
```json
{
  "indicator_id": "IND_ROHINI_72",
  "location": "Junagadh, Saurashtra (GAU)",
  "years_tested": "1940-2016",
  "n_condition_met": 1,
  "n_hits": null,
  "hit_rate": null,
  "ci_low": null,
  "ci_high": null,
  "p_value": null,
  "p_adjusted": null,
  "config_json": {
    "status": "not enough data"
  },
  "holdout_json": {
    "n_condition_met": 0,
    "n_hits": null,
    "hit_rate": null,
    "status": "not enough data",
    "years_tested": "2017-2026"
  },
  "period_splits_json": [
    {"period": "1951-1980", "n_condition_met": 0, "hit_rate": null, "status": "not enough data"},
    {"period": "1981-present", "n_condition_met": 1, "hit_rate": null, "status": "not enough data"}
  ]
}
```

---

## STEP 2 — Checklist Summary

| # | Item | Status | Evidence (File & Line Refs) |
|---|---|---|---|
| 1 | Schema tables + addendum `region`, `source_type`, `source_quality` | **PASS** | `db/schema.sql:7-206` (`sources`, `indicators`, `remedies`, `backtest_results`, `biotic_indicator_counts`, `nakshatra_dates`); region CHECK at `db/schema.sql:49-61, 98-110`; source_type CHECK at `db/schema.sql:11-24, 65-78, 124-137`; `sources.source_quality` at `db/schema.sql:25-27`. |
| 2 | Every indicator & remedy has a source or is `farmer_reported` + `not_yet_tested` | **PASS** | Enforced in `db/init.py:151-155, 218-221`. Live DB check confirmed all 15 indicators and 4 remedies satisfy this (`IND_AMAVASYA_RAIN`, `IND_PURNIMA_RAIN`, `REM_COCONUT_LEAVES_MIGRAINE` are `farmer_reported` + `not_yet_tested`). |
| 3 | `evidence_label` only in `{supported, partly_supported, not_supported, not_yet_tested, unsafe_or_risky}` | **PASS** | SQLite CHECK in `db/schema.sql:79-87, 112-120` and `ALLOWED_EVIDENCE_LABELS` in `db/init.py:14-22`. Live DB contains only `not_yet_tested` and `partly_supported`. |
| 4 | Sitaphal row is `partly_supported` with safety note and `has_safety_risk` | **PASS** | `data/seed_remedies.json:3-32` (`evidence_label: "partly_supported"`, `has_safety_risk: true`, `safety_note` cites DOI `10.4103/0301-4738.191514`). |
| 5 | Coconut-leaf-for-migraine is `not_yet_tested`, `farmer_reported`, no sources, medical-assessment safety note | **PASS** | `data/seed_remedies.json:34-49` (`evidence_label: "not_yet_tested"`, `source_type: "farmer_reported"`, `sources_json: []`, `safety_note: "Sudden, severe or unusual headache needs medical assessment."`). |
| 6 | `IND_MAGHA_HUBBA_NORMAL` has `nakshatra_standard = "TODO_confirm"`, not guessed | **PASS** | `data/seed_indicators.json:283-311` (`nakshatra_name_kannada: "Hubba"`, `nakshatra_standard: "TODO_confirm"`, `testable_from_archive: false`). No unconfirmed Kannada nakshatra is mapped. |
| 7 | Scan remedies & book-derived fields for dosing/prep/application | **PASS** | Regex scan found only 2 hits, both in `remedies.name` **practice names**: `REM_COCONUT_FROND_BATH.name` (`"bath"`) and `REM_COCONUT_LEAVES_MIGRAINE.name` (`"Crushed"`, `"ground"`). Zero instructions in `evidence_summary`, `safety_note`, or `sources_json`. |
| 8 | LLM call guardrails (no stats/labels/medical claims; IDs validated) | **PASS (N/A — no LLM calls)** | Repo-wide scan found **zero LLM API calls** (only comment at `app/card.py:4`). All stats/labels come deterministically from SQLite and Python code. |
| 9 | Backtester config thresholds logged; Wilson CI, permutation test, BH, holdout | **PASS** *(with `ephem` fallback caveat)* | Config in `config.py:20-34`, logged in `core/backtest.py:740-753`. Functions: `proportion_confint(..., method="wilson")` (`core/backtest.py:369-371, 430-432, 507-509`), `_permutation_pvalue_binary` (`core/backtest.py:114-133`), `multipletests(..., method="fdr_bh")` (`core/backtest.py:784-789`), holdout split `all_years[:-holdout_years]` / `all_years[-holdout_years:]` (`core/backtest.py:678-683, 711-725`). Caveat: uses `ephem_lahiri_fallback` because `pyswisseph` failed to compile on Windows Python 3.12 (`core/astro.py:16-22, 88-90`). |
| 10 | `n_condition_met < 5` returns `"not enough data"` | **PASS** | `core/backtest.py:351-361, 416-426, 494-504`; `app/card.py:61-62, 81-85, 96-100`. Verified in Step 1e (`IND_ROHINI_72`). |
| 11 | `period_split` exists and reports per-period results | **PASS** | `config.py:27-30`, `_evaluate_period_splits` (`core/backtest.py:573-633`), `app/card.py:94-106, 192-195`. Verified in Step 1d. |
| 12 | Demo numbers labelled `"real"` or `"illustrative"` in UI & data | **PASS** | Schema CHECK `db/schema.sql:161-163`, `core/backtest.py:654-655`, `app/card.py:55, 184-189`, `app/streamlit_app.py:108-113` (`Display numbers with provenance` radio filter). |
| 13 | Book ingestion `ingest_book.py` handles empty dir, strips dosing with warning, no invented entries | **PASS** | `ingest_book.py:60-151, 99-135`; `data/book_extracts/README.md` only. Temp-folder dry run ingested `REM_BOOK_558DD717` with 2 logged warnings stripping `dosage` key and `"Boil ... paste overnight"` sentence; temp dir deleted. |
| 14 | Evidence card UI shows sample size, interval, caveat, label, safety note | **PASS** *(code & unit tests; browser click-through not run)* | `app/card.py:72-76, 173-206, 232-246`; verified by `tests/test_card.py:11-84` and import smoke check. Live browser rendering not verified interactively in this pass. |
| 15 | Voice module checks (Gemini API, confirm match, fallback, no audio, env keys) | **NOT VERIFIED (N/A)** | No voice or audio transcription module exists in the codebase. |

---

## STEP 3 — Citation Check (`sources` Table — All 13 Rows)

| Source ID | Stored Citation & URL | Author | Title | Year | Volume / Issue | Pages | DOI | Notes |
|---|---|---|---|---|---|---|---|---|
| `SRC_dd7705103660` | `Indian J Ophthalmol 2016;64(8):611-3, DOI 10.4103/0301-4738.191514` (`https://doi.org/10.4103/0301-4738.191514`) | unverified in DB (omitted; Crossref confirms Harsha Nagaraja et al.) | unverified in DB (omitted; Crossref confirms *Ocular toxicity by seeds of Annona squamosa (custard apple)*) | **confirmed** (2016) | **confirmed** (64(8)) | **confirmed** (611-3; Crossref page 611) | **confirmed** (`10.4103/0301-4738.191514`, HTTP 200 redirect) | All numeric fields confirmed via Crossref & Ovid redirect. |
| `SRC_73d6c862f966` | `Southeast Asian J Trop Med Public Health 2006;37(3):532-5` (`url: null`) | unverified in DB (omitted; PubMed PMID 17120975 confirms Intaranongpai J et al.) | unverified in DB (omitted; PubMed confirms *Anti-head lice effect of Annona squamosa seeds*) | **confirmed** (2006) | **confirmed** (37(3)) | **confirmed** (532-5) | unverified (none on PubMed) | Year, vol, issue, pages confirmed via PubMed PMID `17120975`. |
| `SRC_a4442873d9ec` | `Recoletos Multidisciplinary Research Journal 2015, Vol 3 No 2` (`url: null`) | unverified in DB (omitted; web search confirms Jellemer M. Benitez) | unverified in DB (omitted; OpenAlex confirms *Effectiveness of Custard Apple (Annona squamosa) Seed Extract in Treating Pediculosis Capitis*) | **confirmed** (2015) | **confirmed** (Vol 3 No 2) | **unverified** (omitted in DB; search says pp. 99–109, OpenAlex says 1–1) | unverified in DB (omitted; OpenAlex shows `10.32871/rmrj1503.02.08`) | Vol 3 No 2 & 2015 confirmed via OpenAlex & USJR. |
| `SRC_0f0955135f9f` | `Dubawa (2024), "Can coconut and plantain leaf baths cure headaches?"` (`https://dubawa.org/can-coconut-and-plantain-leaf-baths-cure-headaches/`) | unverified in DB (omitted; HTML confirms Lilian Adaora Udodi) | **mismatch** (minor: DB `"Can coconut and plantain leaf baths cure headaches?"` vs live HTML `"Can coconut, plantain leaf baths cure headaches?"`) | **confirmed** (2024; `2024-07-27T16:39:27+01:00`) | N/A | N/A | N/A | Direct HTTP 200 check confirmed exact publication timestamp `2024-07-27`. |
| `SRC_68d4fa96c954` | `J Ethnic Foods (2022) review listing ethnomedicinal belief` (`url: null`) | **unverified** | **unverified** | **unverified** (generic 2022; Crossref found `10.1186/s42779-022-00150-7`, but HTML had no `"headache"` or `"tender coconut"` match) | **unverified** | **unverified** | **unverified** | Could not confirm which 2022 *J Ethnic Foods* article mentions tender coconut water for headache. |
| `SRC_46fa13d12a66` | `Deccan Herald, "Malnad: The land that lives by rain, shaped by monsoon wisdom" (6 Aug 2026)` (`url: null`) | **unverified** | **unverified** (not found via `site:deccanherald.com` or exact-title search) | **unverified** (`6 Aug 2026` could not be confirmed online) | N/A | N/A | N/A | Exact title and `6 Aug 2026` date from prompt could not be located on Deccan Herald. |
| `SRC_2e1f6197da66` | `Kanani, "Validation of Traditional Meteorological Principles in Saurashtra", Gujarat Agricultural University` (`url: null`) | **confirmed** (Dr. P. R. Kanani) | **confirmed** (*Validation of Traditional Meteorological Principles in Saurashtra, India*) | **unverified** (omitted in DB) | **unverified** | **unverified** | **unverified** | Confirmed author/title/GAU context via search; exact publication year/proceedings details unverified. |
| `SRC_4702aade6a13` | `CRIDA, "Indigenous Rain Forecasting in Andhra Pradesh" (2008)` (`url: null`) | unverified in DB (omitted; search confirms S. Ravi Shankar et al.) | **confirmed** | **confirmed** (2008) | N/A | **unverified** | **unverified** | CRIDA 2008 bulletin confirmed via search. |
| `SRC_41b3177ff51b` | `Anju & Bonny, Indian Journal of Traditional Knowledge (IJTK) 18(3), 2019` (`url: null`) | **confirmed** (R. Anju & Binoo P. Bonny) | unverified in DB (omitted; search confirms *Indigenous knowledge based abiotic indicators... Wayanad, Kerala, India*) | **confirmed** (2019) | **confirmed** (18(3)) | unverified in DB (omitted; search confirms pp. 565–572) | **unverified** | Confirmed via CORE/search. |
| `SRC_1b8eed08ced9` | `Tirlapur et al., Indian Journal of Traditional Knowledge (IJTK), 2022` (`url: null`) | **confirmed** (Laxmi N. Tirlapur et al.) | unverified in DB (omitted; search confirms *Association of biotic factors with indigenous knowledge of farmers on rainfall predictions*) | **confirmed** (2022) | unverified in DB (omitted; search reports Vol 21(4)) | unverified in DB (omitted; search reports 883–889) | **unverified** (Crossref returned 404 for `10.56042/ijtk.v21i4.37277`) | Authors/journal/year confirmed; DOI could not be verified via Crossref. |
| `SRC_a6d3f82bb9de` | `The Better India, article on Western Ghats monsoon beliefs` (`url: null`) | **unverified** | **unverified** (DB uses placeholder; search found *"How Stories around Monsoons in Western Ghats Connect us to Nature"*) | **unverified** | N/A | N/A | N/A | Topic and Uttara Sep 13–26 reference confirmed via search; exact URL/year not stored in DB. |
| `SRC_ea721fe13567` | `Akshaya Kalpa ragi farming article` (`url: null`) | **unverified** | **unverified** | **unverified** | N/A | N/A | N/A | Exact article URL/title/date not stored and not confirmed directly. |
| `SRC_58090d27cdb7` | `Farmer-reported tradition (no published source located)` (`url: null`) | N/A | N/A | N/A | N/A | N/A | N/A | Intentional placeholder for unsourced farmer-reported rules. |

---

## STEP 4 — Findings & Proposed Fix List

### Failures Ranked by Severity

1. **Medium — `pyswisseph` not active in runtime environment (`ephem_lahiri_fallback` used instead):**  
   Task 3 and Addendum Item 5 specify computing nakshatra dates from `pyswisseph`. On this Windows Python 3.12 machine without MSVC 14.0+ Build Tools, `pyswisseph` could not compile, so `core/astro.py` falls back to `ephem_lahiri_fallback`, and `nakshatra_dates.astro_backend` records `"ephem_lahiri_fallback"`.
2. **Low — Minor title mismatch & missing bibliographic fields in `sources`:**  
   - `SRC_0f0955135f9f` (Dubawa) uses `"and"` instead of `","` in the article title (`"Can coconut, plantain leaf baths cure headaches?"`).
   - Several seed citations lack URLs/DOIs, authors, or page ranges that are publicly verifiable (e.g., PMID `17120975`, DOI `10.32871/rmrj1503.02.08`, Anju & Bonny pp. 565–572, Better India URL).

### Unverified Items

1. **Deccan Herald Malnad article (`IND_MALE_NAKSHATRA_SEQUENCE`, `IND_MAGHA_HUBBA_NORMAL`)**: Exact title `"Malnad: The land that lives by rain, shaped by monsoon wisdom"` and date `(6 Aug 2026)` could not be confirmed online.
2. **`J Ethnic Foods` (2022) headache claim (`REM_TENDER_COCONUT_HEADACHE`)**: The 2022 coconut review located via Crossref (`10.1186/s42779-022-00150-7`) did not match `"headache"` or `"tender coconut"` in its HTML; exact article remains unverified.
3. **`Akshaya Kalpa` ragi article (`IND_MRIGASHIRA_ARDRA_DELAY_RAGI`)**: Exact article URL, title, and publication date unverified.
4. **Incomplete `nakshatra_dates` approximate ranges**: `Rohini`, `Punarvasu`, `Pushya`, `Ashlesha` (Kanani Appendix 1) and `Magha` (The Better India) have `approx_start_date = null` awaiting primary source transcription.
5. **Tirlapur et al. (IJTK 2022) DOI**: `10.56042/ijtk.v21i4.37277` returned HTTP 404 from Crossref API.
6. **Live Streamlit browser interaction & Voice module**: Live browser UI click-through was not executed in this audit; no voice module exists to audit against Item 15.

### Things Noticed Outside Requirements

1. **`IND_ASHADH_2_5` skips Adhika months**: `core/backtest.py:260` excludes `Adhika` lunar months, reducing `evaluated_years` at Junagadh from 77 to 63 in 1940–2016.
2. **`IND_ROHINI_72` uses a precipitation proxy**: Because Open-Meteo daily archive lacks lightning/thunder columns, `core/backtest.py:191-228` tests rain during the first 3 days of Rohini as a proxy.
3. **`IND_ADRA_NEXT3` / `IND_PUNARVASU_PUSHYA` in wet regions (`p_value = None`)**: At Sirsi (Malnad), `n_condition_met == 77 == evaluated_years`, so `_permutation_pvalue_binary` returns `p_value = None` and excludes them from Benjamini-Hochberg adjustment.
4. **`db/init.py` upsert asymmetry**: On `reset=False`, `init_db` updates `remedies.evidence_label` from JSON (`db/init.py:245`) but preserves existing `indicators.evidence_label` (`db/init.py:172-185`).
5. **Extra convenience features**: `config.py` includes `Junagadh` and `Hyderabad` alongside the 6 Karnataka locations; `app/streamlit_app.py` adds custom lat/lon inputs, category/region filters, Biotic Indicator Counts tab, and Nakshatra Dates Comparison tab.

---

### Proposed Fix List (For Approval)

1. **Install `pyswisseph` (or prebuilt wheel / MSVC Build Tools)** and re-run `db/init.py` and `tests/test_astro.py` so `nakshatra_dates.astro_backend` is verified with `"pyswisseph"`.
2. **Update verified citation metadata in `data/seed_remedies.json` & `data/seed_indicators.json`** (only after confirming primary PDFs/URLs):
   - Fix Dubawa title punctuation (`"Can coconut, plantain leaf baths cure headaches?"`) and add author/exact date (`2024-07-27`).
   - Add verified URLs/DOIs/pages for `Southeast Asian J Trop Med Public Health 2006` (PMID `17120975`), `Recoletos Multidisciplinary Research Journal 2015` (`10.32871/rmrj1503.02.08`), `Anju & Bonny 2019` (pp. `565-572`), and `The Better India` article URL.
3. **Confirm or replace the three unverified citations** (`Deccan Herald` 6 Aug 2026 Malnad article, `J Ethnic Foods` 2022 coconut-headache paper, and `Akshaya Kalpa` ragi article) with verified primary URLs/dates, or explicitly flag them in UI as unverified citation metadata.
4. **Transcribe the missing approximate dates into `data/seed_nakshatra_dates.json`** directly from Kanani Appendix 1 (`Rohini`, `Punarvasu`, `Pushya`, `Ashlesha`) and The Better India (`Magha`), plus Kanani's 1996–2003 *Cassia fistula* table in `IND_AMALTAS_45`.
5. **Run a headless/live Streamlit smoke check** (e.g., via browser subagent) to verify interactive Evidence Card rendering end-to-end.


---

## STEP 5 — Karnataka 6-Site Backtest Results (`save_to_db=False` for 5 sites; Belagavi cached)

Pre-registered parameters: `RAIN_DAY_THRESHOLD_MM = 2.5`, `MOON_PHASE_WINDOW_DAYS = 1`, `HOLDOUT_YEARS = 10`, `PERMUTATION_RESAMPLES = 2000`, `RANDOM_SEED = 42`, `data_provenance = "real"` (Open-Meteo Historical Weather Archive API).

| Location | Indicator | Years Tested | n_possible | Hits / Cond Met | Hit Rate | Baseline (Null) | Wilson 95% CI | p_value | p_adjusted | Holdout | 1951-1980 | 1981-present |
|---|---|---|---:|---:|---:|---:|---|---:|---:|---|---|---|
| Belagavi, North Interior Karnataka | `IND_ADRA_NEXT3` | 1940-2016 | 77 | 77/77 | 100.0% | 100.0% | 95.2%–100.0% | n/a | n/a | 10/10 (100.0%) | 30/30 (100.0%) | 46/46 (100.0%) |
| Belagavi, North Interior Karnataka | `IND_AMAVASYA_RAIN` | 1940-2016 | 77 | 376/953 | 39.5% | 39.6% | 36.4%–42.6% | 0.5632 | 0.9387 | 43/122 (35.2%) | 150/371 (40.4%) | 211/568 (37.1%) |
| Belagavi, North Interior Karnataka | `IND_ASHADH_2_5` | 1940-2016 | 66 | 25/52 | 48.1% | 50.0% | 35.1%–61.3% | 0.8231 | 1.0000 | 1/8 (12.5%) | 15/25 (60.0%) | 9/28 (32.1%) |
| Belagavi, North Interior Karnataka | `IND_PUNARVASU_PUSHYA` | 1940-2016 | 77 | 77/77 | 100.0% | 100.0% | 95.2%–100.0% | n/a | n/a | 10/10 (100.0%) | 30/30 (100.0%) | 46/46 (100.0%) |
| Belagavi, North Interior Karnataka | `IND_PURNIMA_RAIN` | 1940-2016 | 77 | 383/952 | 40.2% | 39.6% | 37.2%–43.4% | 0.2649 | 0.6622 | 49/123 (39.8%) | 154/371 (41.5%) | 213/568 (37.5%) |
| Belagavi, North Interior Karnataka | `IND_ROHINI_72` | 1940-2016 | 77 | 0/47 | 0.0% | 0.0% | 0.0%–7.6% | 1.0000 | 1.0000 | not enough data (n=4) | 0/17 (0.0%) | 0/26 (0.0%) |
| Belagavi, North Interior Karnataka | `IND_UTTARA_RAIN_RELIABLE` | 1940-2016 | 77 | 71/77 | 92.2% | 61.5% | 84.0%–96.4% | 0.0005 | 0.0025 | 10/10 (100.0%) | 30/30 (100.0%) | 41/46 (89.1%) |
| Dharwad, North Interior Karnataka | `IND_ADRA_NEXT3` | 1940-2016 | 77 | 75/77 | 97.4% | 97.4% | 91.0%–99.3% | n/a | n/a | 10/10 (100.0%) | 29/30 (96.7%) | 45/46 (97.8%) |
| Dharwad, North Interior Karnataka | `IND_AMAVASYA_RAIN` | 1940-2016 | 77 | 291/953 | 30.5% | 30.5% | 27.7%–33.5% | 0.5122 | 0.8737 | 39/122 (32.0%) | 121/371 (32.6%) | 163/568 (28.7%) |
| Dharwad, North Interior Karnataka | `IND_ASHADH_2_5` | 1940-2016 | 65 | 12/31 | 38.7% | 49.1% | 23.7%–56.2% | 0.9685 | 1.0000 | 3/7 (42.9%) | 9/16 (56.2%) | 5/16 (31.2%) |
| Dharwad, North Interior Karnataka | `IND_PUNARVASU_PUSHYA` | 1940-2016 | 77 | 75/77 | 97.4% | 97.4% | 91.0%–99.3% | n/a | n/a | 10/10 (100.0%) | 29/30 (96.7%) | 45/46 (97.8%) |
| Dharwad, North Interior Karnataka | `IND_PURNIMA_RAIN` | 1940-2016 | 77 | 291/952 | 30.6% | 30.6% | 27.7%–33.6% | 0.5242 | 0.8737 | 41/123 (33.3%) | 117/371 (31.5%) | 163/568 (28.7%) |
| Dharwad, North Interior Karnataka | `IND_ROHINI_72` | 1940-2016 | 77 | 0/37 | 0.0% | 0.0% | 0.0%–9.4% | 1.0000 | 1.0000 | not enough data (n=3) | 0/15 (0.0%) | 0/17 (0.0%) |
| Dharwad, North Interior Karnataka | `IND_UTTARA_RAIN_RELIABLE` | 1940-2016 | 77 | 71/77 | 92.2% | 57.2% | 84.0%–96.4% | 0.0005 | 0.0025 | 10/10 (100.0%) | 27/30 (90.0%) | 44/46 (95.7%) |
| Raichur, North Interior Karnataka | `IND_ADRA_NEXT3` | 1940-2016 | 77 | 66/75 | 88.0% | 88.3% | 78.7%–93.6% | 1.0000 | 1.0000 | 9/10 (90.0%) | 27/30 (90.0%) | 37/44 (84.1%) |
| Raichur, North Interior Karnataka | `IND_AMAVASYA_RAIN` | 1940-2016 | 77 | 253/953 | 26.5% | 26.6% | 23.8%–29.4% | 0.5312 | 0.9297 | 33/122 (27.0%) | 101/371 (27.2%) | 145/568 (25.5%) |
| Raichur, North Interior Karnataka | `IND_ASHADH_2_5` | 1940-2016 | 65 | 11/19 | 57.9% | 49.1% | 36.3%–76.9% | 0.2509 | 0.8617 | not enough data (n=3) | 4/7 (57.1%) | 8/11 (72.7%) |
| Raichur, North Interior Karnataka | `IND_PUNARVASU_PUSHYA` | 1940-2016 | 77 | 73/75 | 97.3% | 97.4% | 90.8%–99.3% | 1.0000 | 1.0000 | 9/10 (90.0%) | 29/30 (96.7%) | 42/44 (95.5%) |
| Raichur, North Interior Karnataka | `IND_PURNIMA_RAIN` | 1940-2016 | 77 | 258/952 | 27.1% | 26.7% | 24.4%–30.0% | 0.3693 | 0.8617 | 39/123 (31.7%) | 96/371 (25.9%) | 154/568 (27.1%) |
| Raichur, North Interior Karnataka | `IND_ROHINI_72` | 1940-2016 | 77 | 0/31 | 0.0% | 0.0% | 0.0%–11.0% | 1.0000 | 1.0000 | not enough data (n=3) | 0/14 (0.0%) | 0/13 (0.0%) |
| Raichur, North Interior Karnataka | `IND_UTTARA_RAIN_RELIABLE` | 1940-2016 | 77 | 70/77 | 90.9% | 55.6% | 82.4%–95.5% | 0.0005 | 0.0035 | 9/10 (90.0%) | 27/30 (90.0%) | 42/46 (91.3%) |
| Tumakuru, South Interior Karnataka | `IND_ADRA_NEXT3` | 1940-2016 | 77 | 67/74 | 90.5% | 90.9% | 81.7%–95.3% | 1.0000 | 1.0000 | 9/10 (90.0%) | 28/30 (93.3%) | 38/44 (86.4%) |
| Tumakuru, South Interior Karnataka | `IND_AMAVASYA_RAIN` | 1940-2016 | 77 | 326/953 | 34.2% | 35.0% | 31.3%–37.3% | 0.7641 | 1.0000 | 42/122 (34.4%) | 129/371 (34.8%) | 190/568 (33.5%) |
| Tumakuru, South Interior Karnataka | `IND_ASHADH_2_5` | 1940-2016 | 65 | 14/24 | 58.3% | 49.2% | 38.8%–75.5% | 0.1899 | 0.6647 | not enough data (n=3) | 6/7 (85.7%) | 8/13 (61.5%) |
| Tumakuru, South Interior Karnataka | `IND_PUNARVASU_PUSHYA` | 1940-2016 | 77 | 74/75 | 98.7% | 98.7% | 92.8%–99.8% | 1.0000 | 1.0000 | 10/10 (100.0%) | 30/30 (100.0%) | 43/44 (97.7%) |
| Tumakuru, South Interior Karnataka | `IND_PURNIMA_RAIN` | 1940-2016 | 77 | 328/952 | 34.5% | 35.0% | 31.5%–37.5% | 0.6867 | 1.0000 | 44/123 (35.8%) | 122/371 (32.9%) | 193/568 (34.0%) |
| Tumakuru, South Interior Karnataka | `IND_ROHINI_72` | 1940-2016 | 77 | 0/47 | 0.0% | 0.0% | 0.0%–7.6% | 1.0000 | 1.0000 | not enough data (n=4) | 0/15 (0.0%) | 0/27 (0.0%) |
| Tumakuru, South Interior Karnataka | `IND_UTTARA_RAIN_RELIABLE` | 1940-2016 | 77 | 75/77 | 97.4% | 67.1% | 91.0%–99.3% | 0.0005 | 0.0035 | 10/10 (100.0%) | 30/30 (100.0%) | 44/46 (95.7%) |
| Sirsi (Uttara Kannada), Malnad | `IND_ADRA_NEXT3` | 1940-2016 | 77 | 77/77 | 100.0% | 100.0% | 95.2%–100.0% | n/a | n/a | 10/10 (100.0%) | 30/30 (100.0%) | 46/46 (100.0%) |
| Sirsi (Uttara Kannada), Malnad | `IND_AMAVASYA_RAIN` | 1940-2016 | 77 | 416/953 | 43.7% | 44.4% | 40.5%–46.8% | 0.7961 | 1.0000 | 50/122 (41.0%) | 166/371 (44.7%) | 238/568 (41.9%) |
| Sirsi (Uttara Kannada), Malnad | `IND_ASHADH_2_5` | 1940-2016 | 66 | 31/63 | 49.2% | 50.0% | 37.3%–61.2% | 0.8771 | 1.0000 | 1/9 (11.1%) | 16/25 (64.0%) | 12/38 (31.6%) |
| Sirsi (Uttara Kannada), Malnad | `IND_PUNARVASU_PUSHYA` | 1940-2016 | 77 | 77/77 | 100.0% | 100.0% | 95.2%–100.0% | n/a | n/a | 10/10 (100.0%) | 30/30 (100.0%) | 46/46 (100.0%) |
| Sirsi (Uttara Kannada), Malnad | `IND_PURNIMA_RAIN` | 1940-2016 | 77 | 432/952 | 45.4% | 44.4% | 42.2%–48.6% | 0.1639 | 0.4098 | 55/123 (44.7%) | 170/371 (45.8%) | 244/568 (43.0%) |
| Sirsi (Uttara Kannada), Malnad | `IND_ROHINI_72` | 1940-2016 | 77 | 0/54 | 0.0% | 0.0% | 0.0%–6.6% | 1.0000 | 1.0000 | not enough data (n=4) | 0/21 (0.0%) | 0/26 (0.0%) |
| Sirsi (Uttara Kannada), Malnad | `IND_UTTARA_RAIN_RELIABLE` | 1940-2016 | 77 | 75/77 | 97.4% | 64.1% | 91.0%–99.3% | 0.0005 | 0.0025 | 10/10 (100.0%) | 30/30 (100.0%) | 44/46 (95.7%) |
| Shivamogga, Malnad | `IND_ADRA_NEXT3` | 1940-2016 | 77 | 77/77 | 100.0% | 100.0% | 95.2%–100.0% | n/a | n/a | 10/10 (100.0%) | 30/30 (100.0%) | 46/46 (100.0%) |
| Shivamogga, Malnad | `IND_AMAVASYA_RAIN` | 1940-2016 | 77 | 345/953 | 36.2% | 35.7% | 33.2%–39.3% | 0.3468 | 0.5780 | 46/122 (37.7%) | 143/371 (38.5%) | 198/568 (34.9%) |
| Shivamogga, Malnad | `IND_ASHADH_2_5` | 1940-2016 | 65 | 17/40 | 42.5% | 49.1% | 28.5%–57.8% | 0.9445 | 1.0000 | 2/6 (33.3%) | 13/19 (68.4%) | 4/20 (20.0%) |
| Shivamogga, Malnad | `IND_PUNARVASU_PUSHYA` | 1940-2016 | 77 | 77/77 | 100.0% | 100.0% | 95.2%–100.0% | n/a | n/a | 10/10 (100.0%) | 30/30 (100.0%) | 46/46 (100.0%) |
| Shivamogga, Malnad | `IND_PURNIMA_RAIN` | 1940-2016 | 77 | 346/952 | 36.3% | 35.7% | 33.3%–39.4% | 0.2869 | 0.5780 | 51/123 (41.5%) | 129/371 (34.8%) | 206/568 (36.3%) |
| Shivamogga, Malnad | `IND_ROHINI_72` | 1940-2016 | 77 | 0/46 | 0.0% | 0.0% | 0.0%–7.7% | 1.0000 | 1.0000 | 0/7 (0.0%) | 0/17 (0.0%) | 0/28 (0.0%) |
| Shivamogga, Malnad | `IND_UTTARA_RAIN_RELIABLE` | 1940-2016 | 77 | 74/77 | 96.1% | 62.4% | 89.2%–98.7% | 0.0005 | 0.0025 | 10/10 (100.0%) | 30/30 (100.0%) | 43/46 (93.5%) |
