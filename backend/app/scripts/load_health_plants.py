"""Load the human-health plant catalogue.

    python -m app.scripts.load_health_plants      (run from backend/)

Reads every backend/data/health/plants_*.json, upserts them by id into the
health_plants table, merges health_safety_overrides.json, and prints counts and
warnings. The running server also re-reads the files by itself when they change.
"""

from __future__ import annotations

from app.database import SessionLocal, init_db
from app.services import health_plants, health_safety


def main() -> None:
    init_db()
    db = SessionLocal()
    try:
        report = health_plants.load_into_db(db)
        recs = [health_plants.to_record(p) for p in db.query(health_plants.HealthPlant).all()]
    finally:
        db.close()
    print(f"Folder: {health_plants.DATA_DIR}")
    print(f"Plant files: {', '.join(report['files']) or '(none)'}")
    print(f"Plants loaded: {report['plants']}; safety overrides: {report['overrides']}")
    print(f"Never suggested (high risk): {', '.join(r['id'] for r in recs if r['risk_high']) or '(none)'}")
    print(f"Pregnancy caution: {', '.join(r['id'] for r in recs if r['pregnancy_caution']) or '(none)'}")
    print(f"Threatened in the wild: {', '.join(r['id'] for r in recs if r['endangered_wild']) or '(none)'}")
    print(f"Name clash: {', '.join(r['id'] for r in recs if r['name_clash_with']) or '(none)'}")
    print(f"No cited source: {', '.join(r['id'] for r in recs if r['source'] == health_plants.NO_SOURCE) or '(none)'}")
    for w in report["warnings"]:
        print("  !", w)

    # medicine / allergy / OTC rule files (admin output only; never shown to farmers)
    for name, info in health_safety.status().items():
        state = "loaded" if info["loaded"] else "MISSING"
        print(f"{name}: {state}, reviewed={str(info['reviewed']).lower()}"
              + ("" if info["reviewed"] else "  <- needs a pharmacist's review"))
    keys = set()
    for r in recs:
        keys |= {r["id"].lower(), r["botanical"].lower()} | {n.lower() for n in r["all_names"]}
    missing = health_safety.unmatched_plant_keys(keys)
    if missing:
        print("  ! plant keys in health_interactions.json with no plant in the catalogue:", ", ".join(missing))


if __name__ == "__main__":
    main()
