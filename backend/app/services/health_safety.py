"""Medicine, allergy and over-the-counter (OTC) rules for the health assistant.

Data: backend/data/health/health_interactions.json and otc_info.json. Both are
team-written starter lists marked "reviewed": false; that flag is logged at
load (and printed by app.scripts.load_health_plants), never shown to farmers.
Files are re-read when they change. All decisions here are code, not model.
"""

from __future__ import annotations

import difflib
import json
import logging
import re
import threading
from pathlib import Path
from typing import Any

from . import health_plants, interpretation

logger = logging.getLogger("folksense.health_safety")

INTERACTIONS_FILE = "health_interactions.json"
OTC_FILE = "otc_info.json"

# Hindi / Kannada spellings folded to the Latin names used in the data files
# (spelling only; no medical facts).
NATIVE_SPELLINGS: dict[str, str] = {
    # medicines
    "मेटफॉर्मिन": "metformin", "मेटफार्मिन": "metformin", "ಮೆಟ್‌ಫಾರ್ಮಿನ್": "metformin", "ಮೆಟ್ಫಾರ್ಮಿನ್": "metformin",
    "इंसुलिन": "insulin", "इन्सुलिन": "insulin", "ಇನ್ಸುಲಿನ್": "insulin",
    "वारफारिन": "warfarin", "वारफेरिन": "warfarin", "ವಾರ್ಫರಿನ್": "warfarin",
    "एस्पिरिन": "aspirin", "ಆಸ್ಪಿರಿನ್": "aspirin",
    "क्लोपिडोग्रेल": "clopidogrel", "ಕ್ಲೋಪಿಡೋಗ್ರೆಲ್": "clopidogrel",
    "एम्लोडिपिन": "amlodipine", "एम्लोडिपीन": "amlodipine", "ಆಮ್ಲೋಡಿಪಿನ್": "amlodipine",
    "टेल्मिसर्टन": "telmisartan", "ಟೆಲ್ಮಿಸಾರ್ಟನ್": "telmisartan",
    "लोसार्टन": "losartan", "ಲೋಸಾರ್ಟನ್": "losartan",
    "एटेनोलोल": "atenolol", "ಅಟೆನೊಲೊಲ್": "atenolol",
    "थायरोक्सिन": "thyroxine", "थायरॉक्सिन": "thyroxine", "ಥೈರಾಕ್ಸಿನ್": "thyroxine",
    "पैरासिटामोल": "paracetamol", "पेरासिटामोल": "paracetamol", "ಪ್ಯಾರಾಸಿಟಮಾಲ್": "paracetamol",
    "क्रोसिन": "crocin", "ಕ್ರೋಸಿನ್": "crocin", "डोलो": "dolo", "ಡೋಲೋ": "dolo",
    "आइबुप्रोफेन": "ibuprofen", "ಐಬುಪ್ರೊಫೆನ್": "ibuprofen", "डाइक्लोफेनाक": "diclofenac", "ಡೈಕ್ಲೋಫೆನಾಕ್": "diclofenac",
    "फ़्यूरोसेमाइड": "furosemide", "फ्यूरोसेमाइड": "furosemide", "लासिक्स": "furosemide",
    "प्रेडनिसोलोन": "prednisolone", "ಪ್ರೆಡ್ನಿಸೋಲೋನ್": "prednisolone",
    "डिगॉक्सिन": "digoxin", "ಡಿಗಾಕ್ಸಿನ್": "digoxin",
    "रिफैम्पिसिन": "rifampicin", "ರಿಫಾಂಪಿಸಿನ್": "rifampicin",
    "फेनिटोइन": "phenytoin", "ಫೆನಿಟೋಯಿನ್": "phenytoin",
    # foods and plants named as allergies
    "धनिया": "coriander", "ಕೊತ್ತಂಬರಿ": "coriander", "लहसुन": "garlic", "ಬೆಳ್ಳುಳ್ಳಿ": "garlic",
    "प्याज": "onion", "प्याज़": "onion", "ಈರುಳ್ಳಿ": "onion", "अदरक": "ginger", "ಶುಂಠಿ": "ginger",
    "हल्दी": "turmeric", "ಅರಿಶಿನ": "turmeric", "इलायची": "cardamom", "ಏಲಕ್ಕಿ": "cardamom",
    "दालचीनी": "cinnamon", "ಚಕ್ಕೆ": "cinnamon", "तुलसी": "tulsi", "ತುಳಸಿ": "tulsi",
    "पुदीना": "mint", "ಪುದೀನ": "mint", "मूंगफली": "peanut", "ಕಡಲೆಕಾಯಿ": "peanut",
    "अनानास": "pineapple", "ಅನಾನಸ್": "pineapple", "अखरोट": "walnut", "जीरा": "cumin", "ಜೀರಿಗೆ": "cumin",
    "सौंफ": "fennel", "ಸೋಂಪು": "fennel", "गाजर": "carrot", "ಕ್ಯಾರೆಟ್": "carrot", "केला": "banana",
    "ಬಾಳೆಹಣ್ಣು": "banana", "अंजीर": "fig", "ಅಂಜೂರ": "fig", "सोया": "soy", "ಸೋಯಾ": "soy",
}

# use words that count for the default rule (diabetes / blood pressure / cholesterol uses)
DEFAULT_RULE_USES = ("diabetes", "diabetic", "blood sugar", "blood pressure", "hypertension", "cholesterol")
DEFAULT_RULE_CLASSES = ("diabetes", "blood_pressure", "diuretic")

_lock = threading.Lock()
_sig: tuple = ()
_data: dict[str, Any] = {"interactions": {}, "otc": {"items": []}}


def _load() -> dict[str, Any]:
    global _sig, _data
    paths = [health_plants.DATA_DIR / INTERACTIONS_FILE, health_plants.DATA_DIR / OTC_FILE]
    sig = tuple((p.name, p.stat().st_mtime_ns) if p.exists() else (p.name, 0) for p in paths)
    with _lock:
        if sig == _sig:
            return _data
        out: dict[str, Any] = {"interactions": {}, "otc": {"items": []}}
        for key, path in (("interactions", paths[0]), ("otc", paths[1])):
            if not path.exists():
                logger.warning("health data: %s is missing", path.name)
                continue
            try:
                out[key] = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                logger.warning("health data: %s could not be read (%s)", path.name, exc.__class__.__name__)
                continue
            if out[key].get("reviewed") is not True:
                logger.warning("health data: %s is marked reviewed=false: it needs a pharmacist's review", path.name)
        _data, _sig = out, sig
        return _data


def status() -> dict[str, Any]:
    """For the loader script / admin: which files are loaded and reviewed."""
    d = _load()
    return {
        INTERACTIONS_FILE: {"loaded": bool(d["interactions"]), "reviewed": d["interactions"].get("reviewed") is True},
        OTC_FILE: {"loaded": bool(d["otc"].get("items")), "reviewed": d["otc"].get("reviewed") is True,
                   "items": [i.get("id") for i in d["otc"].get("items") or []]},
    }


def fold(text: str) -> str:
    low = (text or "").lower()
    for native, latin in NATIVE_SPELLINGS.items():
        if native in low:
            low = low.replace(native, f" {latin} ")
    return low


def _hit(term: str, text: str) -> bool:
    t = term.lower()
    if t.isascii():
        return re.search(rf"(?<![a-z]){re.escape(t)}(?:s|es)?(?![a-z])", text) is not None
    return interpretation._pattern_hit(t, text)


# ---------------------------------------------------------------- medicines --


def classify_medicines(names: list[str]) -> tuple[list[str], list[str]]:
    """(medicine classes found, names we could not place). Close misspellings count."""
    classes_map: dict[str, list[str]] = _load()["interactions"].get("medicine_classes") or {}
    all_words = {w.lower(): cls for cls, words in classes_map.items() for w in words}
    found: list[str] = []
    unknown: list[str] = []
    for raw in names:
        text = fold(raw).strip()
        if not text:
            continue
        hit = False
        for cls, words in classes_map.items():
            if any(_hit(w, text) for w in words):
                found.append(cls)
                hit = True
        if not hit:
            for token in re.findall(r"[a-z]{5,}", text):
                close = difflib.get_close_matches(token, list(all_words), n=1, cutoff=0.85)
                if close:
                    for cls, words in classes_map.items():
                        if close[0] in [w.lower() for w in words]:
                            found.append(cls)
                    hit = True
        if not hit:
            unknown.append(raw.strip()[:60])
    return list(dict.fromkeys(found)), unknown


def hard_stop(classes: list[str]) -> list[str]:
    stops = set(_load()["interactions"].get("hard_stop_classes") or [])
    return [c for c in classes if c in stops]


def _plant_keys(rec: dict) -> set[str]:
    keys = {rec["id"].lower(), rec["id"].lower().replace("_", " ")}
    keys |= {n.lower() for n in rec["all_names"]}
    if rec["botanical"]:
        keys.add(rec["botanical"].lower())
    return keys


def herb_conflicts(rec: dict, classes: list[str]) -> list[str]:
    """Medicine classes this plant should not be suggested with."""
    if not classes:
        return []
    table: dict[str, list[str]] = _load()["interactions"].get("herb_vs_class") or {}
    keys = _plant_keys(rec)
    bad: list[str] = []
    for herb, herb_classes in table.items():
        h = herb.lower()
        if h in keys or h.replace("_", " ") in keys:
            bad += [c for c in herb_classes if c in classes]
    uses = " ".join(rec["uses"]).lower()
    if any(u in uses for u in DEFAULT_RULE_USES):
        bad += [c for c in DEFAULT_RULE_CLASSES if c in classes]
    return list(dict.fromkeys(bad))


# ---------------------------------------------------------------- allergies --


def allergy_match(rec: dict, allergy_text: str) -> str:
    """The allergy word that rules this plant out, or ""."""
    text = fold(allergy_text)
    if not text.strip():
        return ""
    groups: dict[str, dict] = _load()["interactions"].get("allergy_groups") or {}
    keys = _plant_keys(rec)
    for group in groups.values():
        kws = [k for k in group.get("keywords") or [] if _hit(k, text)]
        if kws and any(p.lower() in keys or p.lower().replace("_", " ") in keys for p in group.get("plants") or []):
            return kws[0]
    # the person names the plant itself
    for k in keys:
        if len(k) >= 3 and _hit(k, text):
            return k
    return ""


# --------------------------------------------------------------------- OTC --


def otc_items(symptom_text: str, canon: list[str], profile: dict, classes: list[str], med_text: str,
              allergy_text: str, condition_text: str, conditions_known: bool = True) -> list[dict[str, Any]]:
    """OTC information items that pass every exclusion. Adults only; never in
    pregnancy or breastfeeding (the caller enforces both and says to ask a
    doctor). When other conditions were never asked, an item with condition
    exclusions is left out rather than assumed safe."""
    out = []
    sym = f"{symptom_text} {' '.join(canon)}".lower()
    meds = fold(med_text)
    allergies = fold(allergy_text)
    conds = condition_text.lower()
    for item in _load()["otc"].get("items") or []:
        if not isinstance(item, dict) or not item.get("id") or not item.get("name"):
            continue
        if not any(f.lower() in sym or any(f.lower() in c or c in f.lower() for c in canon) for f in item.get("for") or []):
            continue
        if any(_hit(a, allergies) for a in item.get("exclude_if_allergy") or []):
            continue
        if item.get("exclude_if_condition") and not conditions_known:
            continue
        if any(c.lower() in conds for c in item.get("exclude_if_condition") or []):
            continue
        if any(_hit(m, meds) or m.lower() in classes for m in item.get("exclude_if_taking") or []):
            continue
        refer = [c for c in item.get("refer_pharmacist_if_taking_class") or [] if c in classes]
        out.append({"id": item["id"], "name": item["name"], "note": str(item.get("note") or ""),
                    "adults_only": bool(item.get("adults_only")), "ask_pharmacist_first": bool(refer)})
    return out


def unmatched_plant_keys(catalogue_keys: set[str]) -> list[str]:
    """Plant keys used in herb_vs_class / allergy_groups that match no catalogue plant (loader check)."""
    inter = _load()["interactions"]
    used = list(inter.get("herb_vs_class") or {})
    for group in (inter.get("allergy_groups") or {}).values():
        used += group.get("plants") or []
    return sorted({k for k in used if k.lower() not in catalogue_keys and k.lower().replace("_", " ") not in catalogue_keys})
