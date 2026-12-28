# Functional requirements

Status key: **P** done and tested in the prototype. **A** asked of the Copilot Studio agent by its instructions. **-** not built.

| ID | Requirement | Prototype | Agent |
|---|---|---|---|
| F1.1 | Record the equipment fields and list missing mandatory ones | P | A |
| F1.2 | Ask one follow-up question at a time | P (shows next question) | A |
| F2.1 | Read PDF, Word, Excel; keep page, section or row | P | A (knowledge files) |
| F2.2 | Reject unreadable or unsupported files with a reason | P | - |
| F2.3 | Read drawings, photographs, scanned pages | - | - |
| F3.1 | Requirement ID, text, source, category, obligation, stage, method, criterion, completeness | P | A |
| F3.2 | Criticality: from a source, else engineering input | P | A |
| F3.3 | Flag missing and vague criteria | P | A |
| F3.4 | Detect contradictions between documents | P (7 named parameters) | A |
| F4.1 | Draft risks; scores only from a source | P | A |
| F5.1 | DQ, IQ, OQ, PQ tests with 14 fields | P | A |
| F6.1 | Record result, evidence, status, observations | P | A (conversation only) |
| F6.2 | Compare with criterion; refuse unsupported Pass | P | A |
| F7.1 | Draft deviation with questions, root cause areas, CAPA considerations, status | P | A |
| F7.2 | Close only by a named person with a resolution | P | - |
| F8.1 | Traceability matrix and gap lists | P | A |
| F9.1 | Draft summary report, Word export | P | A (text only) |
| F10.1 | Agent can never approve or certify | P | A |
| F10.2 | Author cannot approve; allowed roles only; open items block | P | - |
| F11.1 | Eleven navigation areas | P | - |
| F11.2 | Conversational interface | - | P |

## Not in this proof of concept

Sign-in, e-signatures, tamper-proof audit trail, multiple projects at once, statistics such as process capability, sample size calculation, equipment-specific standards, and a real company's SOPs and templates.
