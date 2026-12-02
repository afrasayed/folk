"""Database schema, seed integrity, biotic counts, and nakshatra table tests."""

from __future__ import annotations

from pathlib import Path

from db.init import (
    ALLOWED_EVIDENCE_LABELS,
    fetch_biotic_counts,
    fetch_indicators,
    fetch_nakshatra_dates,
    fetch_remedies,
    get_connection,
    init_db,
)


def test_init_db_loads_seed_and_addendum_data(tmp_path: Path) -> None:
    db_file = tmp_path / "test_folklens.db"
    init_db(db_path=db_file, reset=True)

    indicators = {row["id"]: row for row in fetch_indicators(db_path=db_file)}
    remedies = {row["id"]: row for row in fetch_remedies(db_path=db_file)}

    expected_ind_ids = {
        "IND_ADRA_NEXT3",
        "IND_PUNARVASU_PUSHYA",
        "IND_ROHINI_72",
        "IND_ASHADH_2_5",
        "IND_AMALTAS_45",
        "IND_HOLI_WIND",
        "IND_AKSHAYA_WIND",
        "CRIDA_BIO_PLACEHOLDER",
        "IND_AMAVASYA_RAIN",
        "IND_PURNIMA_RAIN",
        "IND_MALE_NAKSHATRA_SEQUENCE",
        "IND_MAGHA_HUBBA_NORMAL",
        "IND_UTTARA_RAIN_RELIABLE",
        "IND_MRIGASHIRA_ARDRA_DELAY_RAGI",
        "IND_RED_SKY_NO_RAIN",
    }
    assert expected_ind_ids.issubset(indicators.keys())

    # Addendum rule checks
    hubba = indicators["IND_MAGHA_HUBBA_NORMAL"]
    assert hubba["region"] == "malnad"
    assert hubba["testable_from_archive"] is False
    hubba_entry = hubba["rule_json"]["nakshatras"][1]
    assert hubba_entry["nakshatra_name_kannada"] == "Hubba"
    assert hubba_entry["nakshatra_standard"] == "TODO_confirm"

    ragi_rule = indicators["IND_MRIGASHIRA_ARDRA_DELAY_RAGI"]
    assert ragi_rule["entry_kind"] == "decision_rule"
    assert ragi_rule["region"] == "south_interior"
    assert ragi_rule["testable_from_archive"] is False

    uttara = indicators["IND_UTTARA_RAIN_RELIABLE"]
    assert uttara["testable_from_archive"] is True
    assert uttara["source_type"] == "news_feature"

    red_sky = indicators["IND_RED_SKY_NO_RAIN"]
    assert red_sky["region"] == "wayanad_kerala"
    assert red_sky["source_type"] == "peer_reviewed"

    assert {
        "REM_SITAPHAL_LICE",
        "REM_COCONUT_LEAVES_MIGRAINE",
        "REM_COCONUT_FROND_BATH",
        "REM_TENDER_COCONUT_HEADACHE",
    }.issubset(remedies.keys())

    for ind in indicators.values():
        assert ind["evidence_label"] in ALLOWED_EVIDENCE_LABELS
        assert ind["source_citation"]
        if ind["id"] in {"IND_AMAVASYA_RAIN", "IND_PURNIMA_RAIN"}:
            assert ind["source_type"] == "farmer_reported"
            assert ind["evidence_label"] == "not_yet_tested"

    for rem in remedies.values():
        assert rem["evidence_label"] in ALLOWED_EVIDENCE_LABELS
        assert rem["safety_note"]
        if not rem["sources_json"]:
            assert rem["source_type"] == "farmer_reported"
            assert rem["evidence_label"] == "not_yet_tested"

    biotic = {row["taxon_group"]: row["indicator_count"] for row in fetch_biotic_counts(db_file)}
    assert biotic == {"insects": 19, "birds": 17, "animals": 10}

    nak_dates = fetch_nakshatra_dates(db_file)
    assert len(nak_dates) == 29
    assert any(r["source_quality"] == "secondary_report" for r in nak_dates)

    conn = get_connection(db_file)
    try:
        qualities = {
            r[0] for r in conn.execute("SELECT DISTINCT source_quality FROM sources").fetchall()
        }
        assert qualities.issubset({"primary_study", "secondary_report", "opinion"})
    finally:
        conn.close()
