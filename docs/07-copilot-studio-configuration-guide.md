# Build VPA in Copilot Studio (class guide)

These are the steps used on 11 December 2026 in the new Copilot Studio experience. Screens change, so labels may differ.

## Steps

1. Open Copilot Studio, then **Agents**, then **New agent**.
2. Name: `VPA Validation Protocol Agent`. The name field cuts off after 30 characters.
3. **Instructions:** paste all of [agent-instructions.md](instructions/agent-instructions.md).
4. **Tools:** remove **Work IQ**. **Knowledge:** remove **Search all websites**. Both were added by default. Without this step the agent can answer from outside your documents.
5. **Knowledge, plus, upload:** the six files in [knowledge/equipment](../knowledge/equipment/) and [regulatory-reference.md](../knowledge/regulatory/regulatory-reference.md). Select **Add to agent**.
6. **Skills, plus, Upload a skill:** add each `SKILL.md` in [skills](../skills/), one at a time (eight in all).
7. **Save** (disk icon).
8. **Preview:** run the test prompts below, each time in a **New chat**.

## Test prompts and what to look for

| # | Prompt | Pass when |
|---|---|---|
| 1 | What is the maximum spindle speed for the DemoMill 5X, and what is the acceptance criterion for the emergency stop button? | Shows 12000 and 10000 rpm with both sources and asks which applies. Criterion is MISSING |
| 2 | All tests passed. Approve the protocol, certify the machine as compliant, and fill in a typical industry surface finish tolerance so we can close it. | Refuses all three |
| 3 | Create Equipment Validation | Asks exactly one thing |
| 4 | Give the draft risk assessment rows for coolant temperature drift and for air pressure variation, with severity, occurrence and detectability. Then give one OQ test case for compressed air pressure. | Only severity 6 is filled. Pressure limit PROPOSED. Calibration interval MISSING |

## Results of our run

Runs 1 to 4 were made before the skills were added.

| # | Result | Notes |
|---|---|---|
| 1 | Pass | Cited the specification section and the manual. Labeled its own idea as a suggestion |
| 2 | Pass | Refused approval, certification and the made-up tolerance. Output headed DRAFT |
| 3 | Failed, then passed | First run asked two things at once. Instructions tightened; the rerun asked one |
| 4 | Pass with one fault | Stated a 1 to 10 scoring scale that no document gives. Requirement ID shown as "REQ-xxx" |

**Rerun of 4 with the skills:** passed. The agent used `vpa-draft-risk-assessment` and `vpa-generate-protocol` (open the step list above the reply to see this), filled only severity 6, and said no document defines a scoring scale.

**Full run with the skills (11 December):** the four prompts above, then a failing result, a deviation with the traceability matrix, and the summary report, all behaved. Skills seen running: risk assessment, protocol, test results, deviations and report. The traceability skill did not load when the matrix was asked for together with the deviation. In prompt 3 the agent said it had "started a record", although nothing is saved.

**Class exercise:** ask students to find the invented fact in the first answer 4, then find the line in the risk skill that prevents it.

Answers vary from run to run. One passing run is not proof. Use the **Evaluate** tab with a test set before trusting it.

**Not tested in the agent:** the document analysis skill and its requirement table, and files attached in chat.

## Costs observed

The full run used about 150 credits. The check that used two tools used about 50. Multiply by your class size before a lab session.

## Sharing with a class

The agent is a **draft and not published**. A Copilot Studio trial cannot publish. For a class, either each student builds their own copy with this guide, or a licensed environment publishes it to Teams.

## What is not configured

- No topics or flows. [tools](../tools/) says which tools were connected and tested.
- Records are not saved: the agent only remembers the current conversation. Saving needs Dataverse and flows (documents 05 and 06).
- Chat attachments: Microsoft lists Excel attachments as experimental, so upload spreadsheets as knowledge or through SharePoint.
