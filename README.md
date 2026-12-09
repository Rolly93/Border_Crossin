# Xborder — Real-Time Cross-Border Shipment Tracker

🌐 **[Live Demo](https://border-crossin.onrender.com/)** (mock data) | 📂 API docs: `http://localhost:8000/docs` when running locally

![Status](https://img.shields.io/badge/Status-Pre--release-green?style=for-the-badge)
![Focus](https://img.shields.io/badge/Focus-Logistics%20%26%20Automation-orange?style=for-the-badge)

![Python Version](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-6-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![CI](https://github.com/Rolly93/Border_Crossin/actions/workflows/ci.yml/badge.svg)
![AWS](https://img.shields.io/badge/AWS-Lambda%20%7C%20DynamoDB%20%7C%20SES-FF9900?style=for-the-badge&logo=amazonaws&logoColor=white)

Logistics dashboard for carriers that move freight between Mexico and the United States. Dispatchers
assign shipments to units and drivers and record each border event. The system then sends the event
XML to the client over SFTP and emails status updates to the client's contacts.

Each carrier company runs its own installation, in one of two ways. Both are built from the same
code and version, and update themselves from the same GitHub release:

| Option | For | Runs on | Database |
| :--- | :--- | :--- | :--- |
| **Docker server** | Companies with a server, many users | Windows + Docker Desktop | MySQL |
| **XBorder Desktop** | Small offices, one PC shared over the Wi-Fi | A single `XBorder.exe`, nothing to install | SQLite |

A central AWS service licenses the installations and sends the emails and support alerts (email
and WhatsApp).

---

## ✨ Features

- **Dashboard and history:** live view of active shipments, plus the full history with search,
  sorting and filters by date, client and status (all done on the server).
- **Shipments:** northbound or southbound, 53 ft trailer or consolidated, client reference rules,
  cancellation with a reason, and the Carta Porte UUID (read from the stamped XML in the browser).
- **Automatic XML over SFTP:** each new event generates the client's XML and uploads it in the
  background with retries. The result shows live in the app, and a resend screen handles failures.
- **Email notifications:** assignment and status emails to the client's contacts, sent with AWS SES.
- **Clients, employees, units:** drivers with license and ANAM badge (gafete), and unit ↔ driver
  assignment.
- **Security:**
  - JWT login with rate limiting and admin roles.
  - Personal data (RFC, license, badge, tag) encrypted in the database and in transit.
  - Optional HTTPS with a local certificate authority.
- **Server-error alerts:** unhandled errors reach support by email or WhatsApp, with protection
  against floods of repeated alerts. User errors such as duplicates or validation never alert.
- **Licensing:** each company has a license renewed every month. When it expires or is suspended,
  a banner appears in the app.
- **Self-update:** the admin is told when a new version is out and chooses *update now*,
  *schedule* or *later*. The server then installs it on its own, with a checked backup and an
  automatic return to the previous version if something fails.
- **Desktop mode:** the same app in its own window, kept running in the tray, reachable from
  other PCs and phones on the network through an address and QR code shown in the app.

---

## 🏗️ Architecture

```text
Company server (Windows + Docker)                         AWS (central)
┌──────────────────────────────────────────┐            ┌──────────────────────────────┐
│ nginx + React app  ──►  FastAPI backend  │── HTTPS ──►│ Notifier Lambda              │
│                         │        │       │  x-api-key │  ├─ license check (DynamoDB) │
│                       MySQL    XML files │            │  ├─ email (SES)              │
│                                  │       │            │  └─ WhatsApp / support alerts│
│ update agent (scheduled task)    ▼       │            │ Admin API (Cognito + MFA)    │
└──────────────────────────────── SFTP ────┘            └──────────────────────────────┘
                                   │                                 ▲
                                   ▼                                 │
                        Client SFTP server                 Owner's admin tool
```

| Folder | Content |
| :--- | :--- |
| `backend/` | FastAPI: `routes/` → `service/` → `repository/` → `model/` (SQLAlchemy) |
| `Frontend/` | React 19 + TypeScript + Vite + Mantine, organized by feature (`src/features/`) |
| `aws/` | Notifier and admin Lambdas, SAM template, owner's admin tool. See [aws/README.md](aws/README.md) |
| `deploy/` | Windows scripts to install, update, back up and enable HTTPS. See [deploy/README.md](deploy/README.md) |
| `desktop/` | XBorder Desktop: launcher (window, tray, LAN, backups, updates) and PyInstaller spec |

---

## 🚀 Getting Started

### Docker (test environment)

```bash
docker compose up -d --build --wait
```

Once it's up:

- App: `http://localhost:18080`
- API: `http://localhost:18000/docs`
- MailHog (captured emails): `http://localhost:18025`

The test environment brings its own MySQL, an SFTP simulator and a fake AWS service. On first run,
open `/onetime` to create the first admin account.

To load sample data for volume testing:

```bash
docker compose exec backend python -m scripts.seed_mock_data --yes
```

### Local development

Backend (from `backend/`, Python 3.11+):

```bash
python -m venv .venv
.venv\Scripts\activate            # POSIX: source .venv/bin/activate
pip install -r requirements.txt bcrypt
cp .env.example .env              # set JWT_SECRET_KEY and FERNET_KEY
python -m scripts.init_db
uvicorn main:app --reload --port 8000
```

Frontend (from `Frontend/`):

```bash
npm install
cp .env.example .env              # VITE_USE_MOCK=true runs without a backend
npm run dev
```

Checks: `npm run typecheck`, `npm run lint`, `npm run vitest`, `npm run build`.

### CI/CD

- **CI** ([ci.yml](.github/workflows/ci.yml)): on every push to `main` and every pull request it
  runs the frontend typecheck, lint, tests and build; a backend startup smoke test; a syntax check
  of the Lambdas and the PowerShell scripts; and the end-to-end suite in Docker.
- **Release** ([release.yml](.github/workflows/release.yml)): pushing a version tag publishes it.

  ```bash
  git tag v1.2.0 && git push origin v1.2.0
  ```

  It runs the e2e tests, pushes the images to GitHub Container Registry (`1.2.0`, then `stable`)
  and attaches the installer zip, `XBorder-1.2.0.exe` and `latest.json` to a draft GitHub
  release. Docker servers see the new version within 6 hours and their admin chooses when to
  update. Desktop installs read the **latest published** release, so publish the draft once
  it's checked.

### XBorder Desktop (single .exe)

For small companies, without Docker: `XBorder.exe` runs the whole system with SQLite, opens it in
its own window (pywebview) and serves the other PCs and phones on the same network at
`http://<pc-ip>:8765` (shown with a QR code in the app). Closing the window keeps it running in the
tray. Data lives in `C:\ProgramData\XBorder Desktop`, outside the .exe, with daily backups and
the same in-app updates (backup first, automatic rollback). Build it with
`deploy/build-desktop.ps1 -Version x.y.z`; see [deploy/README.md](deploy/README.md).

The frontend talks to the backend on the same address it was opened from, so no IP is configured
anywhere: `Frontend/.env.desktop` (committed, no secrets) builds it that way.

### Production

Company servers are installed and updated only through the PowerShell scripts in `deploy/`
(`install.ps1`, `update.ps1`, `enable-https.ps1`, …). See [deploy/README.md](deploy/README.md).

> Never commit `.env` files, certificates or keys, `aws/tools/admin.json`, or database files.
> If `FERNET_KEY` is lost, the encrypted data and the SFTP passwords can't be read anymore. Keep a backup of it.

---

## 🗺️ Roadmap

- [x] FastAPI backend, React dashboard, shipment history
- [x] Outgoing XML events over SFTP with retries and resend
- [x] Email notifications and server-error alerts through AWS
- [x] Encrypted personal data, HTTPS
- [x] Docker (test, e2e and production compose files)
- [x] Licensing per company (DynamoDB) and owner's admin tool (Cognito + MFA)
- [x] In-app self-update with backup and rollback
- [x] XBorder Desktop: single .exe with SQLite, desktop window and LAN access
- [x] CI/CD with GitHub Actions (tests on every push, releases to GHCR from a version tag)
- [ ] Code-signing certificate for the .exe (avoids the Windows SmartScreen warning)

---

## 📊 Logistics Event Tracking Matrix

Each recorded event is sent to the client as an XML file over SFTP.

| Event Code | Description | Format | Transmission Mode |
| :--- | :--- | :---: | :---: |
| **AFS** | Arrival at Origin Yard (Llegada) | XML | SFTP |
| **DPU** | Departure from Origin (Salida) | XML | SFTP |
| **EXR** | Mexican Customs Inspection (Inspección Aduana MX) | XML | SFTP |
| **ECC** | Mexican Customs Clearance (Modulación Aduana MX) | XML | SFTP |
| **ILR** | US Customs Inspection (Inspección Aduana USA) | XML | SFTP |
| **CLR** | US Customs Clearance (Modulación Aduana USA) | XML | SFTP |
| **ST1** | Yard Diversion / Safekeeping (Desviación de Yarda / Resguardo) | XML | SFTP |
| **TSC** | Final Delivery (Entrega) | XML | SFTP |

---

## 📂 File Naming Convention

All outgoing files use this uppercase format:

```text
SCAC_REFERENCIA_EVENTO_YYYYMMDDHHMMSS.xml
```

- **Example:** `GALA_92B1341866_CLR_20260305121126.xml`

---

## 📑 XML Schema Specification

### Elements and Attributes Matrix

| Parent Tag | Attribute | Description |
| :--- | :--- | :--- |
| `<AvisoEventos />` | `ReferenciaExpd` | Client reference (10 characters, starts with `82B` or `92B`) |
| | `TipoOperacion` | `2` northbound (export), `1` southbound (import, not sent yet) |
| | `CodigoTransportista` | Carrier's Standard Carrier Alpha Code (SCAC) |
| | `ReferenciaTransportista` | Carrier's shipment number |
| | `CodigoEvento` | Logistics event code (e.g., AFS, CLR) |
| | `FechaHoraEvento` | Event time, `YYYY-MM-DDTHH:MM:SS` |
| | `Comentarios` | Operational remarks or status description |

### Payload Template

```xml
<AvisoEventos
    ReferenciaExpd="REFERENCIA_CLIENTE"
    TipoOperacion="2"
    CodigoTransportista="SCAC"
    ReferenciaTransportista="NUMERO_EMBARQUE"
    CodigoEvento="EVENTO"
    FechaHoraEvento="YYYY-MM-DDTHH:MM:SS"
    Comentarios="ESTATUS/RECIBE"
/>
```

### Production Example Payload

```xml
<AvisoEventos ReferenciaExpd="92B1319284" TipoOperacion="2" CodigoTransportista="GALA" ReferenciaTransportista="92B1319284" CodigoEvento="AFS" FechaHoraEvento="2025-10-30T18:05:00" Comentarios="Llegando a Patio Origen"/>
```

## License

XBorder is **source-available** under the [Elastic License 2.0](LICENSE), copyright (c) 2026 Rolando Guadalupe Rios Lopez (abxidev).

- You may read and study the code.
- You may **not** offer it to others as a hosted or managed service, and you may **not** remove or bypass the license key (company key) checks.
- Using XBorder in a company requires an active subscription. See [NOTICE](NOTICE).

The open-source libraries it includes and their licenses are listed in [THIRD_PARTY_NOTICES.txt](Frontend/public/THIRD_PARTY_NOTICES.txt). Regenerate it with `deploy/third_party_notices.py` when dependencies change.
