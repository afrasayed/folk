"""Astronomy tests for core/astro.py."""

from __future__ import annotations

import json
from datetime import date, timedelta

import config
from core.astro import astro_backend, build_nakshatra_comparison_rows, moon_phase, sun_nakshatra, tithi


def _find_nakshatra_transitions(year: int, start_month: int = 5, end_month: int = 9) -> dict[str, date]:
    """Scan daily sun_nakshatra from May to Sept and record entry dates."""
    d = date(year, start_month, 1)
    end_d = date(year, end_month, 1)
    transitions: dict[str, date] = {}
    prev_nak = None
    while d <= end_d:
        cur_nak = sun_nakshatra(d)["nakshatra"]
        if cur_nak != prev_nak and prev_nak is not None:
            transitions.setdefault(cur_nak, d)
        prev_nak = cur_nak
        d += timedelta(days=1)
    return transitions


def test_sun_nakshatra_transitions_kanani_appendix1() -> None:
    """Sun nakshatra transitions should fall within +/-2 days of Kanani Appendix 1 dates."""
    # Reference dates from Kanani Appendix 1 (e.g. Mrigashira 7-8 June, Adra 21-22 June)
    expected_midpoints = {
        "Rohini": date(2003, 5, 25),
        "Mrigashira": date(2003, 6, 8),
        "Adra": date(2003, 6, 22),
        "Punarvasu": date(2003, 7, 6),
        "Pushya": date(2003, 7, 20),
        "Ashlesha": date(2003, 8, 3),
    }

    transitions = _find_nakshatra_transitions(2003)
    print(f"\n[astro backend: {astro_backend()}]")
    mismatches: list[str] = []

    for nak, exp_date in expected_midpoints.items():
        actual_date = transitions.get(nak)
        assert actual_date is not None, f"Missing transition for {nak}"
        delta_days = (actual_date - exp_date).days
        status = "OK" if abs(delta_days) <= 2 else "MISMATCH"
        print(
            f"  {nak:12s} | expected ~{exp_date.isoformat()} | "
            f"actual {actual_date.isoformat()} | diff {delta_days:+d}d | {status}"
        )
        if abs(delta_days) > 2:
            mismatches.append(f"{nak}: diff={delta_days:+d} days")

    assert not mismatches, f"Nakshatra transition mismatches beyond +/-2 days: {mismatches}"


def test_tithi_and_moon_phase_crosscheck() -> None:
    """Cross-check tithi(date, lat, lon) against ephem moon_phase(date)."""
    lat, lon = 21.5222, 70.4579  # Junagadh, Saurashtra
    sample_dates = [
        date(2023, 6, 18),
        date(2023, 7, 3),
        date(2023, 7, 17),
        date(2023, 8, 1),
    ]
    for d in sample_dates:
        t_info = tithi(d, lat=lat, lon=lon)
        m_info = moon_phase(d)
        assert 1 <= t_info["tithi_number"] <= 30
        assert t_info["paksha"] in {"Shukla", "Krishna"}
        assert 1 <= t_info["paksha_tithi"] <= 15
        # Sunrise vs 06:00 IST can differ by <= 1 tithi around boundary
        circular_diff = min(
            abs(t_info["tithi_number"] - m_info["tithi_crosscheck"]),
            30 - abs(t_info["tithi_number"] - m_info["tithi_crosscheck"]),
        )
        assert circular_diff <= 1, f"Tithi/ephem mismatch on {d}: {t_info} vs {m_info}"


def test_nakshatra_dates_table_comparison_and_flagging() -> None:
    """Compare Kanani Appendix 1 and Better India dates with computed dates; flag >2d diff."""
    seed_rows = json.loads(config.SEED_NAKSHATRA_DATES_PATH.read_text(encoding="utf-8"))
    rows = build_nakshatra_comparison_rows(seed_rows, year=2026)

    print("\n[nakshatra_dates comparison table, 2026]")
    for r in rows:
        print(
            f"  {r['source_name']:18s} | {r['nakshatra_name']:16s} | "
            f"approx={r['approx_start_date']}..{r['approx_end_date']} | "
            f"computed={r['computed_start_date']}..{r['computed_end_date']} | "
            f"flag>2d={r['flag_over_2_days']}"
        )

    by_id = {r["id"]: r for r in rows}
    assert by_id["NAK_BETTER_INDIA_UTTARA"]["flag_over_2_days"] is False
    assert by_id["NAK_BETTER_INDIA_MAGHA"]["flag_over_2_days"] is False
    assert by_id["NAK_KANANI_ADRA"]["flag_over_2_days"] is False
    assert by_id["NAK_KANANI_PURVA_ASHADHA"]["flag_over_2_days"] is False

    # Verify >2 day difference triggers flag_over_2_days=True
    synthetic_shifted = [
        {
            "id": "NAK_SHIFTED_TEST",
            "nakshatra_name": "Adra",
            "source_name": "Test Shifted",
            "approx_start_mmdd": "06-15",
            "approx_end_mmdd": "07-05",
            "notes": "Intentional 7-day shift test",
        }
    ]
    flagged = build_nakshatra_comparison_rows(synthetic_shifted, year=2026)
    assert flagged[0]["flag_over_2_days"] is True
    assert abs(flagged[0]["diff_start_days"]) > 2
