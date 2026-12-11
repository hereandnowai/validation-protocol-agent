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
- Copilot Studio draft agent with instructions, 7 knowledge files and 8 skills uploaded; 7 Preview prompts from the risk, test, deviation, matrix and report workflow passed (document 07).
- Dataverse MCP Server (read only) and a SharePoint read action connected and answering.

## In progress

None.

## Pending

- Dataverse tables, Power Automate flows, SharePoint library, model-driven app (designed only).
- Agent tools that save records (only read tools are on the agent).
- Preview tests of the document analysis and traceability skills on their own.
- Agent evaluation test set in the Evaluate tab.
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

1. Test the document analysis and traceability skills on their own.
2. Create an evaluation set from the Preview prompts.
3. Create the Dataverse tables, then build Flow 3 (record result) as the first tool that saves.
