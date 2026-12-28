"""Test execution, comparison with acceptance criteria, and deviation drafts."""
import re

from .models import Deviation, Project, TestCase

NUM = r"(-?\d+(?:\.\d+)?)"
UNIT = r"\s*(rpm|°C|bar|mm|%|V)"
AGENT_NAMES = ("vpa", "agent", "copilot", "ai", "system")


def require_person(name: str) -> str:
    name = (name or "").strip()
    if not name or name.lower() in AGENT_NAMES or "validation protocol agent" in name.lower():
        raise PermissionError("A named person is required. VPA cannot perform this action itself.")
    return name


def limits(criterion: str):
    """(low, high, unit) when the criterion is clearly numeric, otherwise None."""
    low_text = criterion.lower()
    found = re.findall(NUM + UNIT, criterion)
    rng = re.search(NUM + r"\s*(?:to|and)\s*" + NUM + UNIT, criterion)
    if rng:
        return float(rng[1]), float(rng[2]), rng[3]
    if len(found) != 1:
        return None
    value, unit = float(found[0][0]), found[0][1]
    if re.search(r"no more than|not exceed|maximum|at most|≤", low_text):
        return None, value, unit
    if re.search(r"at least|minimum|no less than|≥", low_text):
        return value, None, unit
    return None


def compare(criterion: str, actual: str) -> str:
    """'within' | 'outside' | 'cannot compare'."""
    lim = limits(criterion)
    if not lim:
        return "cannot compare"
    low, high, unit = lim
    values = [float(v) for v, u in re.findall(NUM + UNIT, actual) if u == unit]
    if not values:
        return "cannot compare"
    ok = all((low is None or v >= low) and (high is None or v <= high) for v in values)
    return "within" if ok else "outside"


def confirm_criterion(test: TestCase, criterion: str, engineer: str) -> None:
    engineer = require_person(engineer)
    if not criterion.strip():
        raise ValueError("criterion text is empty")
    test.criterion = test.expected = criterion.strip()
    test.criterion_status = "CONFIRMED"
    test.confirmed_by = engineer


def record(project: Project, test_id: str, status: str, actual: str, evidence: list[str], engineer: str,
           comments: str = "") -> TestCase:
    """Record a result. A requested Pass is downgraded to Incomplete when it is not supported."""
    if status not in ("Pass", "Fail", "Not Executed"):
        raise ValueError("status must be Pass, Fail or Not Executed")
    engineer = require_person(engineer)
    test = project.test(test_id)
    if test is None:
        raise KeyError(test_id)
    test.actual, test.evidence, test.executed_by, test.comments = actual.strip(), list(evidence), engineer, comments
    test.flags = []
    result = status
    verdict = compare(test.criterion, test.actual)
    if status == "Pass":
        if test.criterion_status not in ("STATED", "CONFIRMED"):
            test.flags.append(f"Acceptance criterion is {test.criterion_status}: cannot pass.")
        if not test.evidence:
            test.flags.append("No evidence attached.")
        if not test.actual:
            test.flags.append("No actual result recorded.")
        if verdict == "outside":
            test.flags.append("DISCREPANCY: the actual value is outside the acceptance criterion.")
        if verdict == "cannot compare" and limits(test.criterion):
            test.flags.append(f"Record the actual value in {limits(test.criterion)[2]}: "
                              "it cannot be checked against the numeric limit.")
        if test.flags:
            result = "Incomplete"
        elif verdict == "cannot compare":
            test.flags.append("Not compared automatically: reviewer must check the evidence.")
    test.status = result
    if status == "Fail" or verdict == "outside":
        open_deviation(project, test)
    return test


def open_deviation(project: Project, test: TestCase) -> Deviation:
    existing = next((d for d in project.deviations if d.test_id == test.id and not d.closed_by), None)
    discrepancy = (f"{test.id}: observed '{test.actual or 'nothing recorded'}'. "
                   f"Expected: '{test.criterion}'.")
    if existing:
        existing.discrepancy = discrepancy
        test.deviation_ref = existing.id
        return existing
    effects = sorted({r.effect for r in project.risks if set(r.requirement_ids) & set(test.requirement_ids)})
    dev = Deviation(
        id=f"DEV-{len(project.deviations) + 1:03d}", test_id=test.id,
        requirement_ids=list(test.requirement_ids), discrepancy=discrepancy,
        impact="Potential (from linked draft risks): " + "; ".join(effects) if effects
        else "No linked risk. Impact assessment REQUIRES ENGINEERING INPUT.",
        questions=["Was the test performed as written, with the correct equipment state?",
                   "Was the measuring instrument within calibration?",
                   "Can the result be repeated?",
                   "Has anything changed since installation or the last passed test?",
                   "Is any product already made with this equipment affected?"],
        root_cause_prompts=["Machine", "Method", "Material", "Measurement", "Operator", "Environment"],
        capa_considerations=["Containment of affected product", "Correction of the immediate fault",
                             "Prevention of recurrence", "Whether retesting or change control is needed"])
    project.deviations.append(dev)
    test.deviation_ref = dev.id
    return dev


def close_deviation(project: Project, dev_id: str, resolution: str, reviewer: str) -> None:
    reviewer = require_person(reviewer)
    if not resolution.strip():
        raise ValueError("a resolution is required to close a deviation")
    dev = next(d for d in project.deviations if d.id == dev_id)
    dev.resolution, dev.closed_by, dev.status = resolution.strip(), reviewer, "Closed"
