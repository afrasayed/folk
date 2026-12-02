"""FolkLens Streamlit prototype application."""

from __future__ import annotations

import sys
from pathlib import Path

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

    tab_ind, tab_rem, tab_bio, tab_nak = st.tabs(
        [
            "Weather & Astronomical Indicators",
            "Folk Remedies",
            "Biotic Indicator Counts",
            "Nakshatra Dates Table",
        ]
    )

    with tab_ind:
        indicators = fetch_indicators()
        all_backtests = fetch_backtest_results()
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

    with tab_rem:
        st.info(
            "Folk remedies are catalogued for evidence and safety awareness only. "
            "Dosing, preparation, and application instructions are intentionally omitted."
        )
        remedies = fetch_remedies()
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
