# Solution architecture

## Two parts, and what each one is for

| Part | What it does | State |
|---|---|---|
| Copilot Studio agent "VPA Validation Protocol Agent" | Conversation, questions one at a time, reading the knowledge files, drafting tables | Built as a draft in the lab, not published |
| Companion prototype (`vpa/`, Python) | Exact rules, records, traceability, approval gate, Word report | Built and tested locally |

The two are **not connected**. The prototype shows what the data and rules layer must do. In production that layer is Dataverse plus Power Automate (documents 05 and 06).

**Why split it:** a language model is good at conversation and drafting, and cannot guarantee that it never states a wrong limit or counts a gap wrongly. Rules such as "no pass without evidence" belong in code or in a flow, where they always hold.

## Target (production) architecture

```
Engineer ── Teams / web ──> Copilot Studio agent (VPA)
                              │  instructions + knowledge (SharePoint library, regulatory summary)
                              │  tools
                              ▼
                      Agent flows / Power Automate
          ┌──────────────┬──────────────┬──────────────┐
          ▼              ▼              ▼              ▼
   Extract documents  Save records  Generate Word   Approvals
   (AI Builder)       (Dataverse)   (Word template) (Approvals + Entra ID roles)
          ▲
   SharePoint library: equipment documents, evidence, approved outputs

Model-driven Power App over Dataverse = the 11 screens (register, requirements, tests, deviations ...)
```

## Component mapping

| Concern | Prototype | Microsoft target |
|---|---|---|
| User interface | `vpa/web.py` | Model-driven app, plus the agent in Teams |
| Agent orchestration | none (scripted) | Copilot Studio generative orchestration |
| Document extraction | `vpa/extract.py` | AI Builder document processing or a prompt action, files in SharePoint |
| Requirement processing | `vpa/requirements.py` | Prompt action returning structured rows, then engineer review |
| Validation logic | `protocol.py`, `execution.py`, `approvals.py` | Dataverse business rules and agent flows. **Do not leave these to the model** |
| Persistence | JSON file | Dataverse |
| Report generation | `vpa/report.py` | Power Automate "Populate a Microsoft Word template" |
| Approval | `vpa/approvals.py` | Power Automate Approvals, validated e-signature if the site requires one |

## Decisions

1. No AI model inside the prototype: repeatable results, no keys, no data leaves the laptop.
2. Recommendations and manufacturer advice are listed but not turned into tests.
3. A numeric "shall" limit is only PROPOSED until a named engineer confirms it.
4. Approval needs a second person, an allowed role and zero open items. Any later edit reopens it.
5. The tool itself is software used in a quality system. Before real use it needs software assurance under the site procedure (see FDA's February 2026 CSA guidance in the reference file).
