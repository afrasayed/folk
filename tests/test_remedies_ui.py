"""Tests for method description gating, problem categories, synonyms, and Remedies UI."""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path

from streamlit.testing.v1 import AppTest

import config
from app.card import METHOD_FIXED_WARNING, METHOD_LINE_PREFIX, UNREVIEWED_LABEL, format_remedy_card_data
from app.streamlit_app import _sanitize_group2_text
from db.init import fetch_remedies, init_db, load_method_descriptions

_FORBIDDEN_GROUP2_RE = re.compile(
    r"\b("
    r"boil(?:ed|ing|s)?|crush(?:ed|ing|es)?|grind(?:ing|s)?|ground|"
    r"mix(?:ed|ing|es)?|soak(?:ed|ing|s)?|roast(?:ed|ing|s)?|"
    r"fry(?:ing)?|fried|simmer(?:ed|ing|s)?|steep(?:ed|ing|s)?|"
    r"cure[sd]?|curing|treat(?:s|ed|ing|ment)?|relieve[sd]?|relieving"
    r")\b",
    flags=re.IGNORECASE,
)


def _make_sample_remedy(**overrides) -> dict:
    base = {
        "id": "REM_TEST_1",
        "name": "Test plant for cough",
        "plant_or_material": "Test Plant",
        "part": "leaf",
        "use_category": "cough",
        "region": "Goa",
        "region_origin": "textbook",
        "evidence_label": "not_yet_tested",
        "has_safety_risk": 0,
        "serious_condition_flag": 0,
        "name_uncertain": 0,
        "method_description": "Leaves are prepared as a warm infusion in traditional accounts.",
        "evidence_note": "No clinical trial found.",
        "caution_note": "Avoid if allergic.",
        "method_sources": [
            {"citation": "Ethnography of Goa, p. 130", "url": "https://example.com/1"},
            {"citation": "Regional Flora Survey", "url": "https://example.com/2"},
        ],
        "method_checked": 1,
        "evidence_summary": "Recorded in historical ethnography.",
        "safety_note": "Historical record only.",
        "source_type": "historical_ethnography",
        "sources_json": [
            {"citation": "Ethnography of Goa, p. 130", "url": "https://example.com/1"},
            {"citation": "Regional Flora Survey", "url": "https://example.com/2"},
        ],
    }
    base.update(overrides)
    return base


def test_load_method_descriptions_rejects_digits_and_units(tmp_path: Path, caplog) -> None:
    db_file = tmp_path / "test.db"
    init_db(db_path=db_file, reset=True)

    method_file = tmp_path / "method_descriptions.json"
    entries = [
        {
            "plant_or_material": "Coconut",
            "use_category_contains": "headache",
            "method_description": "Boil 2 leaves in 100 ml water.",
            "evidence_note": "Note",
            "caution_note": "Caution",
            "method_sources": [{"citation": "Src A"}, {"citation": "Src B"}],
            "method_checked": True,
        },
        {
            "plant_or_material": "Coconut",
            "use_category_contains": "headache",
            "method_description": "Fresh leaves are placed on the forehead in folk accounts.",
            "evidence_note": "Historical account only.",
            "caution_note": "Consult a doctor if severe.",
            "method_sources": [{"citation": "Src A"}, {"citation": "Src B"}],
            "method_checked": True,
        },
    ]
    method_file.write_text(json.dumps(entries), encoding="utf-8")

    with caplog.at_level(logging.WARNING):
        stats = load_method_descriptions(method_path=method_file, db_path=db_file)

    assert stats["rejected"] == 1
    assert stats["loaded"] >= 1
    assert any("Rejected method_description" in rec.message for rec in caplog.records)

    remedies = fetch_remedies(db_path=db_file)
    coconut = [r for r in remedies if "coconut" in r["plant_or_material"].lower()]
    assert coconut
    assert coconut[0]["method_description"] == "Fresh leaves are placed on the forehead in folk accounts."
    assert coconut[0]["method_checked"] == 1
    assert len(coconut[0]["method_sources"]) == 2


def test_method_gating_and_unreviewed_switch(monkeypatch) -> None:
    monkeypatch.delenv("DEMO_SHOW_UNREVIEWED", raising=False)

    # Without method_checked: never shows method line when switch is off
    unchecked = _make_sample_remedy(method_checked=0)
    card_unchecked = format_remedy_card_data(unchecked)
    assert card_unchecked["show_method"] is False
    assert card_unchecked["method_line"] is None

    # With < 2 sources: never shows method line when switch is off
    one_src = _make_sample_remedy(method_sources=[{"citation": "Only One"}], sources_json=[{"citation": "Only One", "url": ""}])
    card_one_src = format_remedy_card_data(one_src)
    assert card_one_src["show_method"] is False

    # Safety / uncertainty / serious flags block method line
    assert format_remedy_card_data(_make_sample_remedy(has_safety_risk=1))["show_method"] is False
    assert format_remedy_card_data(_make_sample_remedy(name_uncertain=1))["show_method"] is False
    assert format_remedy_card_data(_make_sample_remedy(serious_condition_flag=1))["show_method"] is False

    # Fully checked, >=2 sources, safe: shows method line, sources, and fixed warning
    checked = _make_sample_remedy()
    card_checked = format_remedy_card_data(checked)
    assert card_checked["show_method"] is True
    assert card_checked["is_unreviewed_preview"] is False
    assert card_checked["method_line"] == f"{METHOD_LINE_PREFIX} {checked['method_description']}"
    assert card_checked["method_warning"] == METHOD_FIXED_WARNING
    assert len(card_checked["method_sources"]) >= 2

    # Developer switch ON: shows unreviewed method line with "Draft, not reviewed"
    monkeypatch.setenv("DEMO_SHOW_UNREVIEWED", "1")
    card_preview = format_remedy_card_data(unchecked)
    assert card_preview["show_method"] is True
    assert card_preview["is_unreviewed_preview"] is True
    assert UNREVIEWED_LABEL == "Draft, not reviewed"
    assert card_preview["method_warning"] == METHOD_FIXED_WARNING


def test_group2_sanitizer_removes_digits_and_forbidden_words() -> None:
    raw = "Boil 200 ml, crush and grind, mix or soak to cure, treat, and relieves pain in 2024 p. 127"
    cleaned = _sanitize_group2_text(raw)
    assert not re.search(r"\d", cleaned)
    assert not _FORBIDDEN_GROUP2_RE.search(cleaned)


def _open_remedies_tab() -> AppTest:
    at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py"))
    at.run(timeout=30)
    assert not at.exception
    at.radio(key="nav_page").set_value("Remedies (book)").run(timeout=30)
    assert not at.exception
    return at


def test_all_normalized_problems_render_and_group2_is_clean() -> None:
    syn_data = json.loads(config.SYMPTOM_SYNONYMS_PATH.read_text(encoding="utf-8"))
    all_problems = sorted(syn_data["problems"].keys())

    remedies = fetch_remedies()
    overrides = json.loads(config.DISPLAY_OVERRIDES_PATH.read_text(encoding="utf-8"))
    poisonous_plants = {
        r["plant_or_material"]
        for r in remedies
        if r.get("has_safety_risk") and overrides.get(r["id"]) != "show_with_warning"
    }

    at = _open_remedies_tab()
    for prob in all_problems:
        at.text_input(key="rem_search").set_value("").run(timeout=30)
        at.selectbox(key="rem_problem_select").set_value(prob).run(timeout=30)
        assert not at.exception, f"Exception rendering problem {prob}: {at.exception}"

        # Top notice is visible on every remedies/problem view and "Historical record, not tested" is absent
        infos = "\n".join(i.value for i in at.info)
        assert "Historical or folk records. Not tested treatments, not medical advice." in infos

        all_texts = [m.value for m in at.markdown] + [c.value for c in at.caption]
        joined = "\n".join(all_texts)
        assert "Historical record, not tested" not in joined

        # Non-overridden has_safety_risk plants (e.g. Datura, Jatropha) must never appear
        for p_plant in poisonous_plants:
            assert p_plant not in joined, f"Poisonous plant {p_plant} leaked on {prob}"

        # Check Group 2 rendered cards specifically (lines starting with "Part used:" / "Recorded for:" / "Source:")
        for m in at.markdown:
            val = m.value
            if val.startswith(("Part used:", "Recorded for:", "Source:")):
                assert not re.search(r"\d", val), f"Digit found in Group 2 ({prob}): {val}"
                assert not _FORBIDDEN_GROUP2_RE.search(val), f"Forbidden word in Group 2 ({prob}): {val}"
                assert "as written" not in val.lower()
                assert "book says" not in val.lower()


def test_search_diabetes_and_cancer_and_synonyms() -> None:
    at = _open_remedies_tab()

    # "diabetes" -> "No record found. Not enough data."
    at.text_input(key="rem_search").set_value("diabetes").run(timeout=30)
    assert not at.exception
    warnings = "\n".join(w.value for w in at.warning)
    assert "No record found. Not enough data." in warnings

    # "cancer" -> banner + red flag box only, NO plant record
    at.text_input(key="rem_search").set_value("cancer").run(timeout=30)
    assert not at.exception
    errors = "\n".join(e.value for e in at.error)
    assert "Please see a health worker now. Plant records below are historical only." in errors
    markdowns = "\n".join(m.value for m in at.markdown)
    assert "Get medical help if" in markdowns
    assert "Plants with a described method" not in markdowns
    assert "Other plants recorded for this problem" not in markdowns

    # Alias "flu" -> "No record for flu itself. Showing records for related symptoms:"
    at.text_input(key="rem_search").set_value("flu").run(timeout=30)
    assert not at.exception
    infos = "\n".join(i.value for i in at.info)
    assert "No record for flu itself. Showing records for related symptoms:" in infos


def test_missing_data_files_do_not_crash_remedies_and_find_by_problem(monkeypatch, tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist.json"
    for attr in (
        "COMMON_NAMES_PATH",
        "DISPLAY_OVERRIDES_PATH",
        "PROBLEM_CATEGORIES_PATH",
        "SYMPTOM_SYNONYMS_PATH",
        "RED_FLAGS_PATH",
        "HOME_CARE_PATH",
        "METHOD_DESCRIPTIONS_PATH",
    ):
        with monkeypatch.context() as m:
            m.setattr(config, attr, missing)
            at = _open_remedies_tab()
            assert not at.exception
            if attr != "METHOD_DESCRIPTIONS_PATH":
                infos = "\n".join(i.value for i in at.info)
                assert "This data file is not available yet" in infos

            # Find by problem search also renders without exception
            at.text_input(key="rem_search").set_value("headache").run(timeout=30)
            assert not at.exception


def test_fever_never_returns_alfuli_and_headache_returns_coconut_with_region_all(monkeypatch) -> None:
    monkeypatch.delenv("FOLKLENS_DEV", raising=False)
    at = _open_remedies_tab()

    # Developer info expander must be hidden when FOLKLENS_DEV is not 1
    assert not any(ex.label == "Developer info" for ex in at.expander)
    # Region filter defaults to "All"
    assert at.selectbox(key="rem_region").value == "All"

    # Searching "fever" (even with dropdown set to another problem) never returns Alfuli
    at.selectbox(key="rem_problem_select").set_value("skin_eruptions_infections").run(timeout=30)
    at.text_input(key="rem_search").set_value("fever").run(timeout=30)
    assert not at.exception
    mds = "\n".join(m.value for m in at.markdown)
    caps = "\n".join(c.value for c in at.caption)
    assert "Alfuli" not in mds
    assert "2 records found for Fever" in mds
    assert "using search box" in caps

    # Searching "headache" returns the coconut rows with region All
    at.selectbox(key="rem_problem_select").set_value("(select a problem)").run(timeout=30)
    at.text_input(key="rem_search").set_value("headache").run(timeout=30)
    assert not at.exception
    mds = "\n".join(m.value for m in at.markdown)
    assert "Cocos nucifera (coconut)" in mds
    assert "3 records found for Headache Migraine" in mds

    # Nonsense word shows "No record found" and never falls back to all rows
    at.text_input(key="rem_search").set_value("zxqplm").run(timeout=30)
    assert not at.exception
    warnings = "\n".join(w.value for w in at.warning)
    assert "No record found" in warnings
    assert "Alfuli" not in "\n".join(m.value for m in at.markdown)


def test_common_names_and_dev_expander(monkeypatch, tmp_path: Path) -> None:
    cn_file = tmp_path / "common_names.json"
    cn_file.write_text(
        json.dumps(
            {
                "Paripath (Fumaria vaillantii)": "Indian fumitory",
                "Bael (Aegle marmelos)": None,
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(config, "COMMON_NAMES_PATH", cn_file)
    monkeypatch.setenv("FOLKLENS_DEV", "1")

    at = _open_remedies_tab()
    assert any(ex.label == "Developer info" for ex in at.expander)

    at.text_input(key="rem_search").set_value("fever").run(timeout=30)
    assert not at.exception
    mds = "\n".join(m.value for m in at.markdown)
    caps = "\n".join(c.value for c in at.caption)
    assert "**Indian fumitory**" in mds
    assert "Paripath (Fumaria vaillantii)" in caps
    assert "**Bael (Aegle marmelos)**" in mds


def test_head_lice_sitaphal_override_and_chip_counts() -> None:
    remedies = fetch_remedies()
    cards = [format_remedy_card_data(r) for r in remedies]
    partly_count = sum(1 for c in cards if c["evidence_label"] == "partly_supported")
    seek_count = sum(1 for c in cards if c["serious_condition_flag"])
    assert partly_count == 1
    assert seek_count == 23

    at = _open_remedies_tab()
    at.text_input(key="rem_search").set_value("head lice").run(timeout=30)
    assert not at.exception

    errors = "\n".join(e.value for e in at.error)
    assert "Documented serious eye injury" in errors
    assert "seek medical care for any eye exposure" in errors

    mds = "\n".join(m.value for m in at.markdown)
    caps = "\n".join(c.value for c in at.caption)
    assert "Annona squamosa (Sitaphal / custard apple)" in mds
    assert "Part used: Seed" in mds
    assert "Recorded for: head lice" in mds
    assert "Partly supported" in mds
    assert "Some published evidence exists. This is not advice to use it." in caps
    assert "Historical record, not tested" not in mds
    # Override row must not be counted as hidden
    assert "hidden because" not in caps
