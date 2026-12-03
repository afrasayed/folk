"""Backtester unit and integration tests (using mocked/illustrative data)."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd

from core.backtest import fetch_open_meteo_precipitation, run_backtest_suite
from db.init import fetch_backtest_results, init_db


def _build_illustrative_precip_df(start_year: int = 2000, end_year: int = 2021) -> pd.DataFrame:
    """Create deterministic synthetic daily precipitation marked as illustrative."""
    rows = []
    d = date(start_year, 1, 1)
    end_d = date(end_year, 12, 31)
    while d <= end_d:
        # Even years: rain starts in Adra (late June) and continues through July-Aug.
        # Odd years: dry through July 7 (Adra dry), intermittent rain July 8-Aug 20.
        if d.year % 2 == 0:
            precip = 12.0 if (date(d.year, 6, 22) <= d <= date(d.year, 8, 20)) else 0.0
        else:
            if date(d.year, 7, 8) <= d <= date(d.year, 8, 20) and d.day % 4 == 0:
                precip = 3.0
            else:
                precip = 0.0
        rows.append({"date": d.isoformat(), "precip_mm": precip})
        d += timedelta(days=1)
    return pd.DataFrame(rows)


def test_backtest_adra_and_full_suite_illustrative(tmp_path: Path) -> None:
    db_file = tmp_path / "backtest.db"
    init_db(db_path=db_file, reset=True)

    df = _build_illustrative_precip_df(2000, 2021)
    results = run_backtest_suite(
        location_name="Sirsi (Uttara Kannada), Malnad",
        lat=14.6195,
        lon=74.8354,
        precip_df=df,
        data_provenance="illustrative",
        holdout_years=5,
        period_split=[("2000-2010", 2000, 2010), ("2011-2021", 2011, 2021)],
        n_resamples=200,
        db_path=db_file,
        save_to_db=True,
    )

    by_id = {r["indicator_id"]: r for r in results}
    assert "IND_ADRA_NEXT3" in by_id
    assert "IND_UTTARA_RAIN_RELIABLE" in by_id
    adra = by_id["IND_ADRA_NEXT3"]
    assert adra["region"] == "malnad"
    assert adra["data_provenance"] == "illustrative"
    assert adra["n_condition_met"] >= 5
    assert adra["hit_rate"] is not None
    assert 0.0 <= adra["ci_low"] <= adra["hit_rate"] <= adra["ci_high"] <= 1.0
    assert adra["p_value"] is not None
    assert adra["p_adjusted"] is not None
    assert adra["p_adjusted"] >= adra["p_value"]
    assert adra["config_json"]["rain_threshold_mm"] == 2.5
    assert adra["baseline_hit_rate"] is not None
    assert adra["n_years_possible"] >= adra["n_condition_met"]
    assert adra["window_used"]
    assert adra["holdout_json"] is not None
    assert len(adra["period_splits_json"]) == 2
    assert {sp["period"] for sp in adra["period_splits_json"]} == {"2000-2010", "2011-2021"}

    # Rohini start had 0 rain days in synthetic data -> n_condition_met < 5 -> "not enough data"
    rohini = by_id["IND_ROHINI_72"]
    assert rohini["n_condition_met"] < 5
    assert rohini["config_json"]["status"] == "not enough data"
    assert rohini["hit_rate"] is None
    assert rohini["p_value"] is None

    stored = fetch_backtest_results(db_path=db_file)
    assert len(stored) == len(results)


def test_open_meteo_local_cache(tmp_path: Path) -> None:
    mock_resp = MagicMock()
    mock_resp.url = "https://archive-api.open-meteo.com/v1/archive?mock=1"
    mock_resp.json.return_value = {
        "latitude": 21.5,
        "longitude": 70.5,
        "timezone": "Asia/Kolkata",
        "daily": {
            "time": ["2020-06-22", "2020-06-23"],
            "precipitation_sum": [10.4, 0.0],
        },
    }
    mock_resp.raise_for_status.return_value = None

    with patch("core.backtest.requests.get", return_value=mock_resp) as mock_get:
        df1, meta1 = fetch_open_meteo_precipitation(
            lat=21.5222,
            lon=70.4579,
            start_date="2020-06-22",
            end_date="2020-06-23",
            cache_dir=tmp_path,
        )
        assert mock_get.call_count == 1
        assert meta1["loaded_from_cache"] is False
        assert meta1["data_provenance"] == "real"
        assert len(df1) == 2

        df2, meta2 = fetch_open_meteo_precipitation(
            lat=21.5222,
            lon=70.4579,
            start_date="2020-06-22",
            end_date="2020-06-23",
            cache_dir=tmp_path,
        )
        assert mock_get.call_count == 1  # served from cache
        assert meta2["loaded_from_cache"] is True
        assert len(df2) == 2
