"""Human review and approval. VPA can never approve, and open items block approval."""
from datetime import datetime, timezone

from .execution import require_person
from .models import Project
from .traceability import gaps

APPROVER_ROLES = ("Quality Assurance", "Validation Lead")
BLOCKING = ("Mandatory requirements without tests", "Requirements without a confirmed acceptance criterion",
            "Failed tests", "Incomplete or unexecuted tests", "Unresolved deviations",
            "Contradictions between sources")


def _log(p: Project, action: str, who: str, note: str = "") -> None:
    p.approval["history"].append({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                  "action": action, "by": who, "note": note})


def log_change(p: Project, what: str) -> None:
    _log(p, "reopened: content changed", "system", what)


def blockers(p: Project) -> list[str]:
    found = gaps(p)
    out = [f"{name}: {len(found[name])}" for name in BLOCKING if found[name]]
    if not p.tests:
        out.append("No tests exist.")
    return out


def submit(p: Project, author: str) -> None:
    author = require_person(author)
    p.approval.update(state="In Review", author=author)
    _log(p, "submitted for review", author)


def approve(p: Project, reviewer: str, role: str) -> None:
    reviewer = require_person(reviewer)
    if p.approval["state"] != "In Review":
        raise PermissionError("The package must be submitted for review first.")
    if role not in APPROVER_ROLES:
        raise PermissionError(f"Role '{role}' cannot approve. Allowed: {', '.join(APPROVER_ROLES)}.")
    if reviewer.lower() == p.approval.get("author", "").lower():
        raise PermissionError("The author cannot approve their own package.")
    open_items = blockers(p)
    if open_items:
        raise PermissionError("Cannot approve while items are open: " + "; ".join(open_items))
    p.approval["state"] = "Approved"
    _log(p, "approved", reviewer, role)


def reject(p: Project, reviewer: str, note: str) -> None:
    reviewer = require_person(reviewer)
    p.approval["state"] = "Returned to author"
    _log(p, "returned", reviewer, note)
