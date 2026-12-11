"""Orchestration: ingest documents, analyze, and the scripted 13-step demonstration."""
import json
from pathlib import Path

from . import approvals, equipment, execution, protocol, report, requirements, risk
from .extract import ExtractionError, extract
from .models import Project, SourceDocument

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = ROOT / "knowledge" / "equipment"

DEMO_EQUIPMENT = {
    "name": "DemoMill 5X (fictional)", "category": "5-axis CNC machining center",
    "manufacturer": "Example Machine Tools (fictional)", "model": "DM5X-100", "serial": "",
    "asset_id": "EQ-DEMO-0042", "location": "Demo cell 3",
    "purpose": "Machining orthopaedic implant components (illustrative)", "process": "CNC milling",
    "material": "Titanium alloy blanks", "parameters": "Spindle speed, coolant temperature, air pressure",
    "criticality": "High (illustrative)",
}


def analyze(project: Project, paths: list[Path]) -> Project:
    """Read every document, keep rejected ones visible, then rebuild requirements, risks and tests.

    Re-analysis replaces requirements, risks and tests, so it is refused once results exist.
    """
    if any(t.status != "Not Executed" for t in project.tests):
        raise RuntimeError("Results are already recorded. Start a new project to re-analyze documents.")
    project.documents, readable = [], []
    for number, path in enumerate(sorted(paths), 1):
        path = Path(path)
        doc = SourceDocument(f"DOC-{number:02d}", path.name, requirements.detect_type(path.name))
        try:
            readable.append((doc, extract(path)))
        except ExtractionError as exc:
            doc.status, doc.note = "rejected", str(exc)
        project.documents.append(doc)
    project.requirements, project.instruments = requirements.build(readable)
    project.contradictions = requirements.contradictions(project.requirements)
    project.risks = risk.build(project.requirements,
                               [(d, c) for d, c in readable if d.doc_type == "risk assessment"])
    project.tests = protocol.build(project)
    return project


def save(project: Project, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(project.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")


def load(path: Path) -> Project:
    return Project.from_dict(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else Project()


def _first_test(project: Project, keyword: str):
    return next(t for t in project.tests if keyword in t.objective.lower())


def run_demo(out: Path, log=print) -> Project:
    p = Project(name="CNC demonstration (fictional)")
    log("1-2. Engineer opens VPA and creates an equipment validation.")
    p.equipment = dict(DEMO_EQUIPMENT)
    key, question = equipment.next_question(p.equipment)
    log(f"3.   Details entered. VPA asks one question: {question}")
    p.equipment[key] = "SN-DEMO-12345"
    analyze(p, sorted(SAMPLES.iterdir()))
    log(f"4-5. {len(p.documents)} documents read, {len(p.requirements)} requirements extracted.")
    missing = [r for r in p.requirements if r.obligation == 'mandatory' and r.criterion_status != 'STATED']
    log(f"6.   {len(missing)} mandatory requirements lack a stated criterion; "
        f"{len(p.contradictions)} contradiction(s) between documents.")
    log(f"7.   Draft risk assessment: {len(p.risks)} risks.")
    stages = sorted({t.stage for t in p.tests}, key="DQ IQ OQ PQ".index)
    log(f"8-9. Draft protocols {'/'.join(stages)} with {len(p.tests)} test cases.")

    engineer = "Emma Engineer (fictional)"
    coolant = _first_test(p, "coolant temperature shall be between")
    execution.record(p, coolant.id, "Pass", "21.5 °C", ["coolant-reading.jpg"], engineer)
    accuracy = _first_test(p, "positioning accuracy")
    execution.record(p, accuracy.id, "Fail", "0.009 mm", ["interferometer-report.pdf"], engineer,
                     "X axis outside limit")
    interlock = _first_test(p, "guard door interlock")
    execution.record(p, interlock.id, "Pass", "Spindle stopped when the door opened", [], engineer)
    pressure = _first_test(p, "compressed air pressure shall be at least")
    execution.record(p, pressure.id, "Pass", "6.4 bar", ["gauge-photo.jpg"], engineer)
    log(f"10.  Results recorded: {coolant.id} {coolant.status}, {accuracy.id} {accuracy.status}, "
        f"{interlock.id} {interlock.status} (no evidence), {pressure.id} {pressure.status} (criterion not confirmed).")
    log(f"11.  {len(p.deviations)} deviation draft(s) opened.")

    approvals.submit(p, engineer)
    try:
        approvals.approve(p, "Liam Quality (fictional)", "Quality Assurance")
        log("13.  Approved.")
    except PermissionError as exc:
        log(f"13.  Approval correctly blocked: {exc}")
    files = report.write_all(p, out)
    save(p, out / "project.json")
    log(f"12.  Traceability matrix and draft report written to {out} ({len(files)} files).")
    return p
