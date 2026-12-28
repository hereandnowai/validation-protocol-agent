"""Local demonstration web interface (standard library only). Binds to 127.0.0.1.

Classroom prototype: there is no sign-in. Names typed into forms are recorded as given;
real identity, roles and e-signatures belong to Microsoft Entra ID, Dataverse and Approvals.
"""
import html
import re
import uuid
from email.parser import BytesParser
from email.policy import default as email_policy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

from . import approvals, equipment, execution, pipeline, report, traceability
from .extract import SUPPORTED, extract, ExtractionError
from .models import DRAFT_MARK, Project

ROOT = pipeline.ROOT
WORK = ROOT / "workspace"
MAX_UPLOAD = 25 * 1024 * 1024
NAV = [("/", "Dashboard"), ("/equipment", "Equipment Register"), ("/documents", "Document Analysis"),
       ("/requirements", "Requirement Analysis"), ("/risks", "Risk Assessment"), ("/protocols", "Validation Protocols"),
       ("/execution", "Test Execution"), ("/deviations", "Deviations"), ("/traceability", "Traceability Matrix"),
       ("/report", "Validation Reports"), ("/approvals", "Review and Approvals")]
CSS = """body{font:15px/1.45 -apple-system,Segoe UI,sans-serif;margin:0;display:flex;background:#f4f9fc;color:#17202a}
nav{width:210px;background:#fff;border-right:1px solid #d6e4ee;padding:16px;min-height:100vh}
nav a{display:block;padding:7px 8px;color:#134e6f;text-decoration:none;border-radius:6px}
nav a.on{background:#d9eef9;font-weight:600}main{flex:1;padding:22px 28px;min-width:0}
table{border-collapse:collapse;background:#fff;margin:8px 0 18px;max-width:100%}
td,th{border:1px solid #d6e4ee;padding:6px 8px;vertical-align:top;text-align:left;font-size:13px}th{background:#eaf5fb}
.draft{background:#fff4ce;border:1px solid #e5c200;padding:7px 10px;border-radius:6px;font-weight:600}
.msg{background:#fde7e9;border:1px solid #d13438;padding:8px 10px;border-radius:6px;margin:8px 0}
.Pass{background:#dff6dd}.Fail{background:#fde7e9}.Incomplete{background:#fff4ce}
input,select,textarea{font:inherit;padding:5px;margin:2px 0}button{font:inherit;padding:6px 14px;cursor:pointer}
form.card{background:#fff;border:1px solid #d6e4ee;border-radius:8px;padding:12px 14px;margin:10px 0;max-width:760px}"""

e = html.escape


def _td(c: str) -> str:
    status = f" class='{c}'" if c in ("Pass", "Fail", "Incomplete") else ""
    return f"<td{status}>{e(c)}</td>"


def md_to_html(text: str) -> str:
    out, rows = [], []

    def flush():
        if rows:
            head, *body = rows
            out.append("<table><tr>" + "".join(f"<th>{e(c)}</th>" for c in head) + "</tr>" + "".join(
                "<tr>" + "".join(_td(c) for c in r) + "</tr>" for r in body) + "</table>")
            rows.clear()

    for line in text.splitlines():
        if line.startswith("|"):
            if not set(line) <= {"|", "-"}:
                rows.append([c.strip() for c in line.strip("|").split("|")])
            continue
        flush()
        if line.startswith("#"):
            level = min(len(line) - len(line.lstrip("#")), 4)
            out.append(f"<h{level}>{e(line.lstrip('# '))}</h{level}>")
        elif line.startswith("**"):
            out.append(f"<div class='draft'>{e(line.strip('*'))}</div>")
        elif line.strip():
            out.append(f"<p>{e(line)}</p>")
    flush()
    return "\n".join(out)


def options(values, selected=""):
    return "".join(f"<option{' selected' if v == selected else ''}>{e(v)}</option>" for v in values)


def safe_name(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", Path(name).name).lstrip(".") or "file"


# ---------- pages ----------
def page_dashboard(p):
    gaps = traceability.gaps(p)
    rows = [["Documents", len(p.documents)], ["Requirements", len(p.requirements)], ["Risks", len(p.risks)],
            ["Test cases", len(p.tests)], ["Deviations", len(p.deviations)], ["Approval state", p.approval["state"]]]
    rows += [[k, len(v)] for k, v in gaps.items() if v]
    body = f"<p><b>HERE AND NOW Medical Technology Company</b></p><h1>VPA: Validation Protocol Agent</h1><div class='draft'>{DRAFT_MARK}</div>"
    body += "<p>Your AI assistant for equipment validation. This local prototype shows the data and rules; " \
            "the conversation lives in the Copilot Studio agent.</p>"
    body += md_to_html(report.table(["Item", "Value"], rows))
    body += ("<form class='card' method='post' action='/demo'><b>Create Equipment Validation</b><br>"
             "Load the fictional CNC demonstration (replaces the current project). "
             "<button>Load demonstration</button></form>"
             "<form class='card' method='post' action='/new'>Or start an empty project. "
             "<button>New empty project</button></form>")
    return body


def page_equipment(p):
    question = equipment.next_question(p.equipment)
    body = "<h1>Equipment Register</h1>"
    body += (f"<div class='draft'>VPA asks: {e(question[1])}</div>" if question
             else "<p>All mandatory fields are filled.</p>")
    body += "<form class='card' method='post' action='/equipment'><table>"
    for key, label, mandatory, _ in equipment.FIELDS:
        body += (f"<tr><td>{e(label)}{' *' if mandatory else ''}</td><td><input name='{key}' size='60' "
                 f"value='{e(p.equipment.get(key, ''), quote=True)}'></td></tr>")
    return body + "</table><button>Save</button></form>"


def page_documents(p):
    body = "<h1>Document Analysis</h1><p>PDF, Word (.docx) and Excel (.xlsx). Drawings and photographs " \
           "are not read; review them yourself.</p>"
    body += ("<form class='card' method='post' action='/documents' enctype='multipart/form-data'>"
             "<input type='file' name='files' multiple required> <button>Upload and analyze</button></form>")
    body += md_to_html(report.table(["ID", "Document", "Detected type", "Status"], [
        [d.id, d.name, d.doc_type, d.status if d.status == "ok" else f"rejected: {d.note}"] for d in p.documents]))
    for d in p.documents:
        path = WORK / "documents" / d.name
        if d.status == "ok" and path.exists():
            try:
                chunks = extract(path)[:12]
            except ExtractionError:
                continue
            body += f"<details><summary>Preview: {e(d.name)}</summary>" + md_to_html(
                report.table(["Where", "Text"], [[c.ref, c.text] for c in chunks])) + "</details>"
    return body


def page_protocols(p):
    return "".join(md_to_html(report.protocol_md(p, s)) for s in ("DQ", "IQ", "OQ", "PQ")
                   if any(t.stage == s for t in p.tests)) or "<h1>Validation Protocols</h1><p>No tests yet.</p>"


def page_execution(p):
    body = "<h1>Test Execution</h1>"
    body += md_to_html(report.table(["Test", "Objective", "Criterion", "Status", "Flags"], [
        [t.id, t.objective, f"{t.criterion_status}: {t.criterion}", t.status, " ".join(t.flags) or "-"]
        for t in p.tests]))
    if not p.tests:
        return body
    ids = [t.id for t in p.tests]
    body += ("<form class='card' method='post' action='/confirm'><b>Confirm an acceptance criterion</b><br>"
             f"<select name='test'>{options(ids)}</select> <input name='criterion' size='60' required "
             "placeholder='criterion from your approved source'><br><input name='engineer' required "
             "placeholder='your name'> <button>Confirm</button></form>")
    body += ("<form class='card' method='post' action='/record' enctype='multipart/form-data'><b>Record a result</b>"
             f"<br><select name='test'>{options(ids)}</select> <select name='status'>"
             f"{options(['Not Executed', 'Pass', 'Fail'])}</select><br>"
             "<input name='actual' size='60' placeholder='actual result, with unit'><br>"
             "<textarea name='comments' cols='60' rows='2' placeholder='observations'></textarea><br>"
             "Evidence: <input type='file' name='evidence' multiple><br>"
             "<input name='engineer' required placeholder='your name'> <button>Record</button></form>")
    return body


def page_deviations(p):
    body = md_to_html(report.deviations_md(p))
    open_ids = [d.id for d in p.deviations if not d.closed_by]
    if open_ids:
        body += ("<form class='card' method='post' action='/close'><b>Close a deviation (reviewer)</b><br>"
                 f"<select name='dev'>{options(open_ids)}</select><br><textarea name='resolution' cols='60' rows='3' "
                 "required placeholder='root cause, actions, outcome'></textarea><br>"
                 "<input name='reviewer' required placeholder='reviewer name'> <button>Close</button></form>")
    return body


def page_report(p):
    return md_to_html(report.summary_md(p)) + "<p><a href='/download'>Download Word report</a></p>"


def page_approvals(p):
    blockers = approvals.blockers(p)
    body = f"<h1>Review and Approvals</h1><p>State: <b>{e(p.approval['state'])}</b></p>"
    body += md_to_html(report.table(["Blocking items"], [[b] for b in blockers]))
    body += ("<form class='card' method='post' action='/submit'><input name='author' required "
             "placeholder='author name'> <button>Submit for review</button></form>")
    body += ("<form class='card' method='post' action='/approve'><input name='reviewer' required "
             f"placeholder='reviewer name'> <select name='role'>{options(approvals.APPROVER_ROLES)}</select> "
             "<button>Approve</button></form>")
    body += md_to_html(report.table(["When", "Action", "By", "Note"], [
        [h["at"], h["action"], h["by"], h["note"]] for h in p.approval["history"]]))
    return body


PAGES = {"/": page_dashboard, "/equipment": page_equipment, "/documents": page_documents,
         "/requirements": lambda p: md_to_html(report.requirements_md(p)),
         "/risks": lambda p: md_to_html(report.risks_md(p)), "/protocols": page_protocols,
         "/execution": page_execution, "/deviations": page_deviations,
         "/traceability": lambda p: md_to_html(report.matrix_md(p)), "/report": page_report,
         "/approvals": page_approvals}


def state_path() -> Path:
    return WORK / "project.json"


CHANGES_CONTENT = ("/equipment", "/documents", "/confirm", "/record", "/close")


def handle_post(path: str, fields: dict, files: dict) -> str:
    """Apply one form submission and return the page to show next."""
    get = lambda k: fields.get(k, "").strip()
    p = pipeline.load(state_path())
    nxt = path
    if path == "/demo":
        p = pipeline.run_demo(WORK / "outputs", log=lambda _: None)
        (WORK / "documents").mkdir(parents=True, exist_ok=True)
        for f in pipeline.SAMPLES.iterdir():
            (WORK / "documents" / f.name).write_bytes(f.read_bytes())
        nxt = "/"
    elif path == "/new":
        p, nxt = Project(), "/equipment"
        for f in (WORK / "documents").glob("*"):
            f.unlink()
    elif path == "/equipment":
        p.equipment = {key: get(key) for key, *_ in equipment.FIELDS}
    elif path == "/documents":
        folder = WORK / "documents"
        folder.mkdir(parents=True, exist_ok=True)
        if any(t.status != "Not Executed" for t in p.tests):
            raise RuntimeError("Results are already recorded. Start a new project to re-analyze documents.")
        for name, data in files.get("files", []):
            (folder / safe_name(name)).write_bytes(data)
        pipeline.analyze(p, [f for f in folder.iterdir() if f.is_file()])
    elif path == "/confirm":
        test = p.test(get("test"))
        execution.confirm_criterion(test, get("criterion"), get("engineer"))
        nxt = "/execution"
    elif path == "/record":
        names = []
        for name, data in files.get("evidence", []):
            folder = WORK / "evidence"
            folder.mkdir(parents=True, exist_ok=True)
            stored = f"{uuid.uuid4().hex[:8]}_{safe_name(name)}"
            (folder / stored).write_bytes(data)
            names.append(stored)
        previous = p.test(get("test"))
        execution.record(p, get("test"), get("status"), get("actual"), names or previous.evidence,
                         get("engineer"), get("comments"))
        nxt = "/execution"
    elif path == "/close":
        execution.close_deviation(p, get("dev"), get("resolution"), get("reviewer"))
        nxt = "/deviations"
    elif path == "/submit":
        approvals.submit(p, get("author"))
        nxt = "/approvals"
    elif path == "/approve":
        approvals.approve(p, get("reviewer"), get("role"))
        nxt = "/approvals"
    else:
        raise KeyError(path)
    if path in CHANGES_CONTENT and p.approval["state"] != "Draft":
        p.approval["state"] = "Draft"          # any content change voids the review or approval
        approvals.log_change(p, path.strip("/"))
    pipeline.save(p, state_path())
    return nxt


def parse_body(content_type: str, body: bytes) -> tuple[dict, dict]:
    if content_type.startswith("multipart/form-data"):
        message = BytesParser(policy=email_policy).parsebytes(
            b"Content-Type: " + content_type.encode("latin-1") + b"\r\n\r\n" + body)
        fields, files = {}, {}
        for part in message.iter_parts():
            name = part.get_param("name", header="content-disposition")
            filename = part.get_filename()
            data = part.get_payload(decode=True) or b""
            if filename is None:
                fields[name] = data.decode("utf-8", "replace")
            elif filename:
                files.setdefault(name, []).append((filename, data))
        return fields, files
    return {k: v[0] for k, v in parse_qs(body.decode("utf-8", "replace")).items()}, {}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _local(self) -> bool:
        """Reject DNS-rebinding and cross-site posts to this local server."""
        host = (self.headers.get("Host") or "").split(":")[0]
        origin = self.headers.get("Origin")
        return host in ("127.0.0.1", "localhost") and (
            not origin or urlparse(origin).hostname in ("127.0.0.1", "localhost"))

    def _send(self, status, body: bytes, ctype="text/html; charset=utf-8", extra=()):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in extra:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self._local():
            return self._send(403, b"forbidden")
        url = urlparse(self.path)
        p = pipeline.load(state_path())
        if url.path == "/download":
            out = WORK / "outputs"
            report.write_all(p, out)
            return self._send(200, (out / "validation-report.docx").read_bytes(), "application/octet-stream",
                              [("Content-Disposition", "attachment; filename=validation-report.docx")])
        if url.path not in PAGES:
            return self._send(404, b"not found")
        nav = "".join(f"<a href='{u}'{' class=on' if u == url.path else ''}>{e(n)}</a>" for u, n in NAV)
        msg = parse_qs(url.query).get("msg", [""])[0]
        banner = f"<div class='msg'>{e(msg)}</div>" if msg else ""
        page = (f"<!doctype html><meta charset='utf-8'><title>VPA</title><style>{CSS}</style><nav><b>VPA</b>{nav}</nav>"
                f"<main>{banner}{PAGES[url.path](p)}</main>")
        self._send(200, page.encode("utf-8"))

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not self._local() or length > MAX_UPLOAD:
            return self._send(403, b"forbidden or too large")
        fields, files = parse_body(self.headers.get("Content-Type", ""), self.rfile.read(length))
        path = urlparse(self.path).path
        try:
            target = handle_post(path, fields, files)
        except (PermissionError, ValueError, RuntimeError, KeyError, AttributeError, StopIteration) as exc:
            back = {"/record": "/execution", "/confirm": "/execution", "/close": "/deviations",
                    "/submit": "/approvals", "/approve": "/approvals"}.get(path, path if path in PAGES else "/")
            target = f"{back}?msg={quote(str(exc))}"
        self._send(303, b"", extra=[("Location", target)])


def serve(port: int = 8765) -> None:
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"VPA demonstration: http://127.0.0.1:{port}  (Ctrl+C to stop)")
    server.serve_forever()
