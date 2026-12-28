# Technical design (companion prototype)

Python 3.12 or later. Libraries: pypdf, python-docx, openpyxl (reportlab only to generate samples). The web server is the standard library.

| Module | Responsibility |
|---|---|
| `models.py` | Records and the project container |
| `extract.py` | Files to text chunks with source location; rejects what it cannot read |
| `requirements.py` | Requirements, criterion status, obligation, contradictions |
| `equipment.py` | Mandatory fields and the next question |
| `risk.py` | Imports source risks, adds labeled suggestions |
| `protocol.py` | Test cases by stage |
| `execution.py` | Results, comparison, deviations |
| `traceability.py` | Matrix and gaps |
| `approvals.py` | Review state machine and blockers |
| `report.py` | Markdown and Word output |
| `pipeline.py` | Analysis order, save and load, scripted demo |
| `web.py` | Local screens |

## Rules in code

**Criterion status**
- STATED: a table's acceptance column, or a sentence starting "Acceptance criterion:" directly after the requirement.
- PROPOSED: no stated criterion, but a numeric value for a known parameter.
- AMBIGUOUS: words such as adequate, appropriate, easy, suitable.
- MISSING: everything else, including "TBD".

**Recording a result.** Requested Pass becomes Incomplete when the criterion is not STATED or CONFIRMED, there is no evidence or actual result, the value is outside the limit, or the limit is numeric and the result has no value in the same unit. A text criterion cannot be compared by code, so the test is flagged for the reviewer.

**Approval blockers.** Untested mandatory requirements, unconfirmed criteria, failed, incomplete or unexecuted tests, open deviations, source contradictions.

**Contradictions** are not resolved inside the prototype. Correct the source document and re-analyze before recording results.

## Known weaknesses of the extraction

It works on documents written like the samples: "shall", "must", "should" sentences and tables with a Requirement column. Real manuals will need an AI extraction step with human review. "Acceptance criterion:" attaches to the requirement just before it, so check that pairing. A criterion written in a document is treated as stated; the engineer must check that the document is approved.

## Security of the local screens

Binds to 127.0.0.1, refuses other Host and Origin values, strips upload paths, escapes all displayed text, limits upload size. There is **no sign-in**: names are whatever is typed. Never host it on a network.
