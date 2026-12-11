# Requirements traceability matrix

**DRAFT - REQUIRES REVIEW AND APPROVAL**

HERE AND NOW Medical Technology Company (fictional company). Fictional demonstration data unless your own documents were uploaded.

| Requirement | Source | Obligation | Stage | Risks | Tests | Results | Deviations |
|---|---|---|---|---|---|---|---|
| REQ-001 | 01_technical_specification.pdf, p. 1, section 1 Operating Limits | mandatory | OQ | RSK-001 | TC-OQ-001 | Not Executed | - |
| REQ-002 | 01_technical_specification.pdf, p. 1, section 1 Operating Limits | mandatory | OQ | RSK-002 | TC-OQ-002 | Pass | - |
| REQ-003 | 01_technical_specification.pdf, p. 1, section 1 Operating Limits | mandatory | OQ | RSK-004 | TC-OQ-003 | Incomplete | - |
| REQ-004 | 01_technical_specification.pdf, p. 1, section 2 Performance | mandatory | PQ | RSK-005 | TC-PQ-001 | Fail | DEV-001 |
| REQ-005 | 01_technical_specification.pdf, p. 1, section 2 Performance | mandatory | PQ | - | TC-PQ-002 | Not Executed | - |
| REQ-006 | 01_technical_specification.pdf, p. 1, section 3 Safety | mandatory | OQ | RSK-003 | TC-OQ-004 | Incomplete | - |
| REQ-007 | 01_technical_specification.pdf, p. 1, section 3 Safety | mandatory | OQ | RSK-006 | TC-OQ-005 | Not Executed | - |
| REQ-008 | 01_technical_specification.pdf, p. 2, section 4 Installation and Environment | mandatory | IQ | RSK-008 | TC-IQ-001 | Not Executed | - |
| REQ-009 | 01_technical_specification.pdf, p. 2, section 4 Installation and Environment | mandatory | IQ | - | TC-IQ-002 | Not Executed | - |
| REQ-010 | 01_technical_specification.pdf, p. 2, section 4 Installation and Environment | recommendation | IQ | - | - | - | - |
| REQ-011 | 01_technical_specification.pdf, p. 2, section 4 Installation and Environment | mandatory | IQ | - | TC-IQ-003 | Not Executed | - |
| REQ-012 | 01_technical_specification.pdf, p. 2, section 5 Controls | mandatory | OQ | RSK-007 | TC-OQ-006 | Not Executed | - |
| REQ-013 | 01_technical_specification.pdf, p. 2, section 5 Controls | mandatory | OQ | RSK-007 | TC-OQ-007 | Not Executed | - |
| REQ-014 | 02_installation_checklist.xlsx, sheet 'Installation checklist' row 3 | mandatory | IQ | - | TC-IQ-004 | Not Executed | - |
| REQ-015 | 02_installation_checklist.xlsx, sheet 'Installation checklist' row 4 | mandatory | IQ | - | TC-IQ-005 | Not Executed | - |
| REQ-016 | 02_installation_checklist.xlsx, sheet 'Installation checklist' row 5 | mandatory | IQ | RSK-008 | TC-IQ-006 | Not Executed | - |
| REQ-017 | 02_installation_checklist.xlsx, sheet 'Installation checklist' row 6 | mandatory | IQ | - | TC-IQ-007 | Not Executed | - |
| REQ-018 | 02_installation_checklist.xlsx, sheet 'Installation checklist' row 7 | mandatory | IQ | - | TC-IQ-008 | Not Executed | - |
| REQ-019 | 03_operating_manual.docx, section 'Safe operation' | manufacturer guidance | OQ | RSK-001 | - | - | - |
| REQ-020 | 03_operating_manual.docx, section 'Safe operation' | manufacturer guidance | OQ | - | - | - | - |
| REQ-021 | 03_operating_manual.docx, section 'Safe operation' | manufacturer guidance | OQ | - | - | - | - |
| REQ-022 | 03_operating_manual.docx, section 'Maintenance' | manufacturer guidance | IQ | - | - | - | - |
| REQ-023 | 03_operating_manual.docx, section 'Maintenance' | manufacturer guidance | IQ | - | - | - | - |
| REQ-024 | 04_calibration_requirements.docx, section 'Instruments', table 1 row 2 | mandatory | IQ | RSK-002, RSK-009 | TC-IQ-009 | Not Executed | - |
| REQ-025 | 04_calibration_requirements.docx, section 'Instruments', table 1 row 3 | mandatory | IQ | RSK-009 | TC-IQ-010 | Not Executed | - |
| REQ-026 | 04_calibration_requirements.docx, section 'Instruments', table 1 row 4 | mandatory | IQ | RSK-009 | TC-IQ-011 | Not Executed | - |
| REQ-027 | 04_calibration_requirements.docx, section 'Instruments', table 1 row 5 | mandatory | IQ | RSK-004, RSK-009 | TC-IQ-012 | Not Executed | - |
| REQ-028 | 06_validation_requirements.xlsx, sheet 'Validation requirements' row 3 | mandatory | PQ | - | TC-PQ-003 | Not Executed | - |
| REQ-029 | 06_validation_requirements.xlsx, sheet 'Validation requirements' row 4 | mandatory | PQ | RSK-011 | TC-PQ-004 | Not Executed | - |
| REQ-030 | 06_validation_requirements.xlsx, sheet 'Validation requirements' row 5 | mandatory | OQ | RSK-010 | TC-OQ-008 | Not Executed | - |
| REQ-031 | 06_validation_requirements.xlsx, sheet 'Validation requirements' row 6 | mandatory | DQ | - | TC-DQ-001 | Not Executed | - |

## Gaps

| Gap | Count | Items |
|---|---|---|
| Mandatory requirements without tests | 0 | - |
| Tests without a linked requirement | 0 | - |
| Requirements without a confirmed acceptance criterion | 17 | REQ-001, REQ-003, REQ-005, REQ-007, REQ-008, REQ-009, REQ-011, REQ-012, REQ-013, REQ-016, REQ-018, REQ-024, REQ-025, REQ-026, REQ-027, REQ-028, REQ-031 |
| Failed tests | 1 | TC-PQ-001 |
| Incomplete or unexecuted tests | 23 | TC-DQ-001, TC-IQ-001, TC-IQ-002, TC-IQ-003, TC-IQ-004, TC-IQ-005, TC-IQ-006, TC-IQ-007, TC-IQ-008, TC-IQ-009, TC-IQ-010, TC-IQ-011, TC-IQ-012, TC-OQ-001, TC-OQ-003, TC-OQ-004, TC-OQ-005, TC-OQ-006, TC-OQ-007, TC-OQ-008, TC-PQ-002, TC-PQ-003, TC-PQ-004 |
| Executed tests without evidence | 1 | TC-OQ-004 |
| Unresolved deviations | 1 | DEV-001 |
| Contradictions between sources | 1 | spindle speed (maximum) |
