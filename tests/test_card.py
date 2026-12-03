"""Tests for Evidence Card formatting and safety/no-dosing rules."""

from __future__ import annotations

from pathlib import Path

from pytest import mark

from app.card import (
    METHOD_FIXED_WARNING,
    METHOD_LINE_PREFIX,
    REGIONAL_CAVEAT,
    format_indicator_card_data,
    format_remedy_card_data,
)
from db.init import fetch_indicators, fetch_remedies, init_db

BOOK_CITATION_P142 = (
    "de Braganca Pereira, A. B. (1940; transl. M. A. Couto, 2008). "
    "Ethnography of Goa, Daman and Diu. Penguin. p. 142"
)

METHOD_TEXT = "The source describes the leaf being prepared in water for the complaint."


def _remedy_with_method(**overrides) -> dict:
    """Return a remedy row that satisfies every method-line gate, with overrides."""
    base = {
        "id": "REM_TEST_METHOD",
        "name": "Test plant (Leaf) for Fever",
        "plant_or_material": "Test plant",
        "part": "Leaf",
        "use_category": "Fever",
        "region": "goa_konkan",
        "region_origin": "Goa, Daman & Diu (Folk Medicine)",
        "evidence_label": "not_yet_tested",
        "has_safety_risk": False,
        "serious_condition_flag": False,
        "name_uncertain": False,
        "method_description": METHOD_TEXT,
        "method_checked": True,
        "evidence_summary": "Historical ethnographic record of a fever complaint.",
        "safety_note": (
            "Historical use is not evidence of efficacy or safety; consult a qualified clinician."
        ),
        "source_type": "historical_ethnography",
        "sources_json": [
            {"citation": BOOK_CITATION_P142, "url": None, "source_quality": "secondary_report"},
            {"citation": "Secondary Ethnographic Survey (1962)", "url": None, "source_quality": "secondary_report"},
        ],
    }
    base.update(overrides)
    return base


def test_indicator_and_remedy_card_formatting(tmp_path: Path) -> None:
    db_file = tmp_path / "card_test.db"
    init_db(db_path=db_file, reset=True)

    indicators = {row["id"]: row for row in fetch_indicators(db_path=db_file)}
    remedies = {row["id"]: row for row in fetch_remedies(db_path=db_file)}

    # Indicator with "not enough data"
    rohini_bt = {
        "n_condition_met": 2,
        "n_hits": None,
        "hit_rate": None,
        "ci_low": None,
        "ci_high": None,
        "p_value": None,
        "p_adjusted": None,
        "years_tested": "1940-2015",
        "rain_threshold_mm": 2.5,
        "data_provenance": "real",
        "config_json": {"status": "not enough data", "weather_source": "Open-Meteo"},
        "holdout_json": None,
    }
    card_rohini = format_indicator_card_data(indicators["IND_ROHINI_72"], rohini_bt)
    assert "Not enough data" in card_rohini["measured_result"]
    assert card_rohini["caveat"] == REGIONAL_CAVEAT
    assert card_rohini["data_provenance"] == "real"

    # Indicator with valid rate
    adra_bt = {
        "n_condition_met": 50,
        "n_hits": 45,
        "hit_rate": 0.90,
        "ci_low": 0.78,
        "ci_high": 0.96,
        "p_value": 0.1200,
        "p_adjusted": 0.2400,
        "years_tested": "1940-2015",
        "rain_threshold_mm": 2.5,
        "data_provenance": "real",
        "config_json": {"status": "ok", "weather_source": "Open-Meteo"},
        "holdout_json": {
            "years_tested": "2016-2025",
            "n_condition_met": 8,
            "n_hits": 7,
            "hit_rate": 0.875,
            "ci_low": 0.53,
            "ci_high": 0.98,
            "status": "ok",
        },
        "period_splits_json": [
            {
                "period": "1951-1980",
                "years_tested": "1951-1980",
                "n_condition_met": 24,
                "n_hits": 20,
                "hit_rate": 0.833,
                "ci_low": 0.64,
                "ci_high": 0.93,
                "status": "ok",
            }
        ],
    }
    card_adra = format_indicator_card_data(indicators["IND_ADRA_NEXT3"], adra_bt)
    assert "45 of 50 years" in card_adra["measured_result"]
    assert "Wilson 95% CI" in card_adra["measured_result"]
    assert card_adra["chance_notice"] == "Result not distinguishable from chance"
    assert "2016-2025" in card_adra["holdout_result"]
    assert len(card_adra["period_splits"]) == 1
    assert "1951-1980" in card_adra["period_splits"][0]

    card_ragi = format_indicator_card_data(indicators["IND_MRIGASHIRA_ARDRA_DELAY_RAGI"], None)
    assert card_ragi["entry_kind"] == "decision_rule"
    assert "decision rule" in card_ragi["measured_result"].lower()

    # Remedies: no dosing/prep/application instructions and safety note present
    sitaphal = format_remedy_card_data(remedies["REM_SITAPHAL_LICE"])
    assert sitaphal["evidence_label"] == "partly_supported"
    assert sitaphal["has_safety_risk"] is True
    assert "eye injury" in sitaphal["safety_note"].lower()
    combined_text = (sitaphal["evidence_summary"] + " " + sitaphal["safety_note"]).lower()
    for forbidden in ("grams", "ml", "boil", "apply", "rub", "paste", "dose", "teaspoon"):
        assert forbidden not in combined_text


def test_method_line_shows_only_when_every_gate_is_true() -> None:
    card = format_remedy_card_data(_remedy_with_method())

    assert card["page"] == "142"
    assert card["show_method"] is True
    assert card["method_line"] == f"{METHOD_LINE_PREFIX} {METHOD_TEXT}"
    # The fixed warning always accompanies a shown method line.
    assert card["method_warning"] == METHOD_FIXED_WARNING


@mark.parametrize(
    "overrides",
    [
        {"method_description": ""},
        {"method_checked": False},
        {"sources_json": [{"citation": BOOK_CITATION_P142.replace("142", "TODO")}]},
        {"has_safety_risk": True},
        {"name_uncertain": True},
        {"serious_condition_flag": True},
    ],
    ids=[
        "empty-description",
        "not-checked",
        "page-todo",
        "safety-risk",
        "name-uncertain",
        "serious-condition",
    ],
)
def test_method_line_hidden_when_any_gate_fails(overrides: dict) -> None:
    card = format_remedy_card_data(_remedy_with_method(**overrides))

    assert card["show_method"] is False
    assert card["method_line"] is None
