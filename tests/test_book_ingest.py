"""Tests for data/book_extracts/ ingestion and dosing/prep stripping."""

from __future__ import annotations

import logging
from pathlib import Path

from db.init import fetch_indicators, fetch_remedies
from ingest_book import BOOK_CITATION_TEMPLATE, ingest_book_extracts


def test_empty_book_extracts_creates_readme_and_ingests_zero(tmp_path: Path) -> None:
    extracts_dir = tmp_path / "book_extracts"
    db_file = tmp_path / "book_empty.db"

    summary = ingest_book_extracts(extracts_dir=extracts_dir, db_path=db_file)
    assert summary["ingested_count"] == 0
    assert (extracts_dir / "README.md").exists()


def test_book_extract_ingestion_strips_dosing_and_logs_warning(
    tmp_path: Path, caplog
) -> None:
    extracts_dir = tmp_path / "book_extracts"
    extracts_dir.mkdir(parents=True)
    db_file = tmp_path / "book_ingest.db"

    extract_md = extracts_dir / "sample_remedy.md"
    extract_md.write_text(
        """---
page: 142
section: Folk Medicine
entry_type: remedy
plant_or_material: Test Plant
part: Bark
use_category: Fever
preparation: Boil 10 grams in water
---
Traditional accounts in Goa mention the bark in connection with fever. Boil 2 teaspoons overnight and drink twice daily.
""",
        encoding="utf-8",
    )

    extract_ind = extracts_dir / "sample_indicator.md"
    extract_ind.write_text(
        """---
page: 88
section: Agricultural Lore
entry_type: indicator
plant_or_material: Jackfruit blossom
part: Flower
use_category: Monsoon timing
---
People observed seasonal flowering patterns prior to coastal rains.
""",
        encoding="utf-8",
    )

    with caplog.at_level(logging.WARNING):
        summary = ingest_book_extracts(extracts_dir=extracts_dir, db_path=db_file)

    assert summary["ingested_count"] == 2
    assert len(summary["warnings"]) >= 2
    assert any("stripped" in w.lower() for w in summary["warnings"])

    remedies = [r for r in fetch_remedies(db_file) if r["source_type"] == "historical_ethnography"]
    assert len(remedies) == 1
    rem = remedies[0]
    assert rem["evidence_label"] == "not_yet_tested"
    assert rem["region"] == "goa_konkan"
    assert "boil" not in rem["evidence_summary"].lower()
    assert "teaspoon" not in rem["evidence_summary"].lower()
    assert rem["sources_json"][0]["citation"] == BOOK_CITATION_TEMPLATE.format(page="142")

    indicators = [
        i for i in fetch_indicators(db_file) if i["source_type"] == "historical_ethnography"
    ]
    assert len(indicators) == 1
    ind = indicators[0]
    assert ind["evidence_label"] == "not_yet_tested"
    assert ind["testable_from_archive"] is False
    assert ind["source_citation"] == BOOK_CITATION_TEMPLATE.format(page="88")


def _write_extract(extracts_dir: Path, name: str, method_description: str, method_checked: str = "false") -> None:
    (extracts_dir / name).write_text(
        f"""---
page: 142
section: Folk Medicine
entry_type: remedy
plant_or_material: Test Plant
part: Bark
use_category: Fever
method_description: {method_description}
method_checked: {method_checked}
---
Traditional accounts in Goa mention the bark in connection with fever.
""",
        encoding="utf-8",
    )


def test_method_description_with_digit_or_unit_is_rejected(tmp_path: Path, caplog) -> None:
    extracts_dir = tmp_path / "book_extracts"
    extracts_dir.mkdir(parents=True)

    with caplog.at_level(logging.WARNING):
        for idx, bad in enumerate(
            (
                "The source describes soaking the bark in 2 cups of water.",
                "The source describes the bark taken with water twice a day.",
                "The source describes a preparation of about three spoon measures.",
            )
        ):
            db_file = tmp_path / f"book_method_bad_{idx}.db"
            _write_extract(extracts_dir, f"bad_{idx}.md", bad)
            summary = ingest_book_extracts(extracts_dir=extracts_dir, db_path=db_file)
            (extracts_dir / f"bad_{idx}.md").unlink()

            assert any("method_description" in w for w in summary["warnings"])
            remedies = [
                r for r in fetch_remedies(db_file) if r["source_type"] == "historical_ethnography"
            ]
            assert len(remedies) == 1
            assert remedies[0]["method_description"] == ""
            assert remedies[0]["method_checked"] is False

    assert any("stripped method_description" in rec.message for rec in caplog.records)


def test_clean_method_description_is_stored_unchecked(tmp_path: Path) -> None:
    extracts_dir = tmp_path / "book_extracts"
    extracts_dir.mkdir(parents=True)
    db_file = tmp_path / "book_method_ok.db"

    _write_extract(
        extracts_dir,
        "ok.md",
        "The source describes soaking the bark in water before use.",
    )
    summary = ingest_book_extracts(extracts_dir=extracts_dir, db_path=db_file)

    assert summary["ingested_count"] == 1
    rem = [
        r for r in fetch_remedies(db_file) if r["source_type"] == "historical_ethnography"
    ][0]
    assert rem["method_description"] == "The source describes soaking the bark in water before use."
    assert rem["method_checked"] is False
