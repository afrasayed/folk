"""FolkLens Streamlit prototype application."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

# Ensure repo root is on sys.path when launched via `streamlit run app/streamlit_app.py`
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config
from app.card import render_indicator_card, render_remedy_card
from core.astro import astro_backend
from core.backtest import run_backtest_suite
from db.init import (
    fetch_backtest_results,
    fetch_biotic_counts,
    fetch_indicators,
    fetch_nakshatra_dates,
    fetch_remedies,
    init_db,
)

COMPARE_LOCATION_NAMES = [
    "Belagavi, North Interior Karnataka",
    "Dharwad, North Interior Karnataka",
    "Raichur, North Interior Karnataka",
    "Tumakuru, South Interior Karnataka",
    "Sirsi (Uttara Kannada), Malnad",
    "Shivamogga, Malnad",
    "Junagadh, Saurashtra (GAU)",
]


def _latest_by_indicator(
    results: list[dict], location_name: str, provenance_filter: str
) -> dict[str, dict]:
    latest: dict[str, dict] = {}
    for row in results:
        if row["location"] != location_name:
            continue
        if row["data_provenance"] != provenance_filter:
            continue
        ind_id = row["indicator_id"]
        if ind_id not in latest:
            latest[ind_id] = row
    return latest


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


def _resolve_compare_backtest(
    indicator: dict[str, Any],
    location_name: str,
    provenance_view: str,
    all_backtests: list[dict[str, Any]],
) -> dict[str, Any] | None:
    """Return cached or live (save_to_db=False) backtest result for Compare tab."""
    if indicator.get("entry_kind") == "decision_rule" or not indicator.get("testable_from_archive"):
        return None

    # 1. Check DB cache for matching location + provenance + config threshold
    for row in all_backtests:
        if (
            row["indicator_id"] == indicator["id"]
            and row["location"] == location_name
            and row["data_provenance"] == provenance_view
            and abs(float(row["rain_threshold_mm"]) - config.RAIN_DAY_THRESHOLD_MM) < 1e-9
        ):
            cached_row = dict(row)
            cached_row["is_cached"] = True
            return cached_row

    if provenance_view == "illustrative":
        return None

    coords = config.DEFAULT_LOCATIONS[location_name]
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
            return res
    except Exception:
        # Fallback to any cached DB row for this indicator + location
        for row in all_backtests:
            if row["indicator_id"] == indicator["id"] and row["location"] == location_name:
                cached_row = dict(row)
                cached_row["is_cached"] = True
                return cached_row

    return {
        "indicator_id": indicator["id"],
        "location": location_name,
        "region": coords.get("region"),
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
        "config_json": {"status": "not enough data", "weather_source": "Unavailable"},
        "holdout_json": None,
        "period_splits_json": [],
        "data_provenance": "real",
    }


def _render_compare_tab(
    indicators: list[dict[str, Any]],
    remedies: list[dict[str, Any]],
    all_backtests: list[dict[str, Any]],
    provenance_view: str,
) -> None:
    st.subheader("Side-by-Side Compare")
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
            bt_left = _resolve_compare_backtest(ind, loc_left, provenance_view, all_backtests)
            render_indicator_card(ind, bt_left, key_prefix="cmp_l_")
        with col_right:
            bt_right = _resolve_compare_backtest(ind, loc_right, provenance_view, all_backtests)
            render_indicator_card(ind, bt_right, key_prefix="cmp_r_")
        return

    # Mode: Any two items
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
            bt_left = _resolve_compare_backtest(item_left, loc_left, provenance_view, all_backtests)
            render_indicator_card(item_left, bt_left, key_prefix="cmp_any_l_")
        else:
            render_remedy_card(item_left, key_prefix="cmp_any_l_")

    with col_right:
        if type_right == "indicator":
            bt_right = _resolve_compare_backtest(item_right, loc_right, provenance_view, all_backtests)
            render_indicator_card(item_right, bt_right, key_prefix="cmp_any_r_")
        else:
            render_remedy_card(item_right, key_prefix="cmp_any_r_")


def main() -> None:
    st.set_page_config(page_title="FolkLens — Evidence Explorer", layout="wide")
    init_db()

    st.title("FolkLens")
    st.caption(
        "Testing Indian traditional weather/astronomical indicators against historical rainfall "
        "data and cataloguing folk remedies with evidence labels and safety notes."
    )

    with st.sidebar:
        st.header("Location & Backtest Config")
        loc_mode = st.radio("Coordinate source", ["Default test point", "Custom lat/lon"], index=0)

        if loc_mode == "Default test point":
            loc_names = list(config.DEFAULT_LOCATIONS.keys())
            selected_loc = st.selectbox("Reference location", loc_names, index=0)
            coords = config.DEFAULT_LOCATIONS[selected_loc]
            lat, lon = float(coords["lat"]), float(coords["lon"])
            region_slug = coords.get("region")
        else:
            selected_loc = st.text_input("Location label", value="Custom site")
            lat = st.number_input("Latitude", value=14.6195, format="%.4f")
            lon = st.number_input("Longitude", value=74.8354, format="%.4f")
            region_slug = st.selectbox(
                "Region",
                [
                    "coastal_karnataka",
                    "malnad",
                    "north_interior",
                    "south_interior",
                    "goa_konkan",
                    "national",
                ],
            )

        st.caption(f"Coordinates: `{lat:.4f}, {lon:.4f}` · Region: `{region_slug}`")

        st.markdown("**Pre-registered parameters (read-only):**")
        splits_str = ", ".join(p[0] for p in config.DEFAULT_PERIOD_SPLITS)
        st.markdown(
            f"- Rain-day threshold: `{config.RAIN_DAY_THRESHOLD_MM} mm`\n"
            f"- Moon-phase window: `±{config.MOON_PHASE_WINDOW_DAYS} day`\n"
            f"- Period splits: `{splits_str}`\n"
            f"- Holdout confirmation: last `{config.HOLDOUT_YEARS} years`\n"
            f"- Permutations: `{config.PERMUTATION_RESAMPLES}` (seed `{config.RANDOM_SEED}`)\n"
            f"- Astronomy backend: `{astro_backend()}`"
        )

        if st.button("Run Open-Meteo Archive Backtest", type="primary"):
            with st.spinner(f"Fetching/loading archive and running backtests for {selected_loc}..."):
                try:
                    run_backtest_suite(
                        location_name=selected_loc,
                        lat=lat,
                        lon=lon,
                        region=region_slug,
                        data_provenance="real",
                    )
                    st.success("Backtest completed and saved to SQLite.")
                except Exception as exc:
                    st.error(f"Backtest failed: {exc}")

        provenance_view = st.radio(
            "Display numbers with provenance",
            options=["real", "illustrative"],
            index=0,
            help="Real (historical Open-Meteo data) and illustrative numbers are never mixed.",
        )

    indicators = fetch_indicators()
    remedies = fetch_remedies()
    all_backtests = fetch_backtest_results()

    tab_ind, tab_compare, tab_rem, tab_bio, tab_nak = st.tabs(
        [
            "Weather & Astronomical Indicators",
            "Compare",
            "Folk Remedies",
            "Biotic Indicator Counts",
            "Nakshatra Dates Table",
        ]
    )

    with tab_ind:
        latest_bt = _latest_by_indicator(all_backtests, selected_loc, provenance_view)

        fcol1, fcol2 = st.columns(2)
        with fcol1:
            categories = ["all"] + sorted({i["category"] for i in indicators})
            sel_cat = st.selectbox("Filter by category", categories)
        with fcol2:
            regions = ["all"] + sorted({i["region"] for i in indicators if i.get("region")})
            sel_reg = st.selectbox("Filter by region", regions)

        for ind in indicators:
            if sel_cat != "all" and ind["category"] != sel_cat:
                continue
            if sel_reg != "all" and ind.get("region") != sel_reg:
                continue
            render_indicator_card(ind, latest_bt.get(ind["id"]))

    with tab_compare:
        _render_compare_tab(indicators, remedies, all_backtests, provenance_view)

    with tab_rem:
        st.info(
            "Folk remedies are catalogued for evidence and safety awareness only. "
            "Dosing, preparation, and application instructions are intentionally omitted."
        )
        for rem in remedies:
            render_remedy_card(rem)

    with tab_bio:
        st.subheader("Biotic Indicator Counts (Source Summary Only)")
        st.caption(
            "Aggregate counts from published literature; individual biotic indicator rows are not fabricated."
        )
        counts = fetch_biotic_counts()
        if counts:
            st.dataframe(pd.DataFrame(counts), use_container_width=True, hide_index=True)
        else:
            st.write("No biotic indicator count records loaded.")

    with tab_nak:
        st.subheader("Nakshatra Dates Comparison Table")
        st.caption(
            "Compares approximate dates from Kanani Appendix 1 and The Better India against "
            f"astronomically computed Lahiri sidereal dates ({astro_backend()}). "
            "Differences > 2 days are flagged."
        )
        nak_rows = fetch_nakshatra_dates()
        if nak_rows:
            st.dataframe(pd.DataFrame(nak_rows), use_container_width=True, hide_index=True)
        else:
            st.write("No nakshatra date comparison records loaded.")


if __name__ == "__main__":
    main()
