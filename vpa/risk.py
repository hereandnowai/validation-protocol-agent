"""Draft risk assessment. Scores are copied from a source or left blank; VPA never scores."""
from .models import NEEDS_INPUT, Chunk, Requirement, Risk, SourceDocument

LIBRARY = {  # keyword in requirement -> suggested risk (a suggestion, not a source fact)
    "spindle speed": ("Spindle speed deviation", "Speed differs from the programmed value", "Dimensional or surface defects"),
    "coolant temperature": ("Coolant temperature drift", "Coolant outside its range", "Thermal growth and dimensional error"),
    "pressure": ("Air pressure variation", "Supply pressure too low", "Clamping or tool change failure"),
    "accuracy": ("Positioning inaccuracy", "Axis error larger than specified", "Out-of-tolerance parts"),
    "interlock": ("Guard interlock failure", "Interlock does not stop motion", "Operator injury"),
    "emergency": ("Emergency stop failure", "Stop button inoperative or unreachable", "Operator injury"),
    "alarm": ("Alarm failure", "Fault condition not signaled", "Defects or damage go unnoticed"),
    "foundation": ("Incorrect installation", "Machine not level", "Accuracy drift over time"),
    "calibrat": ("Calibration failure", "Instrument out of calibration", "Wrong accept or reject decisions"),
    "unauthorized": ("Uncontrolled program change", "Unauthorized edit of a program", "Wrong parts produced"),
    "stoppage": ("Process interruption", "Unplanned stop during a batch", "Scrap and traceability gaps"),
}


def _score(value) -> str:
    text = "" if value is None else str(value).strip()
    return text or NEEDS_INPUT


def build(requirements: list[Requirement], risk_docs: list[tuple[SourceDocument, list[Chunk]]]) -> list[Risk]:
    risks: list[Risk] = []

    def linked(keyword):
        return [r.id for r in requirements if keyword in r.text.lower()]

    for doc, chunks in risk_docs:
        for c in chunks:
            row = c.row or {}
            if not row.get("risk description"):
                continue
            text = f"{row['risk description']} {row.get('failure mode', '')}".lower()
            ids = sorted({rid for key in LIBRARY if key in text for rid in linked(key)})
            risks.append(Risk(
                id=f"RSK-{len(risks) + 1:03d}", description=row["risk description"],
                failure_mode=row.get("failure mode") or NEEDS_INPUT, effect=row.get("effect") or NEEDS_INPUT,
                severity=_score(row.get("severity")), occurrence=_score(row.get("occurrence")),
                detectability=_score(row.get("detectability")), mitigation=row.get("mitigation") or NEEDS_INPUT,
                verification="Linked tests: see traceability matrix", source=f"{doc.name}, {c.ref}",
                requirement_ids=ids))

    covered = {r.description.lower() for r in risks}
    for key, (description, mode, effect) in LIBRARY.items():
        ids = linked(key)
        if ids and description.lower() not in covered:
            covered.add(description.lower())
            risks.append(Risk(
                id=f"RSK-{len(risks) + 1:03d}", description=description, failure_mode=mode, effect=effect,
                severity=NEEDS_INPUT, occurrence=NEEDS_INPUT, detectability=NEEDS_INPUT,
                mitigation="Proposed: verify by the linked tests and define a control in the approved procedure",
                verification="Linked tests: see traceability matrix",
                source="VPA suggestion (not from a source document)", requirement_ids=ids))
    return risks
