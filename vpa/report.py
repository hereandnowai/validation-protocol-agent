"""Draft protocols, traceability matrix and validation summary report (Markdown and Word)."""
from pathlib import Path

from .approvals import blockers
from .equipment import FIELDS
from .models import DRAFT_MARK, NEEDS_INPUT, Project
from .traceability import gaps, matrix

BANNER = "HERE AND NOW Medical Technology Company (fictional company). Fictional demonstration data unless your own documents were uploaded."


def _cell(value) -> str:
    return str(value).replace("|", "/").replace("\n", " ")


def table(header: list[str], rows: list[list]) -> str:
    if not rows:
        return "None.\n"
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(_cell(v) for v in row) + " |" for row in rows]
    return "\n".join(lines) + "\n"


def _head(title: str, p: Project) -> str:
    state = DRAFT_MARK if p.approval["state"] != "Approved" else "Approved by a named reviewer (see approval log)"
    return f"# {title}\n\n**{state}**\n\n{BANNER}\n\n"


def requirements_md(p: Project) -> str:
    out = _head("Requirement analysis", p)
    out += table(["ID", "Requirement", "Source", "Category", "Obligation", "Criticality", "Stage", "Method",
                  "Acceptance criterion", "Status"],
                 [[r.id, r.text, f"{r.doc}, {r.ref}", r.category, r.obligation, r.criticality,
                   f"{r.stage} ({r.stage_source})", f"{r.method} ({r.method_source})",
                   f"{r.criterion_status}: {r.criterion}", r.completeness] for r in p.requirements])
    out += "\n## Contradictions between sources\n\n"
    out += table(["Parameter", "Values and sources"], [
        [f"{c['qualifier']} {c['parameter']}",
         "; ".join(f"{v['value']} {c['unit']} ({v['requirement']}, {v['source']})" for v in c["values"])]
        for c in p.contradictions])
    return out


def risks_md(p: Project) -> str:
    return _head("Validation risk assessment", p) + table(
        ["ID", "Risk", "Failure mode", "Effect", "Severity", "Occurrence", "Detectability", "Mitigation",
         "Source", "Requirements"],
        [[k.id, k.description, k.failure_mode, k.effect, k.severity, k.occurrence, k.detectability, k.mitigation,
          k.source, ", ".join(k.requirement_ids) or "-"] for k in p.risks])


def protocol_md(p: Project, stage: str) -> str:
    out = _head(f"{stage} protocol", p)
    for t in (x for x in p.tests if x.stage == stage):
        rows = [["Test ID", t.id], ["Requirement ID", ", ".join(t.requirement_ids)], ["Test objective", t.objective],
                ["Preconditions", t.preconditions], ["Required instruments", t.instruments],
                ["Calibration requirements", t.calibration],
                ["Test procedure", " ".join(f"{i}. {s}" for i, s in enumerate(t.procedure, 1))],
                ["Expected result", t.expected],
                ["Acceptance criteria", f"{t.criterion_status}: {t.criterion}"], ["Actual result", t.actual or "-"],
                ["Evidence attachment", ", ".join(t.evidence) or "-"], ["Pass/Fail status", t.status],
                ["Deviation reference", t.deviation_ref or "-"],
                ["Reviewer comments", t.comments or "-"]]
        if t.flags:
            rows.append(["VPA flags", " ".join(t.flags)])
        out += f"## {t.id}\n\n" + table(["Field", "Entry"], rows) + "\n"
    return out


def deviations_md(p: Project) -> str:
    out = _head("Deviation records", p)
    if not p.deviations:
        return out + "None.\n"
    for d in p.deviations:
        out += f"## {d.id} ({d.status})\n\n" + table(["Field", "Entry"], [
            ["Test", d.test_id], ["Requirements", ", ".join(d.requirement_ids)], ["Discrepancy", d.discrepancy],
            ["Potential impact", d.impact], ["Investigation questions", " ".join(d.questions)],
            ["Root cause areas to examine", ", ".join(d.root_cause_prompts)],
            ["CAPA considerations", "; ".join(d.capa_considerations)], ["Resolution", d.resolution or "-"],
            ["Closed by", d.closed_by or "-"]]) + "\n"
    return out


def matrix_md(p: Project) -> str:
    rows = matrix(p)
    out = _head("Requirements traceability matrix", p)
    out += table(list(rows[0].keys()), [list(r.values()) for r in rows]) if rows else "None.\n"
    out += "\n## Gaps\n\n" + table(["Gap", "Count", "Items"],
                                   [[k, len(v), ", ".join(v) or "-"] for k, v in gaps(p).items()])
    return out


def summary_md(p: Project) -> str:
    out = _head("Validation summary report", p)
    out += "## Equipment information\n\n" + table(
        ["Field", "Value"], [[label, p.equipment.get(key) or NEEDS_INPUT] for key, label, _, _ in FIELDS])
    stages = sorted({t.stage for t in p.tests}, key="DQ IQ OQ PQ".index)
    out += (f"\n## Validation scope\n\nStages with draft tests: {', '.join(stages) or 'none'}. "
            "Which stages apply, and their order, must be decided under the site's approved procedure.\n")
    out += "\n## Reference documents\n\n" + table(
        ["ID", "Document", "Type", "Read status"],
        [[d.id, d.name, d.doc_type, d.status if d.status == "ok" else f"REJECTED: {d.note}"] for d in p.documents])
    mandatory = [r for r in p.requirements if r.obligation == "mandatory"]
    out += (f"\n## Requirements summary\n\n{len(p.requirements)} requirements extracted: {len(mandatory)} mandatory, "
            f"{len(p.requirements) - len(mandatory)} recommendations or manufacturer guidance.\n")
    counts = {s: sum(t.status == s for t in p.tests) for s in ("Pass", "Fail", "Incomplete", "Not Executed")}
    out += "\n## Test execution summary\n\n" + table(["Status", "Tests"], [[k, v] for k, v in counts.items()])
    done = counts["Pass"] + counts["Fail"]
    rate = f"{counts['Pass']} of {done} tests with a Pass or Fail result passed" if done else "no Pass or Fail results yet"
    out += f"\nPass/fail statistics: {rate}.\n"
    out += "\n## Deviations\n\n" + table(["ID", "Test", "Status"], [[d.id, d.test_id, d.status] for d in p.deviations])
    out += "\n## Traceability status and outstanding actions\n\n" + table(
        ["Open item", "Count"], [[k, len(v)] for k, v in gaps(p).items() if v])
    open_items = blockers(p)
    out += "\n## Final review recommendation\n\n"
    out += ("Not ready for approval. Resolve: " + "; ".join(open_items) + ".\n" if open_items
            else "No blocking items found by VPA. An authorized reviewer must still review the evidence. "
                 "VPA does not state that the equipment is compliant or qualified.\n")
    out += "\n## Approval\n\n" + table(["Role", "Name", "Signature", "Date"], [
        ["Author", p.approval.get("author", ""), "", ""], ["Validation Lead", "", "", ""],
        ["Quality Assurance", "", "", ""]])
    if p.approval["history"]:
        out += "\n### Approval log\n\n" + table(
            ["When (UTC)", "Action", "By", "Note"],
            [[h["at"], h["action"], h["by"], h["note"]] for h in p.approval["history"]])
    return out


def to_docx(markdown: str, path: Path) -> None:
    """Minimal Markdown (headings, paragraphs, pipe tables) to Word."""
    from docx import Document

    doc = Document()
    lines = markdown.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i]); i += 1
            rows = [[c.strip() for c in b.strip("|").split("|")] for b in block if not set(b) <= {"|", "-"}]
            tbl = doc.add_table(rows=len(rows), cols=len(rows[0]))
            tbl.style = "Light Grid Accent 1"
            for r, row in enumerate(rows):
                for c, value in enumerate(row):
                    tbl.cell(r, c).text = value
            continue
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            doc.add_heading(line.lstrip("# "), level - 1)
        elif line.strip():
            doc.add_paragraph(line.replace("**", ""))
        i += 1
    doc.sections[0].header.paragraphs[0].text = DRAFT_MARK
    doc.save(path)


def write_all(p: Project, out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    files = {"requirements.md": requirements_md(p), "risk-assessment.md": risks_md(p),
             "traceability-matrix.md": matrix_md(p), "deviations.md": deviations_md(p),
             "validation-report.md": summary_md(p)}
    for stage in sorted({t.stage for t in p.tests}):
        files[f"protocol-{stage}.md"] = protocol_md(p, stage)
    written = []
    for name, text in files.items():
        (out / name).write_text(text, encoding="utf-8")
        written.append(out / name)
    to_docx(files["validation-report.md"], out / "validation-report.docx")
    return written + [out / "validation-report.docx"]
