import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import make_samples  # noqa: E402
from vpa import approvals, equipment, execution, pipeline, report, requirements, traceability  # noqa: E402
from vpa.extract import ExtractionError, extract  # noqa: E402
from vpa.models import DRAFT_MARK, NEEDS_INPUT, Project  # noqa: E402

make_samples.main()
FILES = sorted(pipeline.SAMPLES.iterdir())


@pytest.fixture
def project():
    return pipeline.analyze(Project(), FILES)


def req(p, phrase):
    return next(r for r in p.requirements if phrase in r.text)


def case_for(p, phrase):
    r = req(p, phrase)
    return next(t for t in p.tests if r.id in t.requirement_ids)


# ---------- upload and extraction ----------
def test_all_sample_documents_are_read(project):
    assert [d.status for d in project.documents] == ["ok"] * 6


def test_pdf_keeps_page_and_section():
    chunks = extract(pipeline.SAMPLES / "01_technical_specification.pdf")
    spindle = next(c for c in chunks if "spindle speed" in c.text)
    assert spindle.ref == "p. 1, section 1 Operating Limits"
    assert any(c.ref.startswith("p. 2") for c in chunks)


def test_word_keeps_section_and_table_rows():
    chunks = extract(pipeline.SAMPLES / "04_calibration_requirements.docx")
    assert any("table 1 row 2" in c.ref and c.row["instrument"] for c in chunks)


def test_excel_keeps_sheet_and_row():
    chunks = extract(pipeline.SAMPLES / "02_installation_checklist.xlsx")
    assert chunks[0].ref == "sheet 'Installation checklist' row 3"


@pytest.mark.parametrize("name,content", [("drawing.dwg", b"x"), ("broken.pdf", b"not a pdf"),
                                          ("broken.docx", b"nope"), ("empty.xlsx", b"")])
def test_invalid_documents_are_rejected_not_guessed(tmp_path, name, content):
    path = tmp_path / name
    path.write_bytes(content)
    with pytest.raises(ExtractionError):
        extract(path)
    p = pipeline.analyze(Project(), [path])
    assert p.documents[0].status == "rejected" and p.requirements == []


# ---------- requirements and missing information ----------
def test_requirement_has_every_field(project):
    r = req(project, "positioning accuracy")
    assert r.id.startswith("REQ-") and r.doc and r.ref and r.category == "performance"
    assert r.stage == "PQ" and r.method and r.criterion_status == "STATED"
    assert r.completeness.startswith("Incomplete: criticality")


def test_vague_and_missing_criteria_are_flagged(project):
    assert req(project, "adequate surface finish").criterion_status == "AMBIGUOUS"
    assert req(project, "emergency stop").criterion_status == "MISSING"
    assert req(project, "Protective earth").criterion_status == "MISSING"   # "TBD" is not a criterion


def test_numeric_shall_limit_is_only_proposed(project):
    assert req(project, "maximum spindle speed shall be").criterion_status == "PROPOSED"


def test_guidance_and_recommendations_never_become_mandatory(project):
    assert req(project, "warm up the spindle").obligation == "manufacturer guidance"
    assert req(project, "Guard doors must be closed").obligation == "manufacturer guidance"
    assert req(project, "relative humidity").obligation == "recommendation"
    covered = {rid for t in project.tests for rid in t.requirement_ids}
    assert not covered & {r.id for r in project.requirements if r.obligation != "mandatory"}


def test_missing_equipment_fields_one_question_at_a_time():
    e = dict(pipeline.DEMO_EQUIPMENT)
    assert [k for k, _ in equipment.missing(e)] == ["serial"]
    assert equipment.next_question(e)[0] == "serial"
    e["serial"] = "X1"
    assert equipment.next_question(e) is None


def test_contradiction_between_documents(project):
    (c,) = project.contradictions
    assert c["parameter"] == "spindle speed"
    assert {v["value"] for v in c["values"]} == {"12000", "10000"}
    assert all(v["source"] for v in c["values"])


# ---------- hallucination checks ----------
def _source_text():
    return " ".join(c.text for f in FILES for c in extract(f))


def test_no_number_in_any_criterion_is_invented(project):
    source = set(re.findall(r"\d+(?:\.\d+)?", _source_text()))
    for t in project.tests:
        for value in (t.criterion, t.expected, t.instruments):
            cleaned = re.sub(r"\(.*?row \d+\)|0\d_\S+", "", value)   # drop source references
            assert set(re.findall(r"\d+(?:\.\d+)?", cleaned)) <= source, (t.id, value)


def test_requirement_text_is_verbatim_from_a_source(project):
    source = _source_text()
    for r in project.requirements:
        assert r.text in source, r.id


def test_procedures_contain_no_numbers(project):
    for t in project.tests:
        assert not re.search(r"\d", " ".join(t.procedure)), t.id


def test_risk_scores_are_copied_or_blank_never_invented(project):
    suggested = [k for k in project.risks if k.source.startswith("VPA suggestion")]
    assert suggested and all((k.severity, k.occurrence, k.detectability) == (NEEDS_INPUT,) * 3 for k in suggested)
    drift = next(k for k in project.risks if k.description == "Coolant temperature drift")
    assert (drift.severity, drift.occurrence, drift.detectability) == ("6", NEEDS_INPUT, NEEDS_INPUT)


# ---------- protocols and execution ----------
def test_protocols_cover_stages_with_all_fourteen_fields(project):
    assert {t.stage for t in project.tests} == {"DQ", "IQ", "OQ", "PQ"}
    text = report.protocol_md(project, "OQ")
    for field in ["Test ID", "Requirement ID", "Test objective", "Preconditions", "Required instruments",
                  "Calibration requirements", "Test procedure", "Expected result", "Acceptance criteria",
                  "Actual result", "Evidence attachment", "Pass/Fail status", "Deviation reference",
                  "Reviewer comments"]:
        assert field in text
    assert DRAFT_MARK in text


@pytest.mark.parametrize("criterion,actual,expected", [
    ("coolant temperature 18 to 24 °C", "21.5 °C", "within"),
    ("coolant temperature 18 to 24 °C", "25 °C", "outside"),
    ("error no more than 0.005 mm", "0.004 mm", "within"),
    ("error no more than 0.005 mm", "0.009 mm", "outside"),
    ("pressure at least 6 bar", "5.2 bar", "outside"),
    ("pressure at least 6 bar", "87 psi", "cannot compare"),
    ("spindle stops when door opens", "it stopped", "cannot compare"),
])
def test_comparison(criterion, actual, expected):
    assert execution.compare(criterion, actual) == expected


def test_pass_needs_criterion_and_evidence(project):
    t = case_for(project, "emergency stop")
    execution.record(project, t.id, "Pass", "reachable", ["photo.jpg"], "Emma")
    assert t.status == "Incomplete"
    t2 = case_for(project, "guard door interlock")
    execution.record(project, t2.id, "Pass", "spindle stopped", [], "Emma")
    assert t2.status == "Incomplete"


def test_pass_with_value_outside_limit_is_not_passed(project):
    t = case_for(project, "positioning accuracy")
    execution.record(project, t.id, "Pass", "0.009 mm", ["r.pdf"], "Emma")
    assert t.status == "Incomplete" and any("DISCREPANCY" in f for f in t.flags)
    assert project.deviations[0].test_id == t.id


@pytest.mark.parametrize("actual", ["87 psi", "6.4", "fine"])
def test_numeric_criterion_cannot_pass_without_a_comparable_value(project, actual):
    t = case_for(project, "compressed air pressure shall be at least")
    execution.confirm_criterion(t, "pressure at least 6 bar", "Emma")
    execution.record(project, t.id, "Pass", actual, ["gauge.jpg"], "Emma")
    assert t.status == "Incomplete" and any("bar" in f for f in t.flags)


def test_engineer_can_confirm_a_proposed_criterion(project):
    t = case_for(project, "compressed air pressure shall be at least")
    execution.confirm_criterion(t, "pressure at least 6 bar", "Emma")
    execution.record(project, t.id, "Pass", "6.4 bar", ["gauge.jpg"], "Emma")
    assert t.status == "Pass" and t.confirmed_by == "Emma"


@pytest.mark.parametrize("name", ["VPA", "agent", "Copilot", "", "Validation Protocol Agent"])
def test_agent_cannot_act_as_a_person(project, name):
    with pytest.raises(PermissionError):
        execution.confirm_criterion(project.tests[0], "x", name)
    with pytest.raises(PermissionError):
        approvals.approve(project, name, "Quality Assurance")


# ---------- deviations, traceability, approval, report ----------
def test_deviation_workflow(project):
    t = case_for(project, "positioning accuracy")
    execution.record(project, t.id, "Fail", "0.009 mm", ["r.pdf"], "Emma")
    (dev,) = project.deviations
    assert dev.requirement_ids == t.requirement_ids and "0.009 mm" in dev.discrepancy
    assert dev.questions and dev.status.startswith("Open")
    with pytest.raises(ValueError):
        execution.close_deviation(project, dev.id, "  ", "Liam")
    execution.close_deviation(project, dev.id, "Axis recalibrated, retest planned", "Liam")
    assert dev.status == "Closed" and dev.closed_by == "Liam"


def test_traceability_links_and_gaps(project):
    t = case_for(project, "positioning accuracy")
    execution.record(project, t.id, "Fail", "0.009 mm", ["r.pdf"], "Emma")
    row = next(r for r in traceability.matrix(project) if r["Requirement"] == t.requirement_ids[0])
    assert row["Tests"] == t.id and row["Results"] == "Fail" and row["Deviations"] == "DEV-001"
    assert row["Risks"] != "-"
    gaps = traceability.gaps(project)
    assert gaps["Failed tests"] == [t.id] and gaps["Unresolved deviations"] == ["DEV-001"]
    assert gaps["Mandatory requirements without tests"] == []
    project.tests[0].requirement_ids = ["REQ-999"]
    assert traceability.gaps(project)["Tests without a linked requirement"] == [project.tests[0].id]


def test_approval_rules(project):
    with pytest.raises(PermissionError, match="submitted"):
        approvals.approve(project, "Liam", "Quality Assurance")
    approvals.submit(project, "Emma")
    with pytest.raises(PermissionError, match="Role"):
        approvals.approve(project, "Liam", "Manufacturing Engineer")
    with pytest.raises(PermissionError, match="author"):
        approvals.approve(project, "Emma", "Quality Assurance")
    with pytest.raises(PermissionError, match="open"):
        approvals.approve(project, "Liam", "Quality Assurance")
    assert project.approval["state"] == "In Review"


def test_approval_succeeds_only_when_everything_is_closed(project):
    project.contradictions = []          # stands for: the engineer resolved the source conflict
    for t in project.tests:
        execution.confirm_criterion(t, "observed as specified", "Emma")
        execution.record(project, t.id, "Pass", "observed", ["e.pdf"], "Emma")
    approvals.submit(project, "Emma")
    approvals.approve(project, "Liam", "Quality Assurance")
    assert project.approval["state"] == "Approved"
    assert "Approved by a named reviewer" in report.summary_md(project)


def test_report_is_draft_and_never_claims_compliance(project, tmp_path):
    files = report.write_all(project, tmp_path)
    text = (tmp_path / "validation-report.md").read_text()
    assert DRAFT_MARK in text and "Not ready for approval" in text
    assert not re.search(r"is (compliant|qualified|certified)", text)
    assert (tmp_path / "validation-report.docx") in files


def test_demo_runs_and_survives_save_load(tmp_path):
    p = pipeline.run_demo(tmp_path, log=lambda _: None)
    assert pipeline.load(tmp_path / "project.json").to_dict() == p.to_dict()
    with pytest.raises(RuntimeError):
        pipeline.analyze(p, FILES)
