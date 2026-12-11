"""Draft DQ/IQ/OQ/PQ test cases from requirements."""
from .models import NEEDS_INPUT, Project, Requirement, TestCase

STAGES = ("DQ", "IQ", "OQ", "PQ")
PRECONDITIONS = {
    "DQ": "Design documents are available for review.",
    "IQ": "Equipment delivered and positioned. Required documents on hand.",
    "OQ": "IQ complete or deviations accepted by an authorized person. Operator trained.",
    "PQ": "OQ complete. Approved production process, material and sample plan available.",
}
PROCEDURE = {
    "DQ": ["Review the design document that addresses this requirement.", "Record where the design meets it.",
           "Record any gap."],
    "IQ": ["Inspect the installed item against the requirement.", "Record what was observed.",
           "Attach a photograph or document as evidence."],
    "OQ": ["Set the equipment to the test condition.", f"Test points and number of repeats: {NEEDS_INPUT}.",
           "Operate the function and record each measured value.", "Attach the evidence."],
    "PQ": ["Run under defined production conditions.", f"Sample size and number of batches: {NEEDS_INPUT}.",
           "Inspect the output and record results.", "Attach the evidence."],
}


def testable(r: Requirement) -> bool:
    """Recommendations and manufacturer guidance are listed, not silently turned into tests."""
    return r.obligation == "mandatory"


def _instrument(r: Requirement, instruments: list[dict]) -> tuple[str, str]:
    names = {p["name"] for p in r.params}
    for item in instruments:
        if item["parameter"] in names:
            return (f"{item['instrument']} ({item['source']})",
                    f"Calibration interval: {item['interval']}; certificate must be current")
    return NEEDS_INPUT, NEEDS_INPUT


def build(project: Project) -> list[TestCase]:
    tests, counts = [], {}
    for r in sorted(project.requirements, key=lambda x: (STAGES.index(x.stage), x.id)):
        if not testable(r):
            continue
        counts[r.stage] = counts.get(r.stage, 0) + 1
        if r.criterion_status == "STATED":
            expected = r.criterion
        elif r.criterion_status == "PROPOSED":
            expected = f"PROPOSED from specification, engineer must confirm: {r.criterion}"
        else:
            expected = NEEDS_INPUT
        instrument, calibration = _instrument(r, project.instruments)
        tests.append(TestCase(
            id=f"TC-{r.stage}-{counts[r.stage]:03d}", stage=r.stage, requirement_ids=[r.id],
            objective=f"Verify: {r.text}",
            preconditions=PRECONDITIONS[r.stage], instruments=instrument, calibration=calibration,
            procedure=PROCEDURE[r.stage], expected=expected,
            criterion=r.criterion if r.criterion_status in ("STATED", "PROPOSED") else NEEDS_INPUT,
            criterion_status=r.criterion_status))
    return tests
