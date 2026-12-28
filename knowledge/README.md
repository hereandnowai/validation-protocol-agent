# Knowledge documents

Upload these to the agent (**Build** tab, **Knowledge**). Remove the default **Search all websites** source first.

| File | What it is |
|---|---|
| equipment/01_technical_specification.pdf | CNC technical specification |
| equipment/02_installation_checklist.xlsx | Installation checklist |
| equipment/03_operating_manual.docx | Operating manual |
| equipment/04_calibration_requirements.docx | Calibration requirements |
| equipment/05_sample_risk_assessment.xlsx | Sample risk assessment |
| equipment/06_validation_requirements.xlsx | Validation requirements |
| regulatory/regulatory-reference.md | Plain-language summary of regulations and guidance, with sources |

**All equipment documents belong to HERE AND NOW Medical Technology Company, a fictional company, and all their values are invented.** They contain deliberate problems for students to find: two different maximum spindle speeds, missing and vague acceptance criteria, and blank risk scores.

Regenerate them with `python scripts/make_samples.py`.

For real work, replace these with your site's approved documents, and keep confidential documents out of training environments.
