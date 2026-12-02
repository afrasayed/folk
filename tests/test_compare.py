"""Tests for the side-by-side Compare view in app/streamlit_app.py."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py"


def _fake_suite(location_name: str, hits: int, total: int, p_val: float | None, p_adj: float | None) -> dict:
    rate = hits / total
    return {
        "IND_ADRA_NEXT3": {
            "indicator_id": "IND_ADRA_NEXT3",
            "location": location_name,
            "region": "north_interior",
            "years_tested": "1940-2016",
            "n_years_possible": 77,
            "n_condition_met": total,
            "n_hits": hits,
            "hit_rate": rate,
            "baseline_hit_rate": 0.883,
            "ci_low": 0.787,
            "ci_high": 0.936,
            "p_value": p_val,
            "p_adjusted": p_adj,
            "rain_threshold_mm": 2.5,
            "window_used": "Adra -> Punarvasu, Pushya, Ashlesha",
            "config_json": {
                "status": "ok",
                "weather_source": "Open-Meteo Historical Weather Archive API",
                "baseline_hit_rate": 0.883,
                "n_years_possible": 77,
                "window_used": "Adra -> Punarvasu, Pushya, Ashlesha",
            },
            "holdout_json": {
                "years_tested": "2017-2026",
                "n_condition_met": 10,
                "n_hits": 9,
                "hit_rate": 0.9,
                "ci_low": 0.596,
                "ci_high": 0.982,
                "status": "ok",
            },
            "period_splits_json": [
                {
                    "period": "1951-1980",
                    "years_tested": "1951-1980",
                    "n_condition_met": 30,
                    "n_hits": 27,
                    "hit_rate": 0.9,
                    "ci_low": 0.744,
                    "ci_high": 0.965,
                    "status": "ok",
                },
                {
                    "period": "1981-present",
                    "years_tested": "1981-2026",
                    "n_condition_met": 44,
                    "n_hits": 37,
                    "hit_rate": 0.841,
                    "ci_low": 0.706,
                    "ci_high": 0.921,
                    "status": "ok",
                },
            ],
            "data_provenance": "real",
        }
    }


def test_compare_tab_renders_two_cards_for_same_indicator_two_locations() -> None:
    def mock_run_suite(location_name: str, *args, **kwargs):
        if "Raichur" in location_name:
            return [_fake_suite(location_name, hits=66, total=75, p_val=1.0, p_adj=1.0)["IND_ADRA_NEXT3"]]
        return [_fake_suite(location_name, hits=77, total=77, p_val=None, p_adj=None)["IND_ADRA_NEXT3"]]

    with patch("core.backtest.run_backtest_suite", side_effect=mock_run_suite):
        at = AppTest.from_file(str(APP_PATH), default_timeout=20).run()

    assert not at.exception

    # Default Compare mode is "Same indicator, two locations" with IND_ADRA_NEXT3,
    # Left=Belagavi, Right=Raichur. Both cards render inside the Compare tab.
    all_markdown = "\n".join(m.value for m in at.markdown)
    all_captions = "\n".join(c.value for c in at.caption)
    all_warnings = "\n".join(w.value for w in at.warning)
    all_info = "\n".join(i.value for i in at.info)

    # Both Belagavi (77 of 77) and Raichur (66 of 75) cards appear
    assert "77 of 77 years" in all_markdown
    assert "66 of 75 years" in all_markdown
    assert "permutation-null baseline:" in all_markdown
    assert "Wilson 95% CI:" in all_markdown
    assert "BH p_adj=" in all_markdown
    assert "1951-1980 (1951-1980):" in all_markdown
    assert "1981-present (1981-2026):" in all_markdown
    assert "Not yet tested" in all_markdown
    assert "Result not distinguishable from chance" in all_warnings
    assert "Regional gridded/station archive data may differ" in all_info
    assert "approximate sidereal (ephem + Lahiri offset)" in all_captions
    assert "real" in all_captions
    assert "institutional_report" in all_captions
