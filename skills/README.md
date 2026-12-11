# Skills for the VPA agent

Each folder holds one `SKILL.md` in the format Copilot Studio accepts: a `name` and `description` at the top, then the instructions. The agent reads the description to decide when to use the skill.

**Add one:** open the agent, **Build** tab, **Skills**, add a skill, **Upload a skill**, and choose the `SKILL.md` file.

| Skill | When it is used |
|---|---|
| [vpa-create-equipment-validation](vpa-create-equipment-validation/SKILL.md) | Use when an engineer wants to start or set up a new equipment validation, or to record equipment details. |
| [vpa-analyze-documents](vpa-analyze-documents/SKILL.md) | Use when asked to analyze documents, extract or list requirements, find missing information, or check for contradictions. |
| [vpa-draft-risk-assessment](vpa-draft-risk-assessment/SKILL.md) | Use when asked for a validation risk assessment, failure modes, effects, severity, occurrence or detectability. |
| [vpa-generate-protocol](vpa-generate-protocol/SKILL.md) | Use when asked to generate a DQ, IQ, OQ or PQ protocol or test cases. |
| [vpa-record-test-results](vpa-record-test-results/SKILL.md) | Use when an engineer reports a test result, a measured value, evidence, or asks to mark a test as pass or fail. |
| [vpa-manage-deviations](vpa-manage-deviations/SKILL.md) | Use for a failed or incomplete test, a non-conformance, root cause analysis, corrective or preventive action, or deviation status. |
| [vpa-traceability-matrix](vpa-traceability-matrix/SKILL.md) | Use when asked for a traceability matrix, requirement coverage, or gaps between requirements, risks, tests, results and deviations. |
| [vpa-validation-report](vpa-validation-report/SKILL.md) | Use when asked for a validation summary report, final report, or whether the package is ready for review or approval. |

Microsoft's guide: https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/skills-add-existing
