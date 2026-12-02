"""Ingest markdown book extracts from data/book_extracts/ into SQLite.

Reads one markdown file per extract with YAML-like front matter:
  page, section, entry_type (remedy|indicator), plant_or_material, part, use_category
and a paraphrase body of at most two sentences.

Guardrails:
- Never invents entries if data/book_extracts/ has no extract files (creates README & exits).
- Sets source_type = "historical_ethnography" and exact citation with page number.
- Sets evidence_label = "not_yet_tested" (historical use is not evidence of efficacy).
- Strips any dosing, preparation, or application steps and logs a warning.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
from pathlib import Path
from typing import Any

import config
from db.init import get_connection, init_db, upsert_source

logger = logging.getLogger("folklens.ingest_book")

BOOK_CITATION_TEMPLATE = (
    "de Braganca Pereira, A. B. (1940; transl. M. A. Couto, 2008). "
    "Ethnography of Goa, Daman and Diu. Penguin. p. {page}"
)

FORBIDDEN_FRONTMATTER_KEYS = frozenset(
    {
        "dose",
        "dosage",
        "dosing",
        "preparation",
        "prep",
        "application",
        "instructions",
        "recipe",
        "method",
    }
)

# Patterns indicating dosing, preparation, or application steps
DOSING_PREP_PATTERN = re.compile(
    r"\b("
    r"boil|simmer|steep|brew|decoction|infusion|grind|ground|crush|crushed|pound|"
    r"mix\s+with|paste|poultice|apply|applied|rub|rubbed|massage|smear|drink|drunk|"
    r"ingest|swallow|chew|inhale|gargle|drop|drops|teaspoon|tablespoon|cup|cups|"
    r"ml|mg|grams?|gm|once\s+a\s+day|twice\s+daily|times\s+a\s+day|every\s+morning|"
    r"overnight|empty\s+stomach|external\s+application|topical\s+application"
    r")\b",
    flags=re.IGNORECASE,
)


def ensure_extracts_dir_with_readme(extracts_dir: Path) -> None:
    """Create data/book_extracts/ and its README.md if missing."""
    extracts_dir.mkdir(parents=True, exist_ok=True)
    readme = extracts_dir / "README.md"
    if not readme.exists():
        readme.write_text(
            "# Book Extracts (`data/book_extracts/`)\n\n"
            "Place one markdown file per extract with front matter:\n"
            "`page`, `section`, `entry_type` (`remedy`|`indicator`), "
            "`plant_or_material`, `part`, `use_category`, and a paraphrase "
            "of at most two sentences (no dosing, preparation, or application steps).\n",
            encoding="utf-8",
        )


def _parse_markdown_extract(path: Path) -> tuple[dict[str, str], str]:
    """Parse simple YAML-style front matter and body text from a markdown file."""
    text = path.read_text(encoding="utf-8").strip()
    if not text.startswith("---"):
        raise ValueError(f"{path.name}: missing YAML front matter starting with '---'")

    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError(f"{path.name}: malformed YAML front matter")

    fm_lines = parts[1].strip().splitlines()
    body = parts[2].strip()
    meta: dict[str, str] = {}
    for line in fm_lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"{path.name}: invalid front matter line {line!r}")
        key, val = line.split(":", 1)
        meta[key.strip().lower()] = val.strip().strip('"').strip("'")
    return meta, body


def sanitize_paraphrase(
    meta: dict[str, str], body: str, source_name: str
) -> tuple[str, list[str]]:
    """Strip dosing/preparation/application fields and sentences; cap at 2 sentences."""
    warnings: list[str] = []

    for bad_key in sorted(set(meta.keys()) & FORBIDDEN_FRONTMATTER_KEYS):
        warnings.append(
            f"{source_name}: stripped forbidden front-matter key '{bad_key}' (no dosing/prep/application allowed)."
        )
        logger.warning(warnings[-1])
        meta.pop(bad_key, None)

    raw_sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", body.strip()) if s.strip()]
    clean_sentences: list[str] = []
    for sent in raw_sentences:
        if DOSING_PREP_PATTERN.search(sent):
            msg = (
                f"{source_name}: stripped sentence containing dosing/preparation/application language."
            )
            warnings.append(msg)
            logger.warning(msg)
            continue
        clean_sentences.append(sent)

    if len(clean_sentences) > 2:
        msg = f"{source_name}: paraphrase exceeded 2 sentences; truncated to 2 sentences."
        warnings.append(msg)
        logger.warning(msg)
        clean_sentences = clean_sentences[:2]

    paraphrase = " ".join(clean_sentences).strip()
    if not paraphrase:
        paraphrase = (
            "Historical ethnographic mention only; procedural details omitted under safety/no-dosing policy."
        )
    return paraphrase, warnings


def ingest_book_extracts(
    extracts_dir: Path | str | None = None,
    db_path: Path | str | None = None,
) -> dict[str, Any]:
    """Ingest all markdown extracts in extracts_dir into the FolkLens SQLite DB."""
    target_dir = Path(extracts_dir) if extracts_dir else config.BOOK_EXTRACTS_DIR
    ensure_extracts_dir_with_readme(target_dir)

    extract_files = sorted(
        p for p in target_dir.glob("*.md") if p.name.lower() != "readme.md"
    )
    if not extract_files:
        logger.info("No book extract markdown files found in %s; nothing ingested.", target_dir)
        return {"ingested_count": 0, "warnings": [], "entries": []}

    db_file = init_db(db_path=db_path)
    conn = get_connection(db_file)
    ingested_ids: list[str] = []
    all_warnings: list[str] = []

    try:
        for path in extract_files:
            meta, body = _parse_markdown_extract(path)
            paraphrase, warnings = sanitize_paraphrase(meta, body, path.name)
            all_warnings.extend(warnings)

            for req in ("page", "section", "entry_type", "plant_or_material", "part", "use_category"):
                if not meta.get(req):
                    raise ValueError(f"{path.name}: missing required front-matter field '{req}'")

            page = meta["page"]
            section = meta["section"]
            entry_type = meta["entry_type"].lower()
            if entry_type not in {"remedy", "indicator"}:
                raise ValueError(f"{path.name}: entry_type must be 'remedy' or 'indicator'")

            citation = BOOK_CITATION_TEMPLATE.format(page=page)
            digest = hashlib.sha1(f"{path.name}|{page}|{meta['plant_or_material']}".encode("utf-8")).hexdigest()[:8].upper()

            if entry_type == "remedy":
                row_id = f"REM_BOOK_{digest}"
                name = f"{meta['plant_or_material']} ({meta['part']}) for {meta['use_category']}"
                sources_json = [
                    {
                        "citation": citation,
                        "url": None,
                        "source_quality": "secondary_report",
                    }
                ]
                conn.execute(
                    """
                    INSERT INTO remedies (
                        id, name, plant_or_material, part, use_category, region,
                        region_origin, evidence_label, has_safety_risk,
                        evidence_summary, safety_note, source_type, sources_json
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        name = excluded.name,
                        plant_or_material = excluded.plant_or_material,
                        part = excluded.part,
                        use_category = excluded.use_category,
                        region = excluded.region,
                        region_origin = excluded.region_origin,
                        evidence_label = excluded.evidence_label,
                        evidence_summary = excluded.evidence_summary,
                        safety_note = excluded.safety_note,
                        source_type = excluded.source_type,
                        sources_json = excluded.sources_json
                    """,
                    (
                        row_id,
                        name,
                        meta["plant_or_material"],
                        meta["part"],
                        meta["use_category"],
                        "goa_konkan",
                        f"Goa, Daman & Diu ({section})",
                        "not_yet_tested",
                        0,
                        f"Historical ethnographic record (not clinical efficacy evidence): {paraphrase}",
                        "Historical use is not evidence of efficacy or safety; consult a qualified clinician.",
                        "historical_ethnography",
                        json.dumps(sources_json, ensure_ascii=False),
                    ),
                )
            else:
                row_id = f"IND_BOOK_{digest}"
                name = f"{meta['plant_or_material']} ({meta['use_category']})"
                rule_json = {
                    "type": "historical_ethnography_observation",
                    "section": section,
                    "page": page,
                    "plant_or_material": meta["plant_or_material"],
                    "part": meta["part"],
                }
                conn.execute(
                    """
                    INSERT INTO indicators (
                        id, name, category, entry_kind, belief_text, rule_json, region,
                        region_origin, source_citation, source_url, source_type,
                        evidence_label, testable_from_archive, notes
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        name = excluded.name,
                        belief_text = excluded.belief_text,
                        rule_json = excluded.rule_json,
                        region = excluded.region,
                        region_origin = excluded.region_origin,
                        source_citation = excluded.source_citation,
                        source_type = excluded.source_type,
                        evidence_label = excluded.evidence_label,
                        testable_from_archive = excluded.testable_from_archive,
                        notes = excluded.notes
                    """,
                    (
                        row_id,
                        name,
                        "phenology",
                        "indicator",
                        paraphrase,
                        json.dumps(rule_json, ensure_ascii=False),
                        "goa_konkan",
                        f"Goa, Daman & Diu ({section})",
                        citation,
                        None,
                        "historical_ethnography",
                        "not_yet_tested",
                        0,
                        "Historical ethnographic entry; not testable from precipitation archive alone.",
                    ),
                )

            upsert_source(
                conn,
                citation=citation,
                url=None,
                source_type="historical_ethnography",
                source_quality="secondary_report",
                reliability_note=f"Book extract ({section}, p. {page}); historical mention only.",
            )
            ingested_ids.append(row_id)

        conn.commit()
    finally:
        conn.close()

    return {
        "ingested_count": len(ingested_ids),
        "warnings": all_warnings,
        "entries": ingested_ids,
    }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    summary = ingest_book_extracts()
    print(
        f"Book ingestion complete: {summary['ingested_count']} entries ingested, "
        f"{len(summary['warnings'])} warnings."
    )
