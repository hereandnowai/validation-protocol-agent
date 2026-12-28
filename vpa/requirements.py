"""Turn document chunks into requirements, and find contradictions.

Rules that protect against invented content:
  * an acceptance criterion is STATED only when a source writes it as an acceptance criterion
  * a numeric "shall" limit is only PROPOSED until an engineer confirms it
  * vague wording is AMBIGUOUS, absent wording is MISSING
  * manufacturer manuals and "should" statements never become mandatory requirements
"""
import re

from .models import MISSING, NEEDS_INPUT, Chunk, Requirement, SourceDocument

DOC_TYPES = {"specification": "specification", "manual": "manual", "checklist": "checklist",
             "calibration": "calibration", "risk": "risk assessment", "requirement": "validation requirements"}
OBLIGATION_WORDS = re.compile(r"\b(shall|must|should|recommend\w*|do not)\b", re.I)
VAGUE = re.compile(r"\b(adequate|appropriate|sufficient|easy|quickly|smooth|good|suitable|as required)\b", re.I)
UNITS = r"(rpm|°C|bar|mm|%|V)"
PARAMETERS = ("spindle speed", "coolant temperature", "ambient temperature", "compressed air pressure",
              "positioning accuracy", "relative humidity", "supply voltage")
CATEGORIES = [
    ("safety", r"interlock|emergency|guard|safety|earth"),
    ("calibration", r"calibrat"),
    ("maintenance", r"lubricat|filter|maintenance|clean"),
    ("environmental", r"ambient|humidity"),
    ("installation", r"install|foundation|nameplate|utility|connection|supply voltage|available at the machine"),
    ("performance", r"accuracy|surface finish|tolerance|batch|dimension"),
    ("functional", r"alarm|control system|program|record|spindle|coolant|pressure|cycle"),
]
STAGE_FOR = {"installation": "IQ", "environmental": "IQ", "calibration": "IQ", "maintenance": "IQ",
             "safety": "OQ", "functional": "OQ", "performance": "PQ", "general": "OQ"}
METHOD_FOR = {"IQ": "Inspection and document check", "OQ": "Functional test", "PQ": "Production-condition run",
              "DQ": "Design review"}


def detect_type(filename: str) -> str:
    low = filename.lower()
    for key, value in (("risk", "risk"), ("calibration", "calibration"), ("checklist", "checklist"),
                       ("manual", "manual"), ("requirement", "requirement"), ("spec", "specification")):
        if key in low:
            return DOC_TYPES[value]
    return "other"


def categorize(text: str) -> str:
    low = text.lower()
    for name, pattern in CATEGORIES:
        if re.search(pattern, low):
            return name
    return "general"


def parameters_in(text: str) -> list[dict]:
    """Numeric statements about a known parameter, used for contradiction checks."""
    low = text.lower()
    name = next((p for p in PARAMETERS if p in low), None)
    if not name:
        return []
    num = r"(-?\d+(?:\.\d+)?)"
    rng = re.search(num + r"\s*(?:to|and|-|–)\s*" + num + r"\s*" + UNITS, text)
    if rng:
        return [{"name": name, "qualifier": "range", "value": f"{rng[1]}-{rng[2]}", "unit": rng[3]}]
    one = re.search(num + r"\s*" + UNITS, text)
    if not one:
        return []
    if re.search(r"maximum|not exceed|no more than|below", low):
        qualifier = "maximum"
    elif re.search(r"minimum|at least", low):
        qualifier = "minimum"
    else:
        qualifier = "value"
    return [{"name": name, "qualifier": qualifier, "value": one[1], "unit": one[2]}]


def _criterion_status(text: str, criterion: str) -> tuple[str, str]:
    """Return (criterion, status) for a requirement that came with an optional explicit criterion."""
    crit = (criterion or "").strip()
    if crit and crit.upper() not in ("TBD", "N/A", "-", "TO BE DEFINED"):
        return (crit, "AMBIGUOUS") if VAGUE.search(crit) else (crit, "STATED")
    if VAGUE.search(text):
        return MISSING, "AMBIGUOUS"
    if parameters_in(text):
        return text, "PROPOSED"
    return MISSING, "MISSING"


def _obligation(text: str, doc_type: str) -> str:
    if doc_type == "manual":
        return "manufacturer guidance"
    if re.search(r"\b(should|recommend\w*)\b", text, re.I):
        return "recommendation"
    return "mandatory"


def build(docs_and_chunks: list[tuple[SourceDocument, list[Chunk]]]):
    """Return (requirements, instruments)."""
    reqs: list[Requirement] = []
    instruments: list[dict] = []

    def add(text, doc, ref, criterion="", stage="", method="", criticality="", source_id=""):
        category = categorize(text)
        crit, status = _criterion_status(text, criterion)
        stage = stage.upper().strip()
        stated_stage = stage in ("DQ", "IQ", "OQ", "PQ")
        stage = stage if stated_stage else STAGE_FOR[category]
        reqs.append(Requirement(
            id=f"REQ-{len(reqs) + 1:03d}", text=text, doc=doc.name, ref=ref, category=category,
            obligation=_obligation(text, doc.doc_type), stage=stage,
            stage_source="stated" if stated_stage else "suggested by VPA",
            method=method or METHOD_FOR[stage], method_source="stated" if method else "suggested by VPA",
            criticality=criticality or NEEDS_INPUT, criterion=crit, criterion_status=status,
            source_id=source_id, params=parameters_in(text)))

    for doc, chunks in docs_and_chunks:
        if doc.doc_type == "risk assessment":
            continue  # handled by the risk module
        for chunk in chunks:
            row = chunk.row
            if row is not None:
                if row.get("instrument"):
                    instruments.append({"parameter": row.get("parameter", "").lower(),
                                        "instrument": row["instrument"],
                                        "interval": row.get("calibration interval") or NEEDS_INPUT,
                                        "source": f"{doc.name}, {chunk.ref}"})
                text = row.get("requirement", "")
                if text:
                    add(text, doc, chunk.ref, row.get("acceptance criteria", ""), row.get("stage", ""),
                        row.get("verification method", ""), row.get("criticality", ""), row.get("item id", ""))
                continue
            match = re.match(r"acceptance criteri(?:on|a)\s*:\s*(.+)", chunk.text, re.I)
            if match:
                # Attach only to the requirement immediately before it, in the same document.
                if reqs and reqs[-1].doc == doc.name:
                    reqs[-1].criterion, reqs[-1].criterion_status = _criterion_status(reqs[-1].text, match[1])
                continue
            if OBLIGATION_WORDS.search(chunk.text) and not chunk.text.startswith("FICTIONAL"):
                add(chunk.text, doc, chunk.ref)
    return reqs, instruments


def contradictions(requirements: list[Requirement]) -> list[dict]:
    seen: dict[tuple, list] = {}
    for r in requirements:
        for p in r.params:
            seen.setdefault((p["name"], p["qualifier"], p["unit"]), []).append((p["value"], r))
    out = []
    for (name, qualifier, unit), items in seen.items():
        if len({v for v, _ in items}) > 1:
            out.append({"parameter": name, "qualifier": qualifier, "unit": unit,
                        "values": [{"value": v, "requirement": r.id, "source": f"{r.doc}, {r.ref}"}
                                   for v, r in items]})
    return out
