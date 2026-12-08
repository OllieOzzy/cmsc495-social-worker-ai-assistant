# Team Contributions

The DAP Documentation Assistant was developed by Group 6 for the UMGC
CMSC 495 capstone project. Each team member focused on a primary area while
collaborating on testing, integration, and improvements.
The links below identify project artifacts associated with each area.

## Oliver Sung

**Project role: Lead Architect**

- Developed the FastAPI backend and report API used by the frontend.
- Implemented SQLite storage and the report lifecycle, including saving,
  editing, approval, reopening, and deletion.
- Integrated local AI generation, document extraction, and PDF export with
  the backend workflow.
- Supported system architecture, application packaging, CI automation, and
  backend documentation.
- Helped prepare the project demonstration and provided technical guidance
  for the team's video presentation.

Related artifacts: [backend guide](src/documentation_assistant/backend/README.md),
[report API](src/documentation_assistant/backend/api/reports.py),
[storage](src/documentation_assistant/backend/db/drafts.py), and
[application launcher](src/documentation_assistant/launcher.py).

## Robert Williams

**Project role: Interface Designer**

- Developed the Streamlit frontend for entering session notes, reviewing DAP
  drafts, and navigating report history.
- Connected frontend actions to the backend API for creating, updating,
  approving, and exporting reports.
- Worked on forms, navigation, service-status controls, and user feedback
  throughout the report workflow.
- Supported frontend testing and interface refinements based on team feedback.
- Led preparation of the team's video presentation, including narration and
  the demonstration walkthrough.

Related artifacts: [frontend guide](src/documentation_assistant/frontend/README.md),
[report screens](src/documentation_assistant/frontend/reports.py),
[shared form controls](src/documentation_assistant/frontend/forms.py), and
[sidebar navigation](src/documentation_assistant/frontend/sidebar.py).

## Mikia Robinson

**Project role: Integration Lead**

- Focused on evaluating AI-generated DAP drafts using synthetic session notes.
- Reviewed section placement, source attribution, missing information, and
  whether generated statements were supported by the notes.
- Helped identify model limitations and scenarios needing closer review or
  refinement of the generation instructions.
- Contributed evaluation findings and feedback to support AI integration and
  testing.
- Assisted with preparation of the team's video presentation.

Related artifacts: [AI evaluation guide](docs/AI-EVALUATION.md),
[recorded evaluation runs](docs/evaluation/), and
[screenshot-based exploratory cases](docs/live_test_cases/).

## Shared Testing and Collaboration

All three team members contributed to testing, troubleshooting, and checking
fixes. Testing included component behavior and workflows connecting the
frontend, backend, database, and AI generation. Team members shared feedback
on usability, generated drafts, and report handling to guide improvements.

The [unit tests](tests/unit/) and [integration tests](tests/integration/) document
checks of validation, storage, interface actions, error recovery, and report
export. The [live Ollama tests](tests/llm/) exercise real generation and selected
content checks; the evaluation guide records the need for human review of
generated drafts. These artifacts support the team's testing work across the
application.

Team collaboration also took place outside the repository through discussions,
feedback on application behavior, and shared testing. This summary reflects
those contributions alongside the implementation work recorded in Git.
