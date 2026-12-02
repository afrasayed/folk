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
