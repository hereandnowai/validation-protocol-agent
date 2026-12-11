# Dataverse data model (designed, not built)

Prefix `vpa_`. Turn on auditing for every table.

| Table | Key columns | Relations |
|---|---|---|
| vpa_equipment | asset ID (key), name, category, manufacturer, model, serial, location, purpose, process, material, parameters, criticality | 1 to many validation |
| vpa_validation | title, stages in scope, state (Draft, In Review, Approved, Returned), author | belongs to equipment |
| vpa_document | file name, type, SharePoint link, revision, approval status, read status | belongs to validation |
| vpa_requirement | REQ ID, text, source location, category, obligation, stage, stage source, method, criticality, criterion, criterion status, confirmed by | belongs to validation and document |
| vpa_risk | RSK ID, description, failure mode, effect, severity, occurrence, detectability (all nullable), mitigation, source | many to many requirement |
| vpa_testcase | TC ID, stage, objective, preconditions, instruments, calibration, procedure, expected, criterion, actual, status, executed by, executed on | many to many requirement |
| vpa_evidence | SharePoint link, file hash, uploaded by | belongs to testcase |
| vpa_deviation | DEV ID, discrepancy, impact, questions, root cause, CAPA, status, resolution, closed by | belongs to testcase |
| vpa_approval | action, approver, role, time, comment | belongs to validation |

Severity, occurrence and detectability stay empty until a person fills them. Security roles: Engineer (create and edit drafts), Validation Lead and QA (approve), Reader.
