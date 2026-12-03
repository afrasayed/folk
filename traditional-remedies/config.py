"""Pre-registered configuration for FolkLens backtesting and defaults.

All thresholds and windows are fixed BEFORE running backtests so they are
never tuned to improve results. Every backtest run logs these parameters.
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "db" / "folklens.db"
SCHEMA_PATH = BASE_DIR / "db" / "schema.sql"
SEED_INDICATORS_PATH = BASE_DIR / "data" / "seed_indicators.json"
SEED_REMEDIES_PATH = BASE_DIR / "data" / "seed_remedies.json"
SEED_BIOTIC_COUNTS_PATH = BASE_DIR / "data" / "seed_biotic_counts.json"
SEED_NAKSHATRA_DATES_PATH = BASE_DIR / "data" / "seed_nakshatra_dates.json"
METHOD_DESCRIPTIONS_PATH = BASE_DIR / "data" / "method_descriptions.json"
PROBLEM_CATEGORIES_PATH = BASE_DIR / "data" / "problem_categories.json"
SYMPTOM_SYNONYMS_PATH = BASE_DIR / "data" / "symptom_synonyms.json"
RED_FLAGS_PATH = BASE_DIR / "data" / "red_flags.json"
HOME_CARE_PATH = BASE_DIR / "data" / "home_care.json"
COMMON_NAMES_PATH = BASE_DIR / "data" / "common_names.json"
DISPLAY_OVERRIDES_PATH = BASE_DIR / "data" / "display_overrides.json"
BOOK_EXTRACTS_DIR = BASE_DIR / "data" / "book_extracts"
WEATHER_CACHE_DIR = BASE_DIR / "data" / "weather_cache"

# Pre-registered rainfall & statistical parameters (do not tune post-hoc)
RAIN_DAY_THRESHOLD_MM = 2.5  # IMD standard rainy-day definition (>= 2.5 mm/day)
SIGNIFICANT_RAIN_PERIOD_MIN_DAYS = 1  # Minimum rainy days in a nakshatra/window to count as "rain"
MOON_PHASE_WINDOW_DAYS = 1  # +/- N days around Amavasya / Purnima
DRY_SPELL_MIN_DAYS = 72  # IND_ROHINI_72 dry spell window
BASELINE_COMPARISON_YEARS_MIN = 5  # Minimum years with condition met to report a rate

HOLDOUT_YEARS = 10  # Last N complete years held out for out-of-sample confirmation
DEFAULT_PERIOD_SPLITS = [
    ("1951-1980", 1951, 1980),
    ("1981-present", 1981, None),
]
PERMUTATION_RESAMPLES = 2000
RANDOM_SEED = 42
CONFIDENCE_LEVEL = 0.95
FDR_ALPHA = 0.05

# Open-Meteo historical archive settings
OPEN_METEO_ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
ARCHIVE_START_DATE = "1940-01-01"

# Default reference locations (Karnataka regions + Saurashtra + CRIDA)
DEFAULT_LOCATIONS = {
    "Belagavi, North Interior Karnataka": {
        "lat": 15.8497,
        "lon": 74.4977,
        "region": "north_interior",
    },
    "Dharwad, North Interior Karnataka": {
        "lat": 15.4589,
        "lon": 75.0078,
        "region": "north_interior",
    },
    "Raichur, North Interior Karnataka": {
        "lat": 16.2120,
        "lon": 77.3439,
        "region": "north_interior",
    },
    "Tumakuru, South Interior Karnataka": {
        "lat": 13.3392,
        "lon": 77.1140,
        "region": "south_interior",
    },
    "Sirsi (Uttara Kannada), Malnad": {
        "lat": 14.6195,
        "lon": 74.8354,
        "region": "malnad",
    },
    "Shivamogga, Malnad": {
        "lat": 13.9299,
        "lon": 75.5681,
        "region": "malnad",
    },
    "Junagadh, Saurashtra (GAU)": {
        "lat": 21.5222,
        "lon": 70.4579,
        "region": "saurashtra",
    },
    "Hyderabad, Telangana (CRIDA)": {
        "lat": 17.3850,
        "lon": 78.4867,
        "region": "andhra_pradesh",
    },
}
