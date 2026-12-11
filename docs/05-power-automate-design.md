# Power Automate workflow design (designed, not built)

Build the flows the agent calls as Copilot Studio workflows with the **When called by an agent** trigger. In the new Copilot Studio experience, Power Automate cloud flows cannot be added to the agent as tools. Workflows consume Copilot Credits. Check current terms before building.

## Flow 1: Register equipment
Trigger: called by the agent with the equipment fields. Check mandatory fields; if any is empty, return its name so the agent asks for it. Add a row to `vpa_equipment`. Return the equipment ID.

## Flow 2: Analyze document
Trigger: called by the agent with the equipment ID and a link to a file in the SharePoint library "VPA Documents" (columns: Equipment ID, Document type, Approval status).
1. Get file content.
2. Extract text with AI Builder (document processing or a prompt). Ask for JSON rows: quoted requirement, page or section, category, obligation, criterion exactly as written or empty.
3. Check each quote exists in the extracted text. Discard and log rows that do not.
4. Add rows to `vpa_requirement` with status "Awaiting engineer review".
5. Notify the engineer.

Step 3 is the guard against invented content. Keep it.

## Flow 3: Record test result
Inputs: test ID, requested status, actual value, unit, evidence file. Save evidence to SharePoint. Apply the rules in `execution.py` with flow conditions (criterion confirmed, evidence present, unit matches, value within limits). Update `vpa_testcase`. On Fail or out of limit, add a `vpa_deviation` row.

## Flow 4: Submit and approve
Trigger: engineer selects Submit. Run the blocker queries; stop if any is open. Start "Start and wait for an approval" to members of the Validation Lead and Quality Assurance Entra ID groups, excluding the author. Write the outcome, approver, time and comment to `vpa_approval`. On approval, set records read-only and file the PDF. A site that needs 21 CFR Part 11 signatures must use a validated e-signature service; a standard approval is not automatically one.

## Flow 5: Generate report
Query the project rows, then "Populate a Microsoft Word template" (premium connector) with the company's template, keeping the DRAFT header until Flow 4 approves.
