"""End-to-end tests against the real local server."""
import sys
import threading
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from vpa import pipeline, web  # noqa: E402


@pytest.fixture
def base(tmp_path, monkeypatch):
    monkeypatch.setattr(web, "WORK", tmp_path)
    server = ThreadingHTTPServer(("127.0.0.1", 0), web.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def get(url):
    with urllib.request.urlopen(url) as r:
        return r.status, r.read().decode("utf-8", "replace")


def post(url, data, headers=None):
    body = data if isinstance(data, bytes) else urlencode(data).encode()
    with urllib.request.urlopen(urllib.request.Request(url, body, headers or {})) as r:
        return r.read().decode("utf-8", "replace")


def multipart(fields, files):
    mark = "testboundary123"
    out = b""
    for k, v in fields.items():
        out += f"--{mark}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
    for k, name, data in files:
        out += (f"--{mark}\r\nContent-Disposition: form-data; name=\"{k}\"; filename=\"{name}\"\r\n"
                "Content-Type: application/octet-stream\r\n\r\n").encode() + data + b"\r\n"
    return out + f"--{mark}--\r\n".encode(), {"Content-Type": f"multipart/form-data; boundary={mark}"}


def test_every_navigation_page_loads_empty_and_with_demo(base):
    for url, _ in web.NAV:
        assert get(base + url)[0] == 200
    post(base + "/demo", {})
    for url, title in web.NAV:
        status, text = get(base + url)
        assert status == 200 and title in text
    assert get(base + "/download")[0] == 200


def test_upload_documents_through_the_form(base):
    files = [("files", f.name, f.read_bytes()) for f in sorted(pipeline.SAMPLES.iterdir())]
    files.append(("files", "../../evil.exe", b"MZ"))
    body, headers = multipart({}, files)
    text = post(base + "/documents", body, headers)
    assert "rejected: unsupported file type" in text
    project = pipeline.load(web.state_path())
    assert len(project.requirements) == 31
    assert (web.WORK / "documents" / "evil.exe").exists() and not (web.WORK.parent / "evil.exe").exists()


def test_record_result_with_evidence_and_block_approval(base):
    post(base + "/demo", {})
    body, headers = multipart({"test": "TC-IQ-001", "status": "Pass", "actual": "seen", "engineer": "Emma",
                               "comments": "<script>x</script>"}, [("evidence", "p.jpg", b"img")])
    post(base + "/record", body, headers)
    test = pipeline.load(web.state_path()).test("TC-IQ-001")
    assert test.evidence and test.evidence[0].endswith("p.jpg")
    assert "<script>x" not in get(base + "/protocols")[1]
    post(base + "/submit", {"author": "Emma"})
    text = post(base + "/approve", {"reviewer": "Liam", "role": "Quality Assurance"})
    assert "Cannot approve while items are open" in text
    assert "VPA cannot perform this action" in post(base + "/approve",
                                                     {"reviewer": "VPA", "role": "Quality Assurance"})


def test_cross_site_post_is_refused(base):
    with pytest.raises(HTTPError) as err:
        post(base + "/demo", {}, {"Origin": "https://evil.example"})
    assert err.value.code == 403


@pytest.mark.parametrize("path,form", [
    ("/equipment", {"name": "changed"}),
    ("/confirm", {"test": "TC-OQ-001", "criterion": "x", "engineer": "Emma"}),
    ("/close", {"dev": "DEV-001", "resolution": "done", "reviewer": "Liam"}),
])
def test_any_content_change_voids_review(base, path, form):
    post(base + "/demo", {})
    assert pipeline.load(web.state_path()).approval["state"] == "In Review"
    post(base + path, form)
    approval = pipeline.load(web.state_path()).approval
    assert approval["state"] == "Draft" and approval["history"][-1]["action"].startswith("reopened")
