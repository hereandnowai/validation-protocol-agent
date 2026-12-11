"""Data model. Mirrors the Dataverse tables in docs/06-dataverse-data-model.md."""
from dataclasses import asdict, dataclass, field

MISSING = "MISSING"
NEEDS_INPUT = "REQUIRES ENGINEERING INPUT"
DRAFT_MARK = "DRAFT - REQUIRES REVIEW AND APPROVAL"


@dataclass
class Chunk:
    text: str
    ref: str
    row: dict | None = None


@dataclass
class SourceDocument:
    id: str
    name: str
    doc_type: str
    status: str = "ok"          # ok | rejected
    note: str = ""


@dataclass
class Requirement:
    id: str
    text: str
    doc: str
    ref: str
    category: str
    obligation: str             # mandatory | recommendation | manufacturer guidance
    stage: str
    stage_source: str           # stated | suggested by VPA
    method: str
    method_source: str
    criticality: str
    criterion: str
    criterion_status: str       # STATED | PROPOSED | MISSING | AMBIGUOUS
    source_id: str = ""
    params: list = field(default_factory=list)

    @property
    def completeness(self) -> str:
        if self.criterion_status == "STATED" and self.criticality != NEEDS_INPUT:
            return "Complete"
        gaps = []
        if self.criterion_status != "STATED":
            gaps.append(f"acceptance criterion {self.criterion_status}")
        if self.criticality == NEEDS_INPUT:
            gaps.append("criticality not set")
        return "Incomplete: " + ", ".join(gaps)


@dataclass
class Risk:
    id: str
    description: str
    failure_mode: str
    effect: str
    severity: str
    occurrence: str
    detectability: str
    mitigation: str
    verification: str
    source: str                 # document reference, or "VPA suggestion"
    requirement_ids: list = field(default_factory=list)
    status: str = "DRAFT"


@dataclass
class TestCase:
    id: str
    stage: str
    requirement_ids: list
    objective: str
    preconditions: str
    instruments: str
    calibration: str
    procedure: list
    expected: str
    criterion: str
    criterion_status: str       # STATED | CONFIRMED | PROPOSED | MISSING | AMBIGUOUS
    actual: str = ""
    evidence: list = field(default_factory=list)
    status: str = "Not Executed"   # Pass | Fail | Incomplete | Not Executed
    deviation_ref: str = ""
    comments: str = ""
    flags: list = field(default_factory=list)
    executed_by: str = ""
    confirmed_by: str = ""


@dataclass
class Deviation:
    id: str
    test_id: str
    requirement_ids: list
    discrepancy: str
    impact: str
    questions: list
    root_cause_prompts: list
    capa_considerations: list
    status: str = "Open - requires human review"
    resolution: str = ""
    closed_by: str = ""


@dataclass
class Project:
    name: str = "Equipment validation"
    equipment: dict = field(default_factory=dict)
    documents: list = field(default_factory=list)
    requirements: list = field(default_factory=list)
    contradictions: list = field(default_factory=list)
    instruments: list = field(default_factory=list)
    risks: list = field(default_factory=list)
    tests: list = field(default_factory=list)
    deviations: list = field(default_factory=list)
    approval: dict = field(default_factory=lambda: {"state": "Draft", "history": []})

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Project":
        d = dict(d)
        d["documents"] = [SourceDocument(**x) for x in d.get("documents", [])]
        d["requirements"] = [Requirement(**x) for x in d.get("requirements", [])]
        d["risks"] = [Risk(**x) for x in d.get("risks", [])]
        d["tests"] = [TestCase(**x) for x in d.get("tests", [])]
        d["deviations"] = [Deviation(**x) for x in d.get("deviations", [])]
        return cls(**d)

    def requirement(self, rid: str):
        return next((r for r in self.requirements if r.id == rid), None)

    def test(self, tid: str):
        return next((t for t in self.tests if t.id == tid), None)
