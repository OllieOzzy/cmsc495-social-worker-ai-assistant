# Streamlit Frontend

The 2.1.0 frontend lets school social workers sign in, create, review, and download Data,
Assessment, and Plan (DAP) reports. It also imports reviewed document text into
Session Notes and sends authenticated report and extraction requests to FastAPI.

## Overview Diagram

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 24, "rankSpacing": 30, "padding": 8, "curve": "step"}}}%%
flowchart TD
    User["School social<br/>worker"]

    subgraph Streamlit["Streamlit frontend"]
        UI["Streamlit<br/>app.py"]
        UI --> Sidebar["Service status<br/>and report history<br/>Checks on startup<br/>and every 60 seconds"]
        UI --> Form["Report and<br/>account screens"]
        UI --> Menu["App menu<br/>About and Contacts"]
        Sidebar --> Client["Frontend API<br/>client"]
        Form --> Client
        Form --> Import["Upload document<br/>Review and insert extracted text"]
        Import --> Client
    end

    API["FastAPI"]
    Ollama["Local Ollama"]
    User --> UI
    Client <-->|"Report requests, responses, and PDFs"| API
    Sidebar -->|"Check Ollama reachability"| Ollama
    API -->|"AI-assisted generation"| Ollama

    classDef user fill:#F1F5F9,stroke:#64748B,color:#0F172A
    classDef frontend fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef backend fill:#FDF4FF,stroke:#E879F9,color:#000000
    classDef ai fill:#CCFBF1,stroke:#0F766E,color:#134E4A

    class User user
    class UI,Sidebar,Form,Menu,Client,Import frontend
    class API backend
    class Ollama ai
    style Streamlit fill:#F8FAFC,stroke:#93C5FD,color:#1E3A8A
```

## Detailed Diagram

```mermaid
flowchart LR
    Worker["School social worker"]

    subgraph UI["Streamlit frontend"]
        Start["Open the app"]
        Login["Sign in<br/>Check session on reruns<br/>and every 60 seconds"]
        Password["Change own password<br/>Verify current password and confirm replacement"]
        ManageUsers["Manage users · Admin only<br/>Search, create, rename, change roles<br/>Activation, password reset, and audit history"]
        Logout["Sign out, expire, or revoke<br/>Clear private browser state"]
        Status["Backend Status and AI Status<br/>Check on startup, every 60 seconds, and on click"]
        Offline["Backend Status turns red<br/>Connection error appears below the buttons"]
        Menu["App menu<br/>About and Contacts"]
        Entry["New report<br/>Enter notes and optional session details"]
        Import["Import document<br/>Upload PNG, JPEG, or PDF"]
        ImportReview["Review extracted text<br/>Explicit Append or Replace"]
        History["History Reports<br/>Filter and open saved reports"]
        Manual["Written by hand<br/>Start with blank DAP sections"]
        Generate["AI-assisted draft<br/>Generate and save DAP sections"]
        Open["Open the saved report by ID"]
        Retry["Retry opening draft"]
        Review["Review report<br/>Show source notes and DAP side by side"]
        Edit["Edit and save draft"]
        Regenerate["Regenerate from updated notes"]
        Approve["Approve saved draft"]
        Approved["View approved report as read-only"]
        Reopen["Reopen as draft"]
        Delete["Confirm and delete draft"]
        Download["Prepare and download PDF<br/>Draft or approved report"]

        Start --> Login
        Login --> Status
        Login --> Password
        Password -->|"Sessions revoked"| Login
        Login -->|"Admin"| ManageUsers
        Start --> Menu
        Login --> Entry
        Login --> History
        Login --> Logout
        Logout --> Login
        Status -->|"FastAPI unavailable"| Offline
        Offline -->|"Click Backend Status to recheck"| Status

        Entry --> Manual
        Entry --> Import
        Import --> ImportReview
        ImportReview -->|"Insert reviewed text; no report saved"| Entry
        Entry --> Generate
        Manual --> Review
        Generate --> Open
        History --> Open
        Open -->|"Draft"| Review
        Open -->|"Approved"| Approved
        Open -->|"New AI draft saved but could not be opened"| Retry
        Retry -->|"Use the same report ID"| Open

        Review -->|"Owner"| Edit
        Review -->|"Owner"| Regenerate
        Review -->|"Admin"| Approve
        Review -->|"Owner"| Delete
        Edit --> Review
        Regenerate --> Review
        Approve --> Approved
        Approved -->|"Admin"| Reopen
        Reopen --> Review
        Review --> Download
        Approved --> Download
    end

    subgraph API["FastAPI endpoints"]
        HealthAPI["GET /health"]
        DocumentAPI["POST /documents/extract-text<br/>Require and recheck session"]
        AuthAPI["POST /auth/login<br/>GET /auth/me<br/>POST /auth/logout<br/>POST /auth/change-password"]
        UsersAPI["Account management<br/>/users · profile · role · reset-password<br/>GET /users/audit-events"]
        ListAPI["GET /reports"]
        ManualAPI["POST /reports/manual"]
        GenerateAPI["POST /reports/generate"]
        GetAPI["GET /reports/{report_id}"]
        SaveAPI["PATCH /reports/{report_id}"]
        RegenerateAPI["POST /reports/{report_id}/regenerate"]
        ApproveAPI["POST /reports/{report_id}/approve"]
        ReopenAPI["POST /reports/{report_id}/reopen"]
        DeleteAPI["DELETE /reports/{report_id}?revision=…"]
        DownloadAPI["GET /reports/{report_id}/download"]
    end

    Ollama["Local Ollama<br/>GET /api/tags"]

    Worker --> Start
    Login -.-> AuthAPI
    Import -.-> DocumentAPI
    Password -.-> AuthAPI
    ManageUsers -.-> UsersAPI
    Logout -.-> AuthAPI
    Status -.->|"Backend check"| HealthAPI
    Status -.->|"AI reachability check"| Ollama
    History -.-> ListAPI
    Manual -.-> ManualAPI
    Generate -.-> GenerateAPI
    Open -.-> GetAPI
    Edit -.-> SaveAPI
    Regenerate -.-> RegenerateAPI
    Approve -.-> ApproveAPI
    Reopen -.-> ReopenAPI
    Delete -.-> DeleteAPI
    Download -.-> DownloadAPI

    classDef navigation fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef report fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    classDef service fill:#CCFBF1,stroke:#0F766E,color:#134E4A
    classDef error fill:#FEE2E2,stroke:#DC2626,color:#7F1D1D
    classDef action fill:#FEF3C7,stroke:#B45309,color:#78350F
    classDef approved fill:#DCFCE7,stroke:#15803D,color:#14532D

    class Start,Login,Logout,Password,ManageUsers,Menu,Entry,History navigation
    class Manual,Open,Review,Edit,Import,ImportReview report
    class Status,Generate,Regenerate,Ollama service
    class Offline,Delete error
    class Retry,Reopen,Download action
    class Approve,Approved approved
    style UI fill:#F8FAFC,stroke:#93C5FD,color:#1E3A8A
    style API fill:#FDF4FF,stroke:#E879F9,color:#000000
```

## Document Import

The Session Notes form includes **Import document**. Browse or drag and drop a
PNG, JPEG, or PDF, click **Extract text**, correct the preview, and click
**Insert into Session Notes**. **Append** preserves existing notes; **Replace**
overwrites them. Pending Session Details are retained, and the combined notes
must fit the 4,000-character limit. Extraction and insertion do not save a report.

The controls live in `document_import.py`; report entry calls this module from
inside its form to preserve unsaved widget values. Uploaded bytes use the
existing API client and its loopback proxy policy. No extraction text is stored
in a shared cache. The bearer token is attached only to the backend request;
logout, expiry, or a detected invalid session clears uploads, previews, and
pending insertions. See the [document import guide](../../../docs/DOCUMENT-IMPORT.md)
for setup, limits, recognition quality, and tests.

## Local Setup

Run the commands from the repository root, where `requirements.txt` is located.
Use Python 3.12. If you already have a working `.venv` for the backend, skip
the creation command and activate that environment. [Backend setup guide](../backend/README.md#local-setup)

**Windows (PowerShell)**

Use the creation command that matches your setup:

- If `python --version` shows Python 3.12, run `python -m venv .venv`.
- If `py -3.12 --version` shows Python 3.12, run `py -3.12 -m venv .venv`.
- If you still need Python 3.12, install the Python Install Manager, open a
  new PowerShell window, and run `py install 3.12`. Then run
  `py -3.12 -m venv .venv`. [Python Install Manager guide](https://docs.python.org/3/using/windows.html#python-install-manager)
Activate the environment with `.\.venv\Scripts\Activate.ps1`. If that
script is missing or PowerShell blocks it, use `.\.venv\Scripts\python.exe`
in place of `python` in the commands below.

**macOS and Linux (bash or zsh)**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Install the dependencies with the virtual environment's Python:

```shell
python -m pip install -r requirements.txt
python -m pip install -e .
```

Create the synthetic-data demo accounts once, using the same working directory
and `DAP_DB_PATH` setting as the backend:

```shell
dap-assistant init-demo-users
```

The demo accounts are `admin` / `password1234` and `user` / `password1234`.
They are not created automatically. Existing accounts are left unchanged.
Use `dap-assistant create-user` to add another regular account, or add
`--role admin` for an administrator. [Account setup guide](../backend/README.md#local-account-setup)

## Start the Servers

In the first terminal, start FastAPI:

```shell
python -m uvicorn documentation_assistant.backend.main:app --app-dir src --host 127.0.0.1 --port 8000 --reload
```

Open a second terminal at the repository root and activate the same environment.
Set `PYTHONPATH` so Streamlit can import the frontend modules from `src`.

**Windows (PowerShell)**

```powershell
$env:PYTHONPATH = (Resolve-Path src).Path
python -m streamlit run src/documentation_assistant/frontend/app.py
```

**macOS and Linux (bash or zsh)**

```bash
PYTHONPATH="$PWD/src" python -m streamlit run src/documentation_assistant/frontend/app.py
```

Open the **Local URL** printed by Streamlit, usually `http://localhost:8501`.
The frontend uses `http://127.0.0.1:8000` for FastAPI by default. If FastAPI runs
at a different address, set `DAP_API_URL` before launching Streamlit.

HTTP clients are reused across reruns within each browser session, with a
separate client for each environment-proxy policy. Requests to `localhost`
and loopback IPs such as `127.0.0.1` and `::1` bypass environment proxy settings.
Remote backends, including container service names, honor the environment's
proxy, `NO_PROXY`, and certificate settings. Local backend requests and Ollama
status checks can share a client because both bypass environment settings.
Streamlit closes the clients when it releases the session's cached resources.
Report responses and PDF contents are not cached by these clients.

Start Ollama when you want to generate or regenerate an AI-assisted draft.
You can create and review manual drafts with FastAPI running and Ollama
stopped. [Local Ollama setup guide](../../../docs/LOCAL-OLLAMA-SETUP.md)

## Shut Down the Servers

Press **Ctrl+C** in the Streamlit terminal to stop the frontend. To stop
FastAPI, press **Ctrl+C** in its terminal. Saved reports remain in SQLite.

## Use the Frontend

1. **Sign in** with an account created through the setup commands. Report
   screens and history remain hidden until FastAPI verifies the session.
2. Under **History Reports**, select **New report**. Enter synthetic session
   notes and any optional session details. The social worker fills in the risk
   and mandated reporting fields.
3. Select **Written by hand** to start with blank DAP sections or
   **AI-assisted draft** to generate sections from the notes. AI-assisted
   drafts require notes.
4. In the review screen, compare the source notes with the DAP sections.
   Select **Save draft** after editing your own draft. An administrator can
   select **Approve saved draft**; the backend records the signed-in account
   as the reviewer, so there is no editable approver-name field.
5. Select **Prepare PDF**, then **Download PDF**. The PDF uses the last
   saved version. You can export drafts and approved reports.

Use **Filter report** and **Open report** under **History Reports** to find a
saved report. An administrator must select **Reopen as draft** before the
owner can edit or delete an approved report.
History shows 25 reports per page, newest first. Use **Previous** and **Next**
to browse matching reports. Applying or clearing filters returns to page one.

### Accounts and Permissions

Regular users see only their own reports. Administrators see all reports,
including unassigned reports from older databases, and can approve or reopen
them. Administrators view another user's content as read-only; only the owner
can edit, regenerate, or delete an unapproved draft. Approval and reopening
controls are hidden for regular users. The backend enforces the same rules.

Use **Sign out** in the sidebar when finished. The app revokes the server
session and clears browser-session state, including open reports, pending
notes, filters, password widgets, and PDF state. If the backend is unavailable,
local sign-out still clears the browser state and explains that server-side
revocation could not be confirmed.

Sessions last eight hours. Full app reruns verify the account with FastAPI;
the idle check also verifies server-side validity every 60 seconds while the
page is open. It reuses a recent full-page verification to avoid a duplicate
request. A failed idle check triggers a full-page login gate so cached report
screens are hidden during an outage, while credentials remain available for retry.
Expired sessions and backend `401` responses clear private state and return
to login. Role changes also clear cached reports before rendering again.
Tokens are sent on individual FastAPI requests, never stored in a shared
HTTP client's default headers or sent to Ollama.

### Change Your Password

Select **Change password** in the sidebar, enter your current password, and
enter and confirm the replacement. Use 15–1,024 characters for the new password.
Select **Change password** to submit. Success signs out all sessions, clears
private browser state, and returns to login. Sign in with the new password.

An incorrect current password leaves you signed in so you can retry. Five
incorrect guesses within five minutes cause a temporary limit shared with
login. The form never accepts another account's ID. Use **Back to reports**
to leave settings without changing your password or selected saved report.

### Manage Users

Administrators have a **Manage users** button to the right of **Change password**
in the sidebar. The sidebar starts at 420 pixels wide on desktop and can still
be resized. The screen lists
accounts in pages of 25, with username, display name, role, and activation status.
Use **Previous users** and **Next users** to browse; **Back to reports** returns
to the report screens.

Use **Search accounts** to enter part of a username or display name, then
press Enter or leave the field to apply it. Matching ignores case and includes
inactive accounts. The backend searches all accounts before paging the results;
**Previous users** and **Next users** keep the current search. Changing the
query resets the page and selected account. **Clear search** restores the full
list. No matches shows a message while account creation remains available.

Expand **Create account**, enter a username and display name, choose the role,
and enter and confirm a password of 15–1,024 characters. The default role is
`user`. Select **Create account**; the new user can sign in immediately. Submitted
password fields are cleared and the password is stored only as an Argon2id hash.

Under **Account status**, choose an account, set **Account active**, and select
**Save account status**. Deactivation revokes every existing session and keeps
the account's reports. Reactivation requires a fresh login. Your own status
controls are disabled, and the backend also protects the last active admin.
Regular users cannot open this screen or call the management endpoints.

The CLI remains available for the first administrator and demo setup.

To reset a forgotten password, select the account under **Account status** and
expand **Reset password**. Enter and confirm a new password of 15–1,024
characters, acknowledge that every session will be signed out, and select
**Reset password**. The account's role, activation status, and reports stay
the same. Inactive accounts remain inactive. Resetting your own admin password
returns you to the login screen; sign in with the new password.

To edit names, select the account and expand **Rename account**. Update
**New username**, **New display name**, or both, then select **Save account
names**. A username change requires checking the session-revocation
acknowledgement. The user signs in again with the new username and the same
password. Changing your own admin username returns you to login too.

Display-only edits keep sessions active and appear on the next session check.
Names must satisfy the existing account rules; usernames must be unique.
Report ownership, saved reports, and historical approver names are preserved.

To change permissions, select the account and expand **Change role**. Choose
**New role**, confirm the permission change and sign-out, then select **Save
role**. An admin can view every report and approve or reopen reports; regular
users see their own reports. Changing roles signs out every affected session.
The user must sign in again to use the new permissions. Saving the current
role keeps sessions active.

The last active admin cannot be demoted. You may demote your own account if
another active admin exists; this returns you to login. Promoting an inactive
account leaves it inactive. Reports, ownership, and prior approvals are preserved.

### Account Audit History

In **Manage users**, turn on **Show audit history** to view account actions and
authentication failures.
The table shows newest actions first, with UTC time, actor and account IDs,
username snapshots, action, and public before/after values. Names reflect the
time of the action. CLI and other trusted local actions appear as **Local
operation**, rather than being attributed to a signed-in user.

Use **Previous events** and **Next events** for pages of 25. **Refresh history**
returns to the newest entries. Turn off **Show audit history** to return to
account management. History is fetched only while this view is open.

Creation, name changes, activation changes, role changes, password resets, and
self-service password changes are recorded. Password values, hashes, tokens,
and report content are excluded. Rejected management changes and unchanged name,
role, or activation saves do not add account-change entries. Earlier actions
from before this feature was installed are not reconstructed. Only
administrators can read this history.

Failed logins, incorrect current passwords, and throttled attempts appear in
the same table as **Authentication attempt**. The account column shows the
submitted username; unknown usernames have a blank account ID. An attempt does
not establish who submitted it. Authentication events are limited to the last
30 days and at most 10,000 entries. Older failures are removed when the next
failure is recorded; account-change history is retained.

### Service Status


Streamlit checks FastAPI and Ollama when the report page opens and every
60 seconds while the session is active. The timer refreshes only the status
panel. Click **Backend Status** or **AI Status** to check immediately.
Other full-page reruns reuse each service's result for up to 60 seconds;
clicking a status button immediately rechecks that service.

If FastAPI cannot verify the session, report screens stay hidden. Start the
backend and select **Retry sign in status**, or sign out locally.

Within a verified session, if a health check fails, **Backend Status** turns red and the connection error
appears below the buttons. If report history couldn't load, start FastAPI
and click **Backend Status** to load it. **AI Status** checks whether Ollama
is reachable. AI-assisted drafting also needs the configured model installed.

### About and Contacts

Open the three-dot menu and select **About** for the project description.
Select **Report a bug** to open the team's **Contacts** page. Use
**Back to reports** to return to the report screens.

## Tests

From the repository root, use the Python 3.12 virtual environment created in
**Local Setup**. Install the test dependencies with
`python -m pip install -r requirements.txt`.

Run the frontend unit tests:

```shell
python -m pytest tests/unit -k frontend -v
```

The unit tests cover API response handling, Ollama status checks, report labels
and filters, date and time conversion, screen routing, session state, report
actions, authentication state, per-request token handling, and PDF download
controls. They also cover account and password forms, audit navigation, idle
verification timing, and the full-page gate after a failed idle check. They mock
HTTP requests and Streamlit controls to check each module independently.

Run the frontend integration tests:

```shell
python -m pytest tests/integration -k frontend -v
```

The integration tests use Streamlit's `AppTest` to enter values and click buttons.
Report workflow tests connect to FastAPI's test client and a temporary SQLite
database. Recovery tests simulate failed HTTP requests and backend reconnection.
A proxy regression test starts a temporary loopback HTTP server, and client
lifecycle tests check reuse, session isolation, and cleanup. Ollama status
responses are mocked, so both suites run without a model download.

| Workflow | What the integration tests verify |
| --- | --- |
| Login and logout | Real credential verification, rejected passwords, server session revocation, and clearing private browser state. |
| Account boundaries | Switching users cannot retain reports, filters, or PDF state; admin demotion clears previously visible reports. |
| Role controls and expiry | Only admins see approval/reopening controls, other owners' reports are read-only for admins, and expired or revoked sessions return to login. |
| User management | Admin GUI creation, immediate new-user login, activation changes, session revocation, reactivation, and disabled self-deactivation controls. |
| Account renaming | New-name login, preserved report ownership, display-only changes without logout, and admin self-rename returning to login. |
| Account roles | Promotion and demotion with new-login permissions, session revocation, last-admin protection, and self-demotion returning to login. |
| Account search | Name matching beyond the first page, reset pagination and selection, no matches, and clearing the query. |
| Audit history | Authenticated actor attribution, public changes without credentials, unknown authentication targets without fabricated actors, refreshing history, and returning to account management. |
| Document import | Authenticated upload, editable extraction preview, Append/Replace, preserved notes and Session Details, length limits, saving an existing draft, and clearing import state on logout, expiry, or revocation. |
| Idle session validity | The idle callback detects logout, deactivation, password reset, renaming, and role changes, clearing cached report/PDF state without a report action. |
| Password reset | Confirmed replacement passwords, revoked user sessions, successful login with the new password, and admin self-reset returning to login. |
| Password change | Current-password rejection without logout, regular/admin self-service changes, cleared private state, login with the new password, and preserved saved reports. |
| Draft recovery | Retry opens the saved report after a failed fetch without generating a duplicate. |
| Backend reconnection | An unverifiable session hides report screens; retrying session verification restores access after recovery. |
| Validation errors | Invalid session times display the backend explanation, retain pending edits, and leave the saved report unchanged. |
| Proxy handling and clients | Local requests work with a configured proxy; cached clients remain isolated by session and are closed on release. |
| History pagination | Previous/Next navigation shows the correct page; applying or clearing filters returns to page one. |
| Save and reopen | All three saved DAP sections persist after opening another report. |
| Approval and reopening | Unsaved edits block approval, approved fields become read-only, and confirmed reopening restores editing. |
| Concurrent edits | A stale save displays a conflict, preserves pending edits, and protects the newer saved revision. |
| Draft deletion | Confirmation is required, deletion refreshes history, and the interface returns to blank session notes. |
| Blank notes | AI generation requires notes, while handwritten drafts can start with blank notes. |
| Back to notes | Pending DAP and metadata edits carry into the notes screen and save to the same report. |
| Discard changes | Saved values are restored without writing pending changes to SQLite. |

Both suites run in the existing **Unit Tests** and **Integration Tests** CI jobs.
Coverage from both jobs is combined into separate backend and frontend reports.
The frontend must meet its own 90% minimum, independently of backend coverage.
Both reports are produced even if either threshold fails, and either failure
blocks the wheel build.
The installed-wheel validation also checks authenticated PNG/PDF recognition,
manual draft creation, saving, and PDF export on Windows, Ubuntu, and macOS.

## Troubleshooting

| What you see | What to do |
| --- | --- |
| Sign-in credentials are rejected | Check the account name and password. Run `dap-assistant init-demo-users` against the backend's database if demo accounts have not been created. |
| Your session could not be verified | Start FastAPI and select **Retry sign in status**. You can still sign out locally. |
| Approval or reopening controls are missing | These actions require an administrator account. Regular users can read and export their own approved reports. |
| `ModuleNotFoundError: No module named 'documentation_assistant'` | Set `PYTHONPATH` to the repository's `src` folder and restart Streamlit. |
| `File does not exist` when launching Streamlit | Run the command from the repository root and keep the `src/` prefix in the script path. |
| Backend Status is red and a connection error appears below it | Start FastAPI, then click **Backend Status** to check again and load report history. |
| AI Status reports Ollama is unreachable | Start Ollama and click **AI Status** to check again. If generation reports that the model is unavailable, check that FastAPI's configured model is installed. |
| The app says the draft was saved but could not be opened | Click **Retry opening draft** in the same browser tab. The button uses the saved report ID. |
| Saving displays a validation explanation | Correct the indicated values and retry. For session times, the end must be on or after the start on the same day. Rejected changes are not saved. |
