# Deployment

## Classroom (what exists today)

- Local demonstration: follow the README on each laptop. It listens on 127.0.0.1 only. Do not host it on a network: it has no sign-in.
- Copilot Studio: build the agent with document 07, one copy per student or one shown by the teacher.

## Production path (not done)

1. Obtain the company's real SOPs, templates, risk scoring scheme and role names. Replace the sample knowledge.
2. Create a solution in a development environment. Add the Dataverse tables (06), security roles and auditing.
3. Build the flows (05). Keep the pass, fail and approval rules in flows or business rules, not in the model.
4. Build the model-driven app and connect the agent's tools to the flows.
5. Put documents in a SharePoint library with versioning and approval status.
6. Validate the system itself under the site's software assurance procedure.
7. Move through test to production as a managed solution, then publish the agent.

Credentials belong in Power Platform connection references and environment variables. This repository holds none.
