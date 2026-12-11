"""Requirement -> risk -> stage -> test -> result -> deviation, and the gaps."""
from .models import Project
from .protocol import testable


def matrix(p: Project) -> list[dict]:
    rows = []
    for r in p.requirements:
        tests = [t for t in p.tests if r.id in t.requirement_ids]
        rows.append({
            "Requirement": r.id, "Source": f"{r.doc}, {r.ref}", "Obligation": r.obligation, "Stage": r.stage,
            "Risks": ", ".join(k.id for k in p.risks if r.id in k.requirement_ids) or "-",
            "Tests": ", ".join(t.id for t in tests) or "-",
            "Results": ", ".join(t.status for t in tests) or "-",
            "Deviations": ", ".join(d.id for d in p.deviations if r.id in d.requirement_ids) or "-",
        })
    return rows


def gaps(p: Project) -> dict[str, list[str]]:
    tested = {rid for t in p.tests for rid in t.requirement_ids}
    known = {r.id for r in p.requirements}
    return {
        "Mandatory requirements without tests": [r.id for r in p.requirements if testable(r) and r.id not in tested],
        "Tests without a linked requirement": [t.id for t in p.tests if not set(t.requirement_ids) & known],
        "Requirements without a confirmed acceptance criterion": [
            r.id for r in p.requirements if testable(r) and r.criterion_status != "STATED"
            and not any(t.criterion_status == "CONFIRMED" for t in p.tests if r.id in t.requirement_ids)],
        "Failed tests": [t.id for t in p.tests if t.status == "Fail"],
        "Incomplete or unexecuted tests": [t.id for t in p.tests if t.status in ("Incomplete", "Not Executed")],
        "Executed tests without evidence": [t.id for t in p.tests if t.status != "Not Executed" and not t.evidence],
        "Unresolved deviations": [d.id for d in p.deviations if not d.closed_by],
        "Contradictions between sources": [f"{c['parameter']} ({c['qualifier']})" for c in p.contradictions],
    }
