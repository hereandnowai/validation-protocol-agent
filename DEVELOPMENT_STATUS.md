# Development status (11 December 2026)

## Completed and tested

- Six fictional input documents with deliberate traps.
- Extraction of PDF, Word and Excel with source locations; rejection of bad files.
- Requirements, criterion status, obligation, contradiction detection.
- Equipment fields and next question.
- Draft risk assessment without invented scores.
- DQ, IQ, OQ, PQ test cases with 14 fields.
- Result recording, comparison, deviation drafts and closure.
- Traceability matrix and gaps; approval rules; draft report in Markdown and Word.
- Local web screens for the 11 navigation areas.
- Copilot Studio draft agent with instructions, 7 knowledge files and 8 skills uploaded; 4 Preview checks, and a rerun of the risk check that used 2 of the skills (document 07).

## In progress

None.

## Pending

- Dataverse tables, Power Automate flows, SharePoint library, model-driven app (designed only).
- Agent tools that save records ([tools](tools/) lists them; none is connected).
- Preview tests of the other 6 skills.
- Agent evaluation test set in the Evaluate tab.
- Preview tests of matrix, deviation and report generation in the agent.
- OCR for scanned files and drawings.
- Real company SOPs, templates and risk scoring scheme.

## Test coverage

50 automated tests, all passing (`.venv/bin/python -m pytest -q`).

| Area asked for | Covered by |
|---|---|
| Upload, PDF, Word, Excel extraction | extraction and web upload tests |
| Requirement extraction, missing information | requirement and equipment tests |
| Protocol generation, acceptance criteria | protocol, comparison and pass-refusal tests |
| Traceability, deviation workflow, report | matrix, deviation, report tests |
| Invalid and contradictory documents | rejection and contradiction tests |
| Hallucination | verbatim requirement text, no new numbers in criteria, no numbers in procedures, blank risk scores stay blank |
| Approval | agent cannot act, author cannot approve, open items block, edits reopen |

The automated tests cover the prototype only, not the language model in Copilot Studio.

## Known limitations

See [docs/08-limitations-and-licensing.md](docs/08-limitations-and-licensing.md).

## Next steps

1. Teacher runs the four agent checks in a new chat.
2. Test the six untested skills in Preview.
3. Create an evaluation set from the same checks.
4. Build Flow 3 (record result) with the Dataverse test case table as the first connected tool.
