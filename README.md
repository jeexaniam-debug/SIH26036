# Legal Metrology Digital Verification System (SIH26036)

[Python]
[FastAPI]
[React]
[Tests]

A full-stack platform that digitises the verification and certification of Non-Automatic Weighing Instruments (NAWI) under **OIML R 76-1:2006**. It replaces paper-based stamping with a tracked workflow: owners register instruments, officers inspect them, a deterministic engine evaluates the test results, and administrators issue PDF certificates that anyone can check by scanning a QR code.

Built for **Smart India Hackathon 2026** (problem statement `SIH26036`).

---

## Contents

1. [The Problem](#1-the-problem)
2. [What It Does](#2-what-it-does)
3. [Tech Stack](#3-tech-stack)
4. [Project Structure](#4-project-structure)
5. [Roles and Permissions](#5-roles-and-permissions)
6. [Verification Workflow](#6-verification-workflow)
7. [The OIML R 76 Evaluation Engine](#7-the-oiml-r-76-evaluation-engine)
8. [Certificates and Public Verification](#8-certificates-and-public-verification)
9. [Offline Inspection Sync](#9-offline-inspection-sync)
10. [Admin Console and Audit Log](#10-admin-console-and-audit-log)
11. [API Reference](#11-api-reference)
12. [Getting Started](#12-getting-started)
13. [Demo Accounts](#13-demo-accounts)
14. [Testing](#14-testing)
15. [Known Limitations](#15-known-limitations)
16. [Author](#16-author)

---

## 1. The Problem

Weighing instruments used in shops, hospitals, industry, and law enforcement must be verified periodically by Legal Metrology officers. Paper records are easy to forge, hard to trace, and depend on manual error calculations. A consumer or inspector also has no quick way to check whether a certificate is genuine.

---

## 2. What It Does

- Lets business owners register weighing instruments and request verification online.
- Guides each request through a fixed state machine, so no step can be skipped or run out of order.
- Evaluates inspection results on the server using a deterministic **OIML R 76-1:2006** engine, so officers and clients cannot alter the outcome.
- Issues PDF certificates with a unique verification token and an embedded QR code.
- Offers a public, no-login verification endpoint.
- Supports offline field inspections that sync later without creating duplicate records.
- Restricts every action by role, and isolates each owner's organisation data.
- Records every significant action in an audit log.

---

## 3. Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend** | Python 3.11+, FastAPI, SQLAlchemy 2.0, Pydantic v2 |
| **Auth** | JWT (`PyJWT`), `bcrypt` password hashing |
| **Documents** | ReportLab (PDF), Pillow and a QR service (QR codes) |
| **Database** | SQLite |
| **Frontend** | React 18, Vite 5, React Router v6, Axios, Lucide React |
| **Tests** | `pytest` |

The backend separates concerns: routers handle HTTP, schemas validate data, services run business workflows, models handle persistence, and the OIML engine holds the metrology calculations.

---

## 4. Project Structure

```text
sih26036/
├── backend/
│   ├── app/
│   │   ├── core/        # Database, security (JWT, bcrypt), configuration
│   │   ├── engines/     # OIML R 76 rules, calculators, evaluation logic
│   │   ├── models/      # SQLAlchemy models (Instrument, Application, ...)
│   │   ├── routers/     # FastAPI endpoints
│   │   ├── schemas/     # Pydantic request/response models
│   │   └── services/    # Audit, PDF and QR services
│   ├── tests/           # pytest unit and integration tests
│   ├── requirements.txt
│   └── seed_data.py     # Demo data script
└── frontend/
    ├── src/
    │   ├── api/         # Axios client that attaches the bearer token
    │   ├── components/  # Sidebar, Navbar, OfflineSimulator, ProtectedRoute
    │   ├── pages/       # Owner, Officer and Admin dashboards, public verify page
    │   └── styles/
    ├── package.json
    └── vite.config.js   # Proxies /api to the backend
5. Roles and PermissionsActionOwnerOfficerAdminPublicRegister instrumentOwn organisationNoNoNoCreate and submit applicationOwn organisationNoNoNoAccept and assign applicationNoYesYesNoConduct inspection and enter test resultsNoAssigned onlyYesNoSync offline inspectionsNoYesYesNoIssue certificateNoNoYesNoRevoke certificateNoNoYesNoManage user rolesNoNoYesNoView audit log (read-only)NoNoYesNoVerify a certificate by QR tokenYesYesYesYesOwners only ever see their own organisation's instruments and applications.6. Verification WorkflowEach application moves forward through a fixed state machine. Invalid transitions are rejected.PlaintextDRAFT → SUBMITTED → ASSIGNED → INSPECTION_PENDING → VALIDATED → CERTIFIED
Register instrument. The owner enters capacity, verification scale interval e, accuracy class, manufacturer, and model.Submit application. The owner creates a request (DRAFT) and submits it (SUBMITTED).Assign. An officer accepts the application (ASSIGNED).Inspect. The officer starts the inspection (INSPECTION_PENDING) and records test observations.Evaluate. The server computes the results. If every test passes, the application becomes VALIDATED.Certify. An admin approves it, which generates the PDF certificate and QR code (CERTIFIED).7. The OIML R 76 Evaluation EngineThe engine lives in backend/app/engines/oiml_r76/ and implements the accuracy-class rules of OIML R 76-1:2006. It is deterministic: the same inputs always give the same result.Accuracy classes: I (special), II (high), III (medium, e.g. retail and commercial scales), IIII (ordinary).Tests EvaluatedAccuracy (linearity): Compares readings with the applied reference loads against the maximum permissible error (MPE). The MPE is expressed in multiples of the scale interval e and depends on the load, measured in units of e. For example, for the tiers implemented in the code:Load mMPE$0 \le m \le 500\,e$$\pm 1.0\,e$$500\,e < m \le 2000\,e$$\pm 2.0\,e$$2000\,e < m \le 10000\,e$$\pm 3.0\,e$Zero setting: The zero-return error must be within $\pm 0.25\,e$.Repeatability: The spread between the highest and lowest readings for the same load must not exceed the applicable MPE.Eccentricity (corner load): A load of one third of maximum capacity is placed at the platform corners and each reading is checked.Offline-submitted observations go through the same calculator on the server.8. Certificates and Public VerificationWhen an admin approves a validated application:PDF: ReportLab generates a certificate with the applicant details, instrument specifications, a test summary, and the verifying officer.Token: The certificate gets a random UUID4 verification token.QR code: A QR code pointing to /verify/{verification_token} is embedded in the PDF.Public lookup: GET /api/v1/public/verify/{token} needs no login. It returns the certificate status, instrument details, and expiry date, and excludes credentials and internal data.An admin can revoke a certificate, for example for a damaged or tampered instrument. A revoked certificate then shows as revoked on public lookup.9. Offline Inspection SyncField officers often work without a reliable connection:The frontend includes an offline inspector simulator (OfflineSimulator.jsx) that queues inspections locally.POST /api/v1/sync/offline-inspections accepts batches. Each record carries a unique offline_submission_id, so network retries never create duplicate inspections or test records.Observations from the client are never trusted: the server recalculates every result with OIMLR76Calculator.10. Admin Console and Audit LogDashboard with counts of instruments, pending applications, active inspections, and issued, expired, and revoked certificates.System-wide view of every application and instrument.User directory and role management. An admin cannot remove their own admin role.Certificate revocation.Audit log of user registrations, status changes, test evaluations, and certificate actions, exposed read-only through GET /api/v1/admin/audit-events. The API provides no way to edit or delete entries.11. API ReferenceAll endpoints except login and public verification need the header Authorization: Bearer <token>. With the backend running, FastAPI's interactive documentation is available at /docs.AuthenticationMethodPathDescriptionPOST/api/v1/auth/loginLog in and receive a JWTGET/api/v1/auth/meCurrent user and organisationInstruments and ApplicationsMethodPathDescriptionPOST/api/v1/instrumentsRegister an instrument (owner)GET/api/v1/instrumentsOwners see their organisation; officers and admins see allPOST/api/v1/applicationsCreate a draft applicationPOST/api/v1/applications/{id}/submitDRAFT to SUBMITTEDPOST/api/v1/applications/{id}/acceptOfficer accepts a submitted applicationInspectionsMethodPathDescriptionPOST/api/v1/inspectionsStart an inspectionPOST/api/v1/inspections/{id}/resultsSubmit observations and run the OIML evaluationPOST/api/v1/sync/offline-inspectionsIdempotent batch upload of offline inspectionsCertificatesMethodPathDescriptionPOST/api/v1/certificates/generateIssue a certificate for a validated applicationPOST/api/v1/certificates/{id}/revokeRevoke a certificate (admin)GET/api/v1/public/verify/{token}Public certificate lookup, no loginAdministrationMethodPathDescriptionGET/api/v1/admin/dashboardSystem KPIsGET/api/v1/admin/applicationsAll applicationsGET/api/v1/admin/usersUser directory (no password hashes)PATCH/api/v1/admin/users/{id}/roleChange a user's roleGET/api/v1/admin/audit-eventsAudit log12. Getting StartedPrerequisites: Python 3.11+ and Node.js 18+.BackendBashcd backend
python -m venv venv

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
python seed_data.py                      # loads demo organisations, users and instruments
uvicorn app.main:app --reload --port 8001
FrontendBashcd frontend
npm install
npm run dev
On Windows PowerShell, use npm.cmd if script execution is restricted. Open http://localhost:5173. Vite proxies /api requests to http://127.0.0.1:8001.Production BuildBashcd frontend
npm run build      # output in frontend/dist
Configuration for the database and JWT settings lives in backend/app/core/. Change the JWT secret before using the system anywhere other than a local demo.13. Demo Accountsseed_data.py creates these accounts for local testing only:RoleEmailPasswordOwnerowner@demo.comdemo123Officerofficer@demo.comdemo123Adminadmin@demo.comdemo123Remove or change them before any real deployment.14. TestingBashcd backend
python -m pytest tests/ -v
The suite has 70 tests:FileTestsCoverstest_state_machine.py9Workflow transitions and rejection of invalid onestest_rbac.py9Owner isolation, token checks, permission boundariestest_phase3_owner_flow.py6Instrument registration and application lifecycletest_phase4_officer_flow.py8MPE calculations, zero, repeatability and corner-load teststest_phase5_certificates.py13Token generation, QR embedding, public verificationtest_phase6_admin.py16KPIs, role management, audit loggingtest_phase7_hardening_sync.py9Offline sync idempotency, input validation15. Known LimitationsCertificate tokens are not digital signatures. Authenticity is checked by looking the random token up in the database. Anyone who can alter the database could alter a record. Signing certificates (for example with a private key) is the natural next step.The audit log is protected at the application level. The API offers no edit or delete, but the database itself does not enforce immutability.Offline mode is simulated. The frontend queue demonstrates the sync flow and the backend is idempotent, but there is no installable mobile app or service-worker offline support yet.SQLite is used for development, testing, and the demo. A multi-user deployment would need a server database such as PostgreSQL.Demo data and credentials are for local testing only.16. AuthorJeevanantham SGitHub: jeexaniam-debug · LinkedIn: jeevananthams7
