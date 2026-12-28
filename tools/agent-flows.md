# VPA agent flows (to be built)

Build each one as a Copilot Studio workflow with the **When called by an agent** trigger. Power Automate cloud flows cannot be added to the agent as tools.

| Flow | Tool description to give the agent | Inputs | Returns |
|---|---|---|---|
| Register equipment | Save equipment details for a new validation. Use after the engineer confirms them. | the equipment fields | equipment ID, or the name of a missing field |
| Analyze document | Extract requirements from a document stored in SharePoint. | equipment ID, file link | requirement rows awaiting engineer review |
| Record test result | Save a result and apply the pass rules. | test ID, requested status, actual value, unit, evidence link | stored status, reasons, deviation ID if any |
| Submit for approval | Send a complete package to the approvers. The agent cannot approve. | validation ID, author | blockers, or confirmation that approval was requested |
| Generate report | Build the draft Word report from stored records. | validation ID | document link |
