"""FolkLens Streamlit prototype application."""

from __future__ import annotations

import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

# Ensure repo root is on sys.path when launched via `streamlit run app/streamlit_app.py`
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config
from app.card import (
    EVIDENCE_BADGES,
    format_remedy_card_data,
    render_chip,
    render_indicator_card,
    render_method_description,
    render_remedy_card,
)
from core.astro import astro_backend
from core.backtest import run_backtest_suite
from db.init import (
    fetch_backtest_results,
    fetch_biotic_counts,
    fetch_indicators,
    fetch_nakshatra_dates,
    fetch_remedies,
    get_connection,
    init_db,
)

PAGES = ["Home", "Check a belief", "Compare", "Remedies (book)", "How it works"]

COMPARE_LOCATION_NAMES = [
    "Belagavi, North Interior Karnataka",
    "Dharwad, North Interior Karnataka",
    "Raichur, North Interior Karnataka",
    "Tumakuru, South Interior Karnataka",
    "Sirsi (Uttara Kannada), Malnad",
    "Shivamogga, Malnad",
    "Junagadh, Saurashtra (GAU)",
]


def _fetch_sources() -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT id, citation, url, type, source_quality, reliability_note FROM sources ORDER BY id"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


@st.cache_data(show_spinner=False)
def _cached_location_backtest(
    location_name: str,
    lat: float,
    lon: float,
    region: str | None,
    rain_threshold_mm: float,
    moon_window_days: int,
    holdout_years: int,
) -> dict[str, dict[str, Any]]:
    """Run and cache backtests per (location, config) with save_to_db=False."""
    rows = run_backtest_suite(
        location_name=location_name,
        lat=lat,
        lon=lon,
        region=region,
        data_provenance="real",
        rain_threshold_mm=rain_threshold_mm,
        moon_window_days=moon_window_days,
        holdout_years=holdout_years,
        save_to_db=False,
    )
    return {r["indicator_id"]: r for r in rows}


def _not_enough_data_fallback(indicator: dict[str, Any], location_name: str, region: str | None) -> dict[str, Any]:
    return {
        "indicator_id": indicator["id"],
        "location": location_name,
        "region": region,
        "years_tested": "unavailable",
        "n_years_possible": 0,
        "n_condition_met": 0,
        "n_hits": None,
        "hit_rate": None,
        "baseline_hit_rate": None,
        "ci_low": None,
        "ci_high": None,
        "p_value": None,
        "p_adjusted": None,
        "rain_threshold_mm": config.RAIN_DAY_THRESHOLD_MM,
        "window_used": "n/a",
        "config_json": {"status": "not enough data", "weather_source": "Cached / Unavailable"},
        "holdout_json": None,
        "period_splits_json": [],
        "data_provenance": "real",
        "is_cached": True,
        "run_at": None,
    }


def _resolve_backtest(
    indicator: dict[str, Any],
    location_name: str,
    provenance_view: str,
    all_backtests: list[dict[str, Any]],
    demo_mode: bool,
) -> tuple[dict[str, Any] | None, str | None]:
    """Return (backtest_dict, friendly_notice) without raising uncaught exceptions."""
    if indicator.get("entry_kind") == "decision_rule" or not indicator.get("testable_from_archive"):
        return None, None

    for row in all_backtests:
        if (
            row["indicator_id"] == indicator["id"]
            and row["location"] == location_name
            and row["data_provenance"] == provenance_view
            and abs(float(row["rain_threshold_mm"]) - config.RAIN_DAY_THRESHOLD_MM) < 1e-9
        ):
            cached_row = dict(row)
            cached_row["is_cached"] = True
            return cached_row, None

    if provenance_view == "illustrative":
        return None, "No illustrative run stored for this location."

    coords = config.DEFAULT_LOCATIONS[location_name]
    if demo_mode:
        # In Demo mode, avoid live network calls; only use local weather cache if already downloaded.
        from core.backtest import _cache_paths

        csv_p, meta_p = _cache_paths(float(coords["lat"]), float(coords["lon"]))
        if not (csv_p.exists() and meta_p.exists()):
            return (
                _not_enough_data_fallback(indicator, location_name, coords.get("region")),
                f"Demo mode (cached only): no local weather cache for {location_name}; showing not enough data.",
            )

    try:
        suite_map = _cached_location_backtest(
            location_name=location_name,
            lat=float(coords["lat"]),
            lon=float(coords["lon"]),
            region=coords.get("region"),
            rain_threshold_mm=config.RAIN_DAY_THRESHOLD_MM,
            moon_window_days=config.MOON_PHASE_WINDOW_DAYS,
            holdout_years=config.HOLDOUT_YEARS,
        )
        res = suite_map.get(indicator["id"])
        if res is not None:
            out = dict(res)
            out["is_cached"] = demo_mode
            return out, None
    except Exception as exc:
        for row in all_backtests:
            if row["indicator_id"] == indicator["id"] and row["location"] == location_name:
                cached_row = dict(row)
                cached_row["is_cached"] = True
                return cached_row, f"Live weather run unavailable ({exc}); showing cached result."
        return (
            _not_enough_data_fallback(indicator, location_name, coords.get("region")),
            f"Live weather run unavailable ({exc}); no cached result found.",
        )

    return _not_enough_data_fallback(indicator, location_name, coords.get("region")), None


def _render_home_page(
    indicators: list[dict[str, Any]],
    remedies: list[dict[str, Any]],
    sources: list[dict[str, Any]],
) -> None:
    st.warning(
        "**Prototype.** Results are for beliefs tested on archive data and are not farming or medical advice."
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        n_beliefs = len(indicators)
        n_testable = sum(1 for ind in indicators if ind.get("testable_from_archive"))
        st.metric("Beliefs in catalog", f"{n_beliefs} beliefs ({n_testable} testable)")
    with c2:
        st.metric("Folk remedies catalogued", len(remedies))
    with c3:
        st.metric("Tracked sources", len(sources))

    st.subheader("How to use FolkLens")
    s1, s2, s3 = st.columns(3)
    with s1:
        with st.container(border=True):
            st.markdown("### 1. Choose a belief")
            st.write("Search traditional rainfall, nakshatra, or tithi beliefs and pick a reference station.")
    with s2:
        with st.container(border=True):
            st.markdown("### 2. See what the data says")
            st.write("Inspect measured hit rates, Wilson 95% intervals, permutation baselines, and period splits.")
    with s3:
        with st.container(border=True):
            st.markdown("### 3. Read the caveats")
            st.write("Review sample sizes, regional limits, and safety notes before drawing any conclusion.")


def _render_check_belief_page(
    indicators: list[dict[str, Any]],
    all_backtests: list[dict[str, Any]],
    provenance_view: str,
    demo_mode: bool,
) -> None:
    st.subheader("Check a belief")

    f1, f2 = st.columns([2, 1])
    with f1:
        query = st.text_input(
            "Search beliefs",
            value="",
            placeholder="Search by keyword (e.g. Adra, Rohini, Ashadh, Uttara, Malnad)...",
            key="check_search",
        )
    with f2:
        selected_loc = st.selectbox(
            "Reference location",
            options=COMPARE_LOCATION_NAMES,
            index=0,
            key="check_location",
        )

    q_lower = query.strip().lower()
    filtered = [
        ind
        for ind in indicators
        if not q_lower
        or q_lower in ind["id"].lower()
        or q_lower in ind["name"].lower()
        or q_lower in ind["belief_text"].lower()
        or q_lower in (ind.get("region") or "").lower()
    ]

    if not filtered:
        st.info("No beliefs matched your search. Clear the search box to see all entries.")
        return

    ind_by_id = {i["id"]: i for i in filtered}
    ind_ids = list(ind_by_id.keys())
    default_idx = ind_ids.index("IND_ADRA_NEXT3") if "IND_ADRA_NEXT3" in ind_ids else 0
    selected_id = st.selectbox(
        "Select belief",
        options=ind_ids,
        index=default_idx,
        format_func=lambda x: f"{x} — {ind_by_id[x]['name']}",
        key="check_indicator",
    )

    ind = ind_by_id[selected_id]
    bt, notice = _resolve_backtest(ind, selected_loc, provenance_view, all_backtests, demo_mode)
    if notice:
        st.info(notice)
    render_indicator_card(ind, bt, key_prefix="chk_")


def _render_compare_page(
    indicators: list[dict[str, Any]],
    remedies: list[dict[str, Any]],
    all_backtests: list[dict[str, Any]],
    provenance_view: str,
    demo_mode: bool,
) -> None:
    st.subheader("Compare")
    st.caption(
        "Compare two records using identical evidence cards. No combined score, ranking, or shared chart is shown."
    )

    mode = st.radio(
        "Comparison mode",
        options=["Same indicator, two locations", "Any two items"],
        horizontal=True,
        key="compare_mode",
    )

    ind_by_id = {i["id"]: i for i in indicators}
    rem_by_id = {r["id"]: r for r in remedies}
    ind_ids = list(ind_by_id.keys())
    rem_ids = list(rem_by_id.keys())

    col_left, col_right = st.columns(2)

    if mode == "Same indicator, two locations":
        default_ind_idx = ind_ids.index("IND_ADRA_NEXT3") if "IND_ADRA_NEXT3" in ind_ids else 0
        shared_ind_id = st.selectbox(
            "Indicator",
            options=ind_ids,
            index=default_ind_idx,
            format_func=lambda x: f"{x} — {ind_by_id[x]['name']}",
            key="compare_shared_ind",
        )
        with col_left:
            loc_left = st.selectbox(
                "Left location",
                options=COMPARE_LOCATION_NAMES,
                index=0,
                key="compare_loc_left",
            )
        with col_right:
            loc_right = st.selectbox(
                "Right location",
                options=COMPARE_LOCATION_NAMES,
                index=2,  # Raichur
                key="compare_loc_right",
            )

        ind = ind_by_id[shared_ind_id]
        left_region = config.DEFAULT_LOCATIONS[loc_left].get("region")
        right_region = config.DEFAULT_LOCATIONS[loc_right].get("region")
        if left_region != right_region:
            st.info("Different regions or sources. Do not merge.")

        with col_left:
            bt_left, notice_l = _resolve_backtest(ind, loc_left, provenance_view, all_backtests, demo_mode)
            if notice_l:
                st.info(notice_l)
            render_indicator_card(ind, bt_left, key_prefix="cmp_l_")
        with col_right:
            bt_right, notice_r = _resolve_backtest(ind, loc_right, provenance_view, all_backtests, demo_mode)
            if notice_r:
                st.info(notice_r)
            render_indicator_card(ind, bt_right, key_prefix="cmp_r_")
        return

    with col_left:
        type_left = st.selectbox("Left item type", ["indicator", "remedy"], key="cmp_type_l")
        if type_left == "indicator":
            id_left = st.selectbox(
                "Left item",
                options=ind_ids,
                index=ind_ids.index("IND_ADRA_NEXT3") if "IND_ADRA_NEXT3" in ind_ids else 0,
                format_func=lambda x: f"{x} — {ind_by_id[x]['name']}",
                key="cmp_item_l_ind",
            )
            loc_left = st.selectbox(
                "Left location",
                options=COMPARE_LOCATION_NAMES,
                index=0,
                key="cmp_any_loc_l",
            )
            item_left = ind_by_id[id_left]
            left_region = config.DEFAULT_LOCATIONS[loc_left].get("region") or item_left.get("region")
        else:
            id_left = st.selectbox(
                "Left item",
                options=rem_ids,
                format_func=lambda x: f"{x} — {rem_by_id[x]['name']}",
                key="cmp_item_l_rem",
            )
            loc_left = None
            item_left = rem_by_id[id_left]
            left_region = item_left.get("region")

    with col_right:
        type_right = st.selectbox("Right item type", ["indicator", "remedy"], key="cmp_type_r")
        if type_right == "indicator":
            id_right = st.selectbox(
                "Right item",
                options=ind_ids,
                index=ind_ids.index("IND_UTTARA_RAIN_RELIABLE")
                if "IND_UTTARA_RAIN_RELIABLE" in ind_ids
                else 0,
                format_func=lambda x: f"{x} — {ind_by_id[x]['name']}",
                key="cmp_item_r_ind",
            )
            loc_right = st.selectbox(
                "Right location",
                options=COMPARE_LOCATION_NAMES,
                index=4,  # Sirsi
                key="cmp_any_loc_r",
            )
            item_right = ind_by_id[id_right]
            right_region = config.DEFAULT_LOCATIONS[loc_right].get("region") or item_right.get("region")
        else:
            id_right = st.selectbox(
                "Right item",
                options=rem_ids,
                format_func=lambda x: f"{x} — {rem_by_id[x]['name']}",
                key="cmp_item_r_rem",
            )
            loc_right = None
            item_right = rem_by_id[id_right]
            right_region = item_right.get("region")

    if left_region != right_region or item_left.get("source_type") != item_right.get("source_type"):
        st.info("Different regions or sources. Do not merge.")

    with col_left:
        if type_left == "indicator":
            bt_left, notice_l = _resolve_backtest(
                item_left, loc_left, provenance_view, all_backtests, demo_mode
            )
            if notice_l:
                st.info(notice_l)
            render_indicator_card(item_left, bt_left, key_prefix="cmp_any_l_")
        else:
            render_remedy_card(item_left, key_prefix="cmp_any_l_")

    with col_right:
        if type_right == "indicator":
            bt_right, notice_r = _resolve_backtest(
                item_right, loc_right, provenance_view, all_backtests, demo_mode
            )
            if notice_r:
                st.info(notice_r)
            render_indicator_card(item_right, bt_right, key_prefix="cmp_any_r_")
        else:
            render_remedy_card(item_right, key_prefix="cmp_any_r_")


def _extract_page(sources: list[dict[str, Any]]) -> str:
    for src in sources:
        m = re.search(r"\bp\.\s*([0-9]+(?:[-–][0-9]+)?)", src.get("citation") or "")
        if m:
            return f"p. {m.group(1)}"
    return "—"


HIGH_RISK_PROBLEMS = {
    "cancer_tumour",
    "malaria",
    "cholera",
    "pneumonia",
    "syphilis",
    "haemorrhage_bleeding",
    "smallpox_measles",
}

_GROUP2_FORBIDDEN_RE = re.compile(
    r"\b("
    r"boil(?:ed|ing|s)?|crush(?:ed|ing|es)?|grind(?:ing|s)?|ground|"
    r"mix(?:ed|ing|es)?|soak(?:ed|ing|s)?|roast(?:ed|ing|s)?|"
    r"fry(?:ing)?|fried|simmer(?:ed|ing|s)?|steep(?:ed|ing|s)?|"
    r"cure[sd]?|curing|treat(?:s|ed|ing|ment)?|relieve[sd]?|relieving|"
    r"as\s+written|book\s+says"
    r")\b",
    flags=re.IGNORECASE,
)


def _load_json_safe(path: Path) -> dict[str, Any]:
    if not path.exists():
        st.info(f"This data file is not available yet ({path.name}).")
        return {}
    try:
        raw = path.read_text(encoding="utf-8").strip()
        if not raw:
            st.info(f"This data file is not available yet ({path.name}).")
            return {}
        data = json.loads(raw)
    except Exception:
        st.info(f"This data file is not available yet ({path.name}).")
        return {}
    if not data or not isinstance(data, dict):
        st.info(f"This data file is not available yet ({path.name}).")
        return {}
    return data


def _format_problem_label(problem_key: str) -> str:
    return problem_key.replace("_", " ").title()


def _sanitize_group2_text(text: str) -> str:
    """Strip digits, cooking verbs, 'cure', 'treat', 'relieves', 'as written', and 'book says'."""
    cleaned = re.sub(r"\d+", "", text or "")
    cleaned = _GROUP2_FORBIDDEN_RE.sub("", cleaned)
    cleaned = re.sub(r"\(\s*\)", "", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    cleaned = re.sub(r"\s+([,.;:?!])", r"\1", cleaned)
    return cleaned.strip(" ,;:-")


def _sanitize_group2_sources(sources: list[dict[str, Any]], source_type: str) -> str:
    if not sources:
        return _sanitize_group2_text(source_type.replace("_", " "))
    parts = []
    for src in sources:
        cite = _sanitize_group2_text(src.get("citation") or "")
        if cite:
            parts.append(cite)
    return "; ".join(parts) if parts else _sanitize_group2_text(source_type.replace("_", " "))


def _resolve_problem_query(
    query: str,
    synonyms_map: dict[str, list[str]],
    all_problems: list[str],
) -> tuple[list[str], bool]:
    """Match a user query to normalized problems using synonyms (no LLM).

    Returns (matched_problem_keys, matched_via_alias).
    """
    q = query.strip().lower()
    if not q:
        return [], False

    # 1. Direct match on normalized key or its human label
    direct: list[str] = []
    q_under = q.replace(" ", "_")
    for prob in all_problems:
        if q == prob.lower() or q_under == prob.lower() or q == prob.replace("_", " ").lower():
            direct.append(prob)
    if direct:
        return direct, False

    # 2. Exact alias match in symptom_synonyms.json
    exact_alias: list[str] = []
    for prob in all_problems:
        aliases = [a.lower() for a in synonyms_map.get(prob, [])]
        if q in aliases:
            exact_alias.append(prob)
    if exact_alias:
        return exact_alias, True

    # 3. Substring match on aliases or problem keys
    partial: list[str] = []
    for prob in all_problems:
        aliases = [a.lower() for a in synonyms_map.get(prob, [])]
        if any(q in alias or alias in q for alias in aliases if len(alias) >= 3):
            partial.append(prob)
    if partial:
        return partial, True

    return [], False


def _lookup_common_name(plant_or_material: str, common_names_map: dict[str, Any]) -> str | None:
    """Return curated common name for plant_or_material, or None if missing/null."""
    if not common_names_map:
        return None
    mapping = common_names_map.get("common_names") if isinstance(common_names_map.get("common_names"), dict) else common_names_map
    val = mapping.get(plant_or_material)
    if val is None:
        return None
    text = str(val).strip()
    return text or None


def _render_problem_section(
    problem_key: str,
    remedies_for_problem: list[dict[str, Any]],
    red_flags_map: dict[str, list[str]],
    home_care_map: dict[str, dict[str, str]],
    common_names_map: dict[str, Any] | None = None,
    display_overrides_map: dict[str, Any] | None = None,
) -> None:
    """Render structured problem layout (a-f) with high-risk and cancer rules."""
    label = _format_problem_label(problem_key)
    is_high_risk = problem_key in HIGH_RISK_PROBLEMS

    if is_high_risk:
        st.error(
            "**Please see a health worker now. Plant records below are historical only.**"
        )

    # a. Heading + fixed historical disclaimer + record count
    st.markdown(f"### {label}")
    st.caption("Historical or folk records. Not tested treatments, not medical advice.")
    rec_noun = "record" if len(remedies_for_problem) == 1 else "records"
    st.markdown(f"**{len(remedies_for_problem)} {rec_noun} found for {label}**")

    # b. "Get medical help if" box from data/red_flags.json (omit if empty/none)
    flags = [f for f in red_flags_map.get(problem_key, []) if f and f.strip()]
    if flags:
        with st.container(border=True):
            st.markdown("**Get medical help if**")
            for flag in flags:
                st.markdown(f"- {flag}")

    # Cancer / tumour special rule: show ONLY banner and red-flag box, NO plant record
    if problem_key == "cancer_tumour":
        return

    group1_cards: list[dict[str, Any]] = []
    group2_cards: list[tuple[dict[str, Any], bool]] = []
    hidden_count = 0

    ov_raw = display_overrides_map or {}
    ov_dict = ov_raw.get("overrides") if isinstance(ov_raw.get("overrides"), dict) else ov_raw

    for rem in remedies_for_problem:
        card = format_remedy_card_data(rem)
        is_override = ov_dict.get(rem["id"]) == "show_with_warning"
        if (card["has_safety_risk"] or card["name_uncertain"]) and not is_override:
            hidden_count += 1
            continue
        if card["show_method"] and not is_override:
            group1_cards.append(card)
        else:
            group2_cards.append((card, is_override))

    def _render_card_title(stored_name: str) -> None:
        common = _lookup_common_name(stored_name, common_names_map or {})
        if common and common.lower() != stored_name.lower():
            st.markdown(f"**{common}**")
            st.caption(stored_name)
        else:
            st.markdown(f"**{stored_name}**")

    def _render_card_chips(card: dict[str, Any]) -> str:
        chips_html = ""
        if card["evidence_label"] != "not_yet_tested":
            chips_html += render_chip(card["evidence_label_display"], card["label_color"])
        if card["serious_condition_flag"]:
            chips_html += render_chip("Seek medical care", "#9A5B00")
        return chips_html

    def _render_group1_body() -> None:
        if not group1_cards:
            st.caption("No plants with a reviewed method description for this problem.")
            return
        for card in group1_cards:
            with st.container(border=True):
                _render_card_title(card["plant_or_material"])
                chips_html = _render_card_chips(card)
                if chips_html:
                    st.markdown(chips_html, unsafe_allow_html=True)
                if card["evidence_label"] == "partly_supported":
                    st.caption("Some published evidence exists. This is not advice to use it.")
                st.caption(
                    f"Part used: `{card['part']}` · Region: `{card['region'] or 'unspecified'}`"
                )
                render_method_description(card)

    def _render_group2_body() -> None:
        if not group2_cards:
            st.caption("No other plant records for this problem.")
            return
        for card, is_override in group2_cards:
            with st.container(border=True):
                if is_override:
                    st.error(f"**Safety warning:** {card['safety_note']}")
                    _render_card_title(card["plant_or_material"])
                    chips_html = _render_card_chips(card)
                    if chips_html:
                        st.markdown(chips_html, unsafe_allow_html=True)
                    if card["evidence_label"] == "partly_supported":
                        st.caption("Some published evidence exists. This is not advice to use it.")
                    st.markdown(f"Part used: {card['part']}")
                    st.markdown(f"Recorded for: {card['use_category'].lower()}")
                    st.markdown(f"**Evidence note:** {card['evidence_summary']}")
                    if card["sources"]:
                        st.markdown("**Sources:**")
                        for src in card["sources"]:
                            cite = src.get("citation") or ""
                            url = src.get("url")
                            if url:
                                st.markdown(f"- [{cite}]({url})")
                            elif cite:
                                st.markdown(f"- {cite}")
                    st.markdown(f"Region: {card['region'] or 'unspecified'}")
                    continue

                stored_name = _sanitize_group2_text(card["plant_or_material"])
                part_used = _sanitize_group2_text(card["part"])
                recorded_for = _sanitize_group2_text(card["use_category"])
                region_txt = _sanitize_group2_text(card["region"] or "unspecified")
                source_line = _sanitize_group2_sources(card["sources"], card["source_type"])

                _render_card_title(stored_name)
                chips_html = _render_card_chips(card)
                if chips_html:
                    st.markdown(chips_html, unsafe_allow_html=True)
                if card["evidence_label"] == "partly_supported":
                    st.caption("Some published evidence exists. This is not advice to use it.")
                st.markdown(f"Part used: {part_used}")
                st.markdown(f"Recorded for: {recorded_for}")
                st.markdown(f"Source: {source_line}")
                st.markdown(f"Region: {region_txt}")

    # c. Group 1 "Plants with a described method"
    if is_high_risk:
        with st.expander(f"Plants with a described method ({len(group1_cards)})", expanded=False):
            _render_group1_body()
    else:
        st.markdown("#### Plants with a described method")
        _render_group1_body()

    # d. Group 2 "Other plants recorded for this problem"
    if is_high_risk:
        with st.expander(f"Other plants recorded for this problem ({len(group2_cards)})", expanded=False):
            _render_group2_body()
    else:
        st.markdown("#### Other plants recorded for this problem")
        _render_group2_body()

    # e. Hidden-records line for THIS problem
    if hidden_count > 0:
        if hidden_count == 1:
            st.caption(
                "1 record for this problem is hidden because the plant is documented as hazardous or could not be identified."
            )
        else:
            st.caption(
                f"{hidden_count} records for this problem are hidden because the plant is documented as hazardous or could not be identified."
            )

    # f. Collapsed "Home care from health authorities" when present
    hc = home_care_map.get(problem_key)
    if hc and hc.get("guidance"):
        with st.expander("Home care from health authorities", expanded=False):
            if hc.get("authority"):
                st.caption(f"Source: {hc['authority']}")
            st.write(hc["guidance"])


def _render_remedies_page(remedies: list[dict[str, Any]]) -> None:
    st.subheader("Remedies (book & folk records)")
    st.info("Historical or folk records. Not tested treatments, not medical advice.")

    prob_data = _load_json_safe(config.PROBLEM_CATEGORIES_PATH)
    syn_data = _load_json_safe(config.SYMPTOM_SYNONYMS_PATH)
    red_flags_data = _load_json_safe(config.RED_FLAGS_PATH)
    home_care_data = _load_json_safe(config.HOME_CARE_PATH)
    common_names_data = _load_json_safe(config.COMMON_NAMES_PATH)
    display_overrides_data = _load_json_safe(config.DISPLAY_OVERRIDES_PATH)

    synonyms_map: dict[str, list[str]] = syn_data.get("problems") or {}
    red_flags_map: dict[str, list[str]] = red_flags_data.get("red_flags") or {}
    home_care_map: dict[str, dict[str, str]] = home_care_data.get("home_care") or {}

    remedy_by_id = {r["id"]: r for r in remedies}
    problem_to_remedies: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for mapping in prob_data.get("mappings") or []:
        rem = remedy_by_id.get(mapping.get("remedy_id", ""))
        if rem is None:
            continue
        for prob in mapping.get("problems") or []:
            problem_to_remedies[prob].append(rem)

    all_problems = sorted(set(synonyms_map.keys()) | set(problem_to_remedies.keys()))

    f1, f2, f3 = st.columns([2, 1.5, 1])
    with f1:
        raw_q = st.text_input(
            "Search a symptom or problem",
            value="",
            placeholder="e.g. headache, cough, skin rash, malaria, flu...",
            key="rem_search",
        ).strip()
    with f2:
        problem_options = ["(select a problem)"] + all_problems
        sel_prob = st.selectbox(
            "Or browse by problem",
            problem_options,
            format_func=lambda p: p if p.startswith("(") else _format_problem_label(p),
            key="rem_problem_select",
        )
    with f3:
        regions = ["All"] + sorted({r["region"] for r in remedies if r.get("region")})
        sel_reg = st.selectbox("Filter by region", regions, key="rem_region")

    if os.getenv("FOLKLENS_DEV", "").strip() == "1":
        chip_counts: dict[str, int] = defaultdict(int)
        for rem in remedies:
            card = format_remedy_card_data(rem)
            is_hist = (
                card["evidence_label"] == "not_yet_tested"
                or card["source_type"] == "historical_ethnography"
            )
            ev_chip = "Historical record, not tested" if is_hist else card["evidence_label_display"]
            chip_counts[ev_chip] += 1
            if card["serious_condition_flag"]:
                chip_counts["Seek medical care"] += 1
            if card["has_safety_risk"]:
                chip_counts["Source says poisonous. Do not use"] += 1
            if card["name_uncertain"]:
                chip_counts["Name uncertain in source"] += 1
        with st.expander("Developer info", expanded=False):
            st.markdown(f"**Total remedy rows:** {len(remedies)}")
            if chip_counts:
                summary_parts = [f"{k}: {v}" for k, v in sorted(chip_counts.items())]
                st.caption("Chip counts — " + " · ".join(summary_parts))

    if raw_q and sel_prob != "(select a problem)":
        st.caption("Both search box and browse dropdown are set; using search box.")

    if raw_q:
        matched_problems, via_alias = _resolve_problem_query(raw_q, synonyms_map, all_problems)
        if not matched_problems:
            st.warning("No record found. Not enough data.")
            avail_labels = ", ".join(_format_problem_label(p) for p in all_problems)
            st.caption(f"Available problems: {avail_labels}")
            return
        if via_alias:
            related_str = ", ".join(_format_problem_label(p) for p in matched_problems)
            st.info(
                f"No record for {raw_q} itself. Showing records for related symptoms: {related_str}"
            )
        target_problems = matched_problems[:1]
    elif sel_prob != "(select a problem)":
        target_problems = [sel_prob]
    else:
        st.caption("Search a symptom or choose a problem from the dropdown to view records.")
        return

    for prob in target_problems:
        items = problem_to_remedies.get(prob, [])
        if sel_reg != "All":
            items = [r for r in items if r.get("region") == sel_reg]
        _render_problem_section(
            prob,
            items,
            red_flags_map,
            home_care_map,
            common_names_map=common_names_data,
            display_overrides_map=display_overrides_data,
        )


def _render_how_it_works_page(sources: list[dict[str, Any]]) -> None:
    st.subheader("How it works")

    st.markdown(
        """
**1. Where the data comes from**
- Daily historical precipitation (`1940–present`) from the **Open-Meteo Historical Weather Archive API**, cached locally in `data/weather_cache/`.
- Solar nakshatra and lunar tithi dates computed deterministically using **`approximate sidereal (ephem + Lahiri offset)`**.
- Published agricultural studies, news features, fact-checks, and historical ethnography records stored in SQLite (`db/folklens.db`).

**2. How a belief is tested**
- **Condition:** Years or lunar cycles where the traditional indicator's antecedent occurred (e.g., rain during Adra nakshatra).
- **Outcome:** Whether the expected rainfall or dry-spell outcome followed.
- **Baseline:** A permutation-null baseline generated by shuffling outcomes across years (or circularly shifting rain days within each year) `2,000` times (`seed=42`).
- **Chance check:** One-sided permutation p-values adjusted across all tested indicators via **Benjamini-Hochberg FDR**, plus a **10-year holdout confirmation** and **1951–1980 vs. 1981–present** period splits.

**3. What "Result not distinguishable from chance" means**
- When `p_adj >= 0.05` (or `n/a`), the observed hit rate is no higher than what background seasonal rainfall produces by chance.
- When `baseline >= 95%`, rain already occurs in nearly every year, so the test cannot separate a signal from the monsoon background.
- When fewer than `5` years meet the condition, FolkLens reports **"Not enough data"** instead of a rate.

**4. Limits**
- Gridded archive data reflects regional climate, not your individual farm's soil, slope, or micro-climate.
- Remedy entries are historical/folk records only — never clinical advice, and doses or preparation steps are never shown.
        """
    )

    st.markdown("### Sources in database")
    if sources:
        st.dataframe(pd.DataFrame(sources), width="stretch", hide_index=True)

    with st.expander("Reference tables: Biotic indicator counts & Nakshatra date comparisons"):
        counts = fetch_biotic_counts()
        if counts:
            st.markdown("**Biotic Indicator Counts (Tirlapur et al., IJTK 2022)**")
            st.dataframe(pd.DataFrame(counts), width="stretch", hide_index=True)
        nak_rows = fetch_nakshatra_dates()
        if nak_rows:
            st.markdown(f"**Nakshatra Dates Comparison ({astro_backend()})**")
            st.dataframe(pd.DataFrame(nak_rows), width="stretch", hide_index=True)


def main() -> None:
    st.set_page_config(
        page_title="FolkLens",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(
        """
        <style>
        html, body, [class*="css"] { font-size: 16px; }
        .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    try:
        init_db()
        indicators = fetch_indicators()
        remedies = fetch_remedies()
        all_backtests = fetch_backtest_results()
        sources = _fetch_sources()
    except Exception as exc:
        st.error(f"Could not load FolkLens database cleanly: {exc}")
        return

    with st.sidebar:
        st.title("FolkLens")
        st.caption("Checking traditional farming beliefs against data")
        page = st.radio("Navigation", options=PAGES, index=0, key="nav_page")
        st.divider()
        demo_mode = st.toggle(
            "Demo mode (cached only)",
            value=True,
            key="demo_mode",
            help="Uses only locally cached results so the demo works offline without live API calls.",
        )
        provenance_view = st.radio(
            "Number provenance",
            options=["real", "illustrative"],
            index=0,
            key="provenance_view",
            help="Real historical archive numbers and illustrative test numbers are never mixed.",
        )
        st.caption(f"Astronomy: `{astro_backend()}`")

    st.title("FolkLens")
    st.caption("Checking traditional farming beliefs against data")
    if demo_mode:
        st.info("**Demo mode active (cached results only — offline-safe).**")

    if page == "Home":
        _render_home_page(indicators, remedies, sources)
    elif page == "Check a belief":
        _render_check_belief_page(indicators, all_backtests, provenance_view, demo_mode)
    elif page == "Compare":
        _render_compare_page(indicators, remedies, all_backtests, provenance_view, demo_mode)
    elif page == "Remedies (book)":
        _render_remedies_page(remedies)
    elif page == "How it works":
        _render_how_it_works_page(sources)


if __name__ == "__main__":
    main()
