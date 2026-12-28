# Tools that can be connected to VPA

**Tried in our lab (December 2026):** the Dataverse MCP Server (read tools only) and one read-only SharePoint action are on the agent and answered a test. Connections were also created for Outlook, Teams, Word Online (Business) and Approvals, then those actions were removed so the agent cannot send anything; they are not tested. AI Builder and the flows are not connected.

This is the list of what the agent needs to save records, read files from SharePoint, generate documents and run approvals. Action names and licence tiers can change: check the connector's page in your environment.

| Tool | Type | What VPA uses it for | Module | Licence |
|---|---|---|---|---|
| Microsoft Dataverse | Connector | Store equipment, requirements, risks, tests, deviations, approvals | All | Premium (confirm) |
| Dataverse MCP Server | MCP server | Let the agent read and write those tables | All | Premium (shown when connecting) |
| SharePoint | Connector | Equipment documents, evidence, approved outputs | 2, 6 | Standard (confirm) |
| AI Builder prompt or document processing | Step inside a workflow (see the note below) | Extract requirements from PDF, Word, Excel | 2, 3 | AI Builder capacity or Copilot Credits |
| Word Online (Business) | Connector | Fill the company's Word template (Populate a Microsoft Word template) | 5, 9 | Premium |
| Approvals | Connector | Review and approval (Start and wait for an approval) | 13 | Confirm |
| Office 365 Outlook | Connector | Notify reviewers (Send an email (V2)) | 13 | Standard (confirm) |
| Microsoft Teams | Channel and connector | Where engineers talk to VPA and get notifications | UI | Microsoft 365 |
| Five VPA agent flows | Workflows | The business rules, kept out of the model | All | Copilot Credits |

**AI Builder:** in the new Copilot Studio experience we did not find it as a tool you can add directly (December 2026). Plan to call it from inside a workflow; we have not tested that.

**Flows:** only workflows that start with the **When called by an agent** trigger can be added as tools. The tool screen says Power Automate cloud flows are not supported.

- [agent-flows.md](agent-flows.md): inputs and outputs of the five flows.
- [../docs/05-power-automate-design.md](../docs/05-power-automate-design.md): the steps inside each flow.
- [../docs/06-dataverse-data-model.md](../docs/06-dataverse-data-model.md): the tables.

## How to connect one

Open the agent, **Build** tab, **Tools**, add a tool, then pick the connector, workflow or MCP server and create its connection. Give each tool a clear description: the agent chooses tools by their descriptions. Connect with the least rights that work, and never give the agent a tool that can approve. An MCP server lets you switch each of its tools on or off: the Dataverse one can create and delete data unless you turn those off.

Microsoft's guide: https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-tools-custom-agent
