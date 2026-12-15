# AGENTS.md — Border_Crossin

## Layout

- Monorepo: `backend/` FastAPI + `Frontend/` React/TypeScript/Vite + `aws/` Lambdas (`aws/assignation_notifier/` SES/WhatsApp notifier, `aws/admin_api/` admin API; see `aws/README.md`). No root JS workspace.
- Backend layered `routes/` → `service/` / `utility/` → `repository/` → `model/`; `deps/auth.py`; `schema/`. Run backend from `backend/`; imports are `from database import engine`, `from config.config import Env`. `main.py` `Base.metadata.create_all` + `upgrade_unit_schema`.
- Frontend feature-based `Frontend/src/features/` + `pages/` + `components/`; package `mantine-vite-template`; React 19, TS 6, Vite 8, Mantine. `Frontend/src/mocks/` + `VITE_USE_MOCK=true`; `Frontend/src/types/api.d.ts` generated. Table sort/search: `src/components/table/` (`useTableView`, `SortableTh`, `TableSearch`) works in the browser for already-loaded lists (dashboard, clients, employees, units, SFTP); with infinite scroll, `useLoadRemainingPages` fetches the rest while searching/sorting. Historial sorts/searches in the backend instead.
- **i18n (frontend only):** `src/i18n.ts` (i18next, `es` default + `en`, choice in localStorage `i18nextLng`, first visit follows the browser) + `components/LanguageToggle` (header and login). Every visible string goes in **both** `src/locales/es/translation.json` and `en/translation.json` (`locales/translation.test.ts` checks same keys/vars; `i18next.d.ts` types keys from `es`, so a missing key fails `tsc`). Outside components call `i18n.t()` at call time, never at module load; option/column lists store keys. Server messages, emails, XML and mocks stay Spanish.
- Sales/support contact shown in the app (login footer, sidebar "Contacto" modal, license banner): `Frontend/src/config/contact.ts` only.
- License: Elastic License 2.0 (`LICENSE`, `NOTICE`); the Lambda key check (`integrations/aws_lambda_client.py`) is "license key functionality", keep it intact. Dependency changes: rerun `desktop/.venv/Scripts/python deploy/third_party_notices.py` (writes `Frontend/public/THIRD_PARTY_NOTICES.txt`).
- SQLAlchemy DB. CI/CD in `.github/workflows/` (see below); no repo-local OpenCode config. This `AGENTS.md` + `PROJECT_CONTEXT.md` are repo instructions/context; `README.md` XML schema; `erDiagram.mmd` ER.

## Setup

Backend (from `backend/`):

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate ; POSIX: source .venv/bin/activate
pip install -r requirements.txt
pip install bcrypt   # scripts.init_db imports bcrypt; not listed in requirements.txt
cp .env.example .env
# set JWT_SECRET_KEY + FERNET_KEY; don't commit .env
python -m scripts.init_db
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

`config.config` loads `backend/.env`; `database.py` also `load_dotenv()`. `.env*` gitignored. Python 3.11+. No known `requirements.txt` conflicts.

Frontend (from `Frontend/`):

```bash
npm install
cp .env.example .env
npm run dev
```

`VITE_API_URL`; `VITE_USE_MOCK=true` mock. `npm run prepare` installs husky; `lint-staged`. 

Docker: `docker compose up -d --build --wait` = **testing** (app `:18080`, API `:18000/docs`, MailHog `:18025`, fake Lambda `:19000`, SFTP simulator; own MySQL; reads no `.env`). `docker-compose.e2e.yml` = automated tests (`up -d --build --wait`, `run --rm e2e`, `down -v`). `docker-compose.prod.yml` = production, only through `deploy/` scripts (see `deploy/README.md`). Shared definitions in `docker-compose.base.yml` (`extends`). `backend/constraints.txt` pins image versions.

## Commands

Backend from `backend/`:

- `uvicorn main:app --host 0.0.0.0 --port 8000 --reload`
- `python -m scripts.init_db`: create tables + seed `Expeditors` + reference rules via `scripts.seed_reference_rules`. Existing tables skip `create_all`. **Seeds no admin**: with no users, `/onetime` → `POST /employees/create` (no token) creates the first account, CSR only, always admin, works once (closed once any user exists). 
- `python -m scripts.seed_mock_data --yes [--shipments N] [--purge]`: volume test data (6 `MOCK ...` clients, users `mock.*` / `Mock1234!`, 25 operators+units `MK-###`, 2,000 `MOCK-#####` shipments with events/guides/cancellations/UUIDs); refuses unless `ENVIRONMENT` is explicitly `testing`/`development`; `--purge` removes only mock data; runs `ANALYZE TABLE` on MySQL after loading. Docker: `docker compose exec backend python -m scripts.seed_mock_data --yes`.
- `alembic` (`alembic.ini`, `migrations/`); `get_database_url()` for alembic. No backend unit tests; `python -m scripts.smoke_test` (needs `ENVIRONMENT`/`DATABASE_URL`/`JWT_SECRET_KEY`/`FERNET_KEY` set) boots the full app on an empty DB and checks `/health`, public key, auth, OpenAPI.

Frontend from `Frontend/`:

- `npm run dev`, `npm run preview`
- `npm run typecheck` (`tsc --noEmit`)
- `npm run lint` = `oxlint .` + `stylelint '**/*.css' --cache`; `npm run oxlint`, `npm run stylelint`
- `npm run format:test`, `npm run format:write`
- `npm run vitest`, `npm run vitest:watch`; test files `src/features/shipments/domain/` (`cartaPorte.test.ts`, `shipmentColumns.test.ts`) + `src/components/table/tableView.test.ts` (no vitest config: DOM tests need the `// @vitest-environment jsdom` pragma); single test `npx vitest run src/path/file.test.ts`; Vitest `jsdom`, `vitest.setup.mjs`, MSW
- `npm run build` = `tsc && vite build`; `npx vite build` skips typecheck
- `npm test` = `typecheck && format:test && lint && vitest && build`; not guaranteed green (`format:test`/`stylelint` have no config); CI runs `typecheck`, `oxlint`, `vitest`, `vite build` (oxlint errors fail CI, warnings don't)
- `npm run generate:api` (backend `:8000/openapi.json` → `src/types/api.d.ts`)
- `npm run storybook`, `npm run storybook:build`

## CI/CD (GitHub Actions)

- `.github/workflows/ci.yml` (push to `main`, PRs): frontend (`npm ci` with `HUSKY=0`, typecheck, oxlint, vitest, vite build), backend (`pip -c constraints.txt`, compileall, `scripts.smoke_test` on SQLite), `aws` compileall, `deploy/*.ps1` parse + ASCII-only check, then e2e (`docker-compose.e2e.yml`). No secrets.
- `.github/workflows/release.yml` (tag `vX.Y.Z`): runs `deploy/publish.ps1` under pwsh on Linux (e2e, build, push `X.Y.Z` then `stable` to GHCR, installer zip) and attaches the zip to a **draft** release. Repo variables (optional): `IMAGE_PREFIX` (default `ghcr.io/<owner>/border_crossin`), `ENDPOINT_AWS`. Company servers pick up `stable` through the update agent. Lambdas are still packaged/uploaded manually.

## XBorder Desktop (`desktop/`, single .exe)

- Second install option (Docker stays). `desktop/launcher.py`: loads/creates `settings.env` (keys created once, never regenerated; refuses to start if a DB exists without `FERNET_KEY`), sets env **before** importing `main` (`ENVIRONMENT=production`, `XB_DESKTOP=1`, `DATABASE_URL=sqlite:///...`, `XML_ROOT`, `UPDATES_DIR`, `FRONTEND_DIST`, `APP_VERSION`, `XB_PORT`), runs uvicorn in a thread (one process), pywebview window (close = hide), pystray tray, single instance (mutex + `show.flag`), firewall rule (private, one UAC prompt), daily SQLite backup (`desktop/backup.py`, backup API + `integrity_check`).
- Desktop texts: every Windows-side string (tray, message boxes, LAN/AWS/setup windows) lives in `desktop/texts.py` in `es` + `en` (`test_texts.py` checks same keys/vars; CI runs it); `updater.py` statuses stay Spanish. First start (no `SHORTCUTS_ASKED` in settings.env, also after updating from older versions): main window hidden, welcome window asks language (`LANGUAGE`) then offers Start-menu/desktop shortcuts (`desktop/shortcuts.py`, per user, PowerShell `WScript.Shell`, target = exe in place; `SHORTCUT_EXE` + `refresh_if_moved` re-point them if the exe moves); firewall question waits for it. Tray: "Accesos directos..." and "Idioma / Language..."; the web app gets the language via `/?lng=` (i18n `querystring` detection).
- Data: `%ProgramData%\XBorder Desktop` (`XB_DATA_DIR` overrides, tests only). Backend desktop bits are off unless `XB_DESKTOP=1`/`FRONTEND_DIST`: `environment.is_desktop()` allows SQLite in production; `database.py` SQLite WAL/busy_timeout/foreign_keys; `main.py` serves `FRONTEND_DIST` (`/assets` mount + `index.html`/files in the 404 handler, API 404s stay JSON); `GET /system/lan-address` (desktop only; `utility/lan_address.py`, QR SVG via `qrcode`); `xml_folder` accepts a Windows `XML_ROOT`. Frontend: `features/system/LanAddressButton.tsx` (hidden on 404); build with `vite build --mode desktop` (`Frontend/.env.desktop`: same-origin API).
- Updates (`desktop/updater.py`) reuse `update_service` files: `latest.json` from the published GitHub release (`releases/latest/download`), URL prefix + SHA-256 checked, pre-update backup; the old process is the watchdog: stops server, `engine.dispose()`, renames itself `*.old.exe`, starts the new exe **with `PYINSTALLER_RESET_ENVIRONMENT=1`** (else it reuses the old `_MEI` temp dir), waits for `/health` version + `index.html`; otherwise restores exe + DB and writes `failed`. `XB_UPDATE_URL`/`XB_DOWNLOAD_PREFIX` override for local tests.
- Build: `deploy/build-desktop.ps1 -Version x.y.z` (`desktop/.venv`, `desktop/requirements.txt`, generated `desktop/build/_build_info.py` read by `build_info.py`, `desktop/xborder.spec`) → `deploy/dist/XBorder-x.y.z.exe` + `latest.json`. `release.yml` job `desktop` (windows-latest) uploads both to the draft release.

## Environment / security

- **`ENVIRONMENT`** (`backend/config/environment.py`, checked before the DB connection): `development` (default, no restrictions), `testing` (only `fake-lambda` and SFTP host `sftp`), `production` (refuses weak/test keys, SQLite, `CORS_ORIGINS=*`, non-https or simulator `ENDPOINT_AWS`; no `/docs`). `/health` returns `environment` + `version`; `EnvironmentBanner` shows PRUEBAS. `LOGIN_RATE_LIMIT` (default `10/minute`). 
- **Self-update:** `deploy/update-agent.ps1` (scheduled task "XBorder actualizaciones", every 5 min, registered by `lib.ps1` `Register-UpdateAgent`) checks the registry every 6h and talks to the backend through files in `UPDATES_DIR` (`C:\XBorder\updates` → `/data/updates`): agent writes `available.json`/`status.json` (with `pid`), backend (`service/update_service.py`, `GET /system/updates`, admin `POST`/`DELETE /system/updates/schedule`) writes `request.json`; at the scheduled time the agent runs `update.ps1 -Yes` via `Start-Process` (never `& ... *>`: PS 5.1 + `Stop` turns Docker stderr into a fatal error). A dead/stuck run → `compose up -d` of the installed version + `failed`. Only images change; compose/script changes need `install.ps1`. UI: `features/system/UpdateBanner.tsx`.
- **Schema changes must be additive** through idempotent `utility/schema_upgrade.py` (Alembic is not run at startup); `deploy/update.ps1` backs up, verifies, and rolls back. PowerShell scripts: 5.1-compatible, ASCII only. 
- `backend/.env`: `JWT_SECRET_KEY`, `FERNET_KEY`, `ALGORITHM=HS256`, `ACCESS_TOKEN_EXPIRE_MINUTES=30`, `DATABASE_URL` or `DB_*`/`SQLITE_PATH`, `ENDPOINT_AWS`/`APIKEY_AWS`/`ALERT_*` (template with every option: `backend/.env.example`). No SFTP/mail/admin-user variables: SFTP configs live in the database, email goes through the Lambda, the first admin is created in `/onetime`. 
- JWT secret = `JWT_SECRET_KEY` or legacy `SECRET_KEY`. Fernet = `FERNET_KEY` or legacy `SECRET_KEY`. `SECRET_KEY` deprecated (still read, no longer in the template). Surrounding quotes stripped. Required for JWT + SFTP password encryption. Don’t print secrets. 
- `FERNET_KEY` generate `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`. `JWT_SECRET_KEY` generate `python -c "import secrets; print(secrets.token_urlsafe(32))"`. 
- `DATABASE_URL` always wins. Else `DB_BACKEND=sqlite|mysql|postgres|supabase`; `postgresql`→`postgres`. `DB_HOST` required for server DBs; `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_PORT`, `DB_DRIVER`, `DB_SSLMODE`. Supabase `sslmode=require`. `DB_BACKEND` unset + `DB_HOST`→mysql else sqlite. SQLite `SQLITE_PATH`; example `./bordercrossing.db`; relative to backend cwd; empty `DATABASE_URL` treated unset. `*.env.example` allowed. 
- JWT HS256; `sub` stringified; `get_user_id()` in `backend/deps/auth.py` rejects non-numeric `sub` with 403. `require_admin`. Admin for SFTP config mutations. 

## Encrypted personal data (RFC, license, gafete, unit tag)

- **At rest:** `EncryptedString` columns (Fernet, `utility/encryption.py`) + `*_hash` blind index (`blind_index`, HMAC keyed from `FERNET_KEY`, case-insensitive, unique; filled by `@validates`). **Never filter on the encrypted column**; compare `*_hash`. `schema_upgrade.encrypt_personal_data` runs at startup before SFTP (idempotent; wrong key or duplicates stop startup before changing data). Raw SQL sees ciphertext; older versions need the pre-update backup.
- **In transit:** `utility/field_crypto.py` (PyNaCl) + `Frontend/src/service/fieldCrypto.ts` (tweetnacl), wired in axios interceptors. Schemas use `SensitiveIn`/`SensitiveOut`. Browser sends `X-Client-Key` (per page load); without it values come masked (`****GR8`). Server key: `GET /system/public-key`. Production rejects plaintext input. New sensitive field = schema type + name in `FIELDS` of `fieldCrypto.ts`. 422 responses never include `input`. Mocks are not encrypted.
- `PUT /employees/{id}` admin only (blank password keeps it; type can't change; last admin protected). Gafete required for operators only (1-24). Dates travel as `YYYY-MM-DD` strings, never `Date`.
- **Errors:** form errors show inside the form, list errors above the table (`TableError`); API services must not `throw error.message` (it loses the server message).
- `FRONTEND_URL` (optional): backend 404s opened in a browser redirect there. `render.yaml` rewrite `/* -> /index.html` (Render refresh "Not Found").
- **HTTPS (production):** `Frontend/nginx/40-https.sh` uses HTTPS if `/certs/server.crt` exists, else HTTP. `deploy/enable-https.ps1` + `scripts/make_cert.py` (name-constrained local CA), `docker-compose.https.yml` added by `lib.ps1` when `HTTPS_PORT` is set.

## SFTP & XML

- **SFTP is outbound-only.** `backend/service/sftp_service.py` `SFTPService` opens paramiko SFTP; `upload_file(local_path)` → `sftp.put` to `remote_folder/<basename>`, returns remote path. No incoming SFTP server; no reading/listing/downloading XML; no incoming-XML parsing. Raises `exeption/sftp_exception.SftpConnectionError` (user-readable). 
- **Host key = trust on first test.** `sftp_service.host_key` (`"<type> <base64>"`) saved by `POST /sftp/test/{id}` (admin, "Probar conexión"); later connects `RejectPolicy` against it (mismatch → clear error). No stored key → sends fail "Probar conexión". No `~/.ssh/known_hosts` use. 
- Per-client `SftpService`. **host, username, password all Fernet-encrypted**; `repository/sftp_repository.py` is the ONLY place that encrypts/decrypts (`to_connection(row)` → decrypted `SftpConfigurationRequest` with `.password`). Decrypt failure → `SftpConfigUnreadable` (shipment update still succeeds, sends failed, alert). `utility/schema_upgrade.upgrade_sftp_schema` adds `host_key`/`sftp_send.last_attempt_at`, widens columns, encrypts legacy plain rows (idempotent). Lose `FERNET_KEY` = configs unreadable. `root_folder`, `remote_folder`. 
- **Soft delete reusable:** `DELETE /sftp/delete/{id}` only `is_active=False`; `GET /sftp/connection` returns active else latest inactive (`is_active:false`); `PUT /sftp/update/{id}` / `POST /sftp/create` reactivate it. 
- `XMLService.create_event_file` writes **local** XML; not reads. `XMLServiceFactory` only `ExpeditorsXMLService`; root `<AvisoEventos>`. `SCAC` from `SystemConfigRepository.get_scac()`, required. 
- `ShipmentEventModel` created in-app. On shipment update, `ShipmentDispatchService.dispatch_events(new_events, config_id)` only creates `SftpSend(pending)`; `update_shipment` returns `(shipment, pending_send_ids)` and `routes/shipment.py` schedules `service/sftp_dispatcher.process_sends` as a **BackgroundTask** (request returns immediately). `sftp_sender.send_with_retries`: **4 attempts** in rounds (one connection per round), waits `RETRY_DELAYS=(10,30,60)`s; intermediate failure stays `pending` (`retries`+1, `sftp_log`, `last_attempt_at`), 4th → `failed` + one alert. Result broadcast on `/events/stream` (`{shipment_id,status:SUCCESS|FAILED,message}`). Startup (`main.py` lifespan) resumes leftover `pending`. `POST /sftp/resend`: `failed` or `pending` stuck >10 min, one immediate attempt (`send_once`) with the client's **current active** config. `retries` = failed attempts. No SCAC → failed. 
- `/sftp/sends`, `/sftp/resend`, `/sftp/connection`, `/sftp/create`, `/sftp/update/{config_id}`, `/sftp/delete/{config_id}`. 
- Events `AFS,DPU,EXR,ECC,ILR,CLR,ST1,TSC`. Internal `EventCategory` mapping `pick_up→AFS`, `departure→DPU`, `mex_inspeccion→EXR`, `clear_mex→ECC`, `usa_inspeccion→ILR`, `clear_usa→CLR`, `safety_yard→ST1`, `deliver→TSC`; `delay` internal. `<AvisoEventos ReferenciaExpd TipoOperacion CodigoTransportista ReferenciaTransportista CodigoEvento FechaHoraEvento Comentarios>`. 
- `SCAC_REFERENCIA_EVENTO_YYYYMMDDHHMMSS.xml`. `ExpeditorsXMLService`: `customer_tracking` required len 10 starts `82B`/`92B` suffix digits; `FechaHoraEvento` `YYYY-MM-DDTHH:MM:SS`; event time required; `CodigoEvento`; `CodigoTransportista=SCAC`; `TipoOperacion` `2` northbound / `1` southbound. **No XML for southbound for now** (`XML_OPERATIONS` in `service/xml_factory.py`): no send, error or alert. 
- `backend/api/upload.py` not included in `main.py`; stale/incompatible (`SFTPService()` no config; `upload_file(local, remote)` vs `upload_file(local_path)`); don’t use. `README`/old `AGENTS.md` “incoming SFTP” stale. Optional Docker `sftp` test server `2222:22` + `sftp_data`, not app incoming-XML. 

- **Folders:** `XML_ROOT` (Docker: `/data/xml`) confines `root_folder`; a bare name is resolved inside it (`utility/xml_folder.py`). Save and "Probar conexión" check both folders; `SftpFolderError` = user misconfiguration, shown in Envíos XML, **not alerted**.

## Email notifications

- **Assignment:** `ShipmentService.create_shipment` calls `ShipmentDispatchService.notify_assigment(...)` (misspelled) when client has `ClientServiceType.EMAIL` + active recipients. `NotificationType.NOTIFACTION` = `"notification"`; `PayloadAssginationNotificationEvent`; `dispatch_service` → `EmailNotificationDispatcher.send_assignation`. 
- **Updated status:** `ShipmentService.update_shipment` -> `_dispatch_sftp` then, **only if the update added new events**, `_notify_status` (looks up `ClientServiceType.EMAIL`; also runs when the SFTP config is unreadable); `NotificationType.STATUS`; `PayloadStatusTrailer`/`PayloadStatusConsolidate`; `template_export.html.jinja` for `northbound`, `template_Import.html.jinja` otherwise. 
- `EmailNotificationDispatcher` uses Jinja (`backend/templates`) + `AssignationLambdaClient.send_notice(to, subject, html)`, not `fastapi-mail`; POSTs to `ENDPOINT_AWS`, header `x-api-key=$APIKEY_AWS`, `httpx`, timeout 10. `deps/service.get_shipment_service` injects the Lambda client (`None` without `ENDPOINT_AWS`+`APIKEY_AWS`). **No AWS call** if AWS is not configured, the client's emails are off/empty, or there are no new events. Email failures (payload, template, Lambda) are reported, never fail the shipment. Invalid recipients are skipped. 
- `PUT /client/{id}` `emailService=false` only turns off the client's recipients (`is_active`); never touches `still_active`. 
- `ClientEmailRecipient.is_active`; active `EmailConfigurationRequest.email` list. `backend/service/__init__.py` exports `EmailNotificationDispatcher`; `ShipmentDispatchService` lazy-imports it to avoid the `deps.auth` ↔ `service.email` cycle. 
- **Services do not query directly.** `utility/*_service.py` and `service/*` orchestrate; `repository/*` owns SQLAlchemy queries/commits/refreshes. `ClientRuleRepository` owns reference-rule queries; `DriverRepository` owns driver lookups; `UnitRepository` owns unit/assignment writes; `Sftp_Send_Repository` owns send status commits; `ShipmentRepository.refresh` refreshes shipments. 
- **Test env:** `docker-compose.e2e.yml` (real handler, fake SES/Meta, MailHog, SFTP simulator, MySQL). `NotificationManager` `/events/stream` SSE (`data: <json>`) is separate from email; single uvicorn worker required (in-memory). 

## Server-error alerts

- `service/alerting.py` `report(kind, title, detail, location, ctx)` → `app_error` row (`repository/app_error_repository.py`); same fingerprint within 15 min only bumps `count` (anti-flood); otherwise notifies in a daemon thread through the Lambda: `send_support_email` (channel `support_email` → Lambda env `SUPPORT_EMAIL_TO`, needs `email` contracted, not counted in `max_emails`, subject carries the company from DynamoDB) and `send_whatsapp` (3 params → `SUPPORT_WHATSAPP_TO`, needs `whatsapp`). Destinations live only in the Lambda; the license decides the channels; `not_contracted` is ignored. No `ALERT_EMAILS`/`ALERT_WHATSAPP_ENABLED` anymore. Missing env = no-op. Never raises; channel failures only logged. 
- **Only server errors:** unhandled exceptions (caught in `main.py` `log_requests` middleware, inside CORS → `500 {"detail": "... Código: <id>"}`), `HTTPException` ≥500, SFTP final failure, client-email failure, SFTP decrypt failure. **Never 4xx.** Duplicates are user errors: services validate first (400/409) and `utility/db_errors.duplicate_message` turns any unique-constraint error that slips through into a 409 without alert (other integrity errors still alert). Admin list: `GET /system/errors`. **License blocks are not server errors:** Lambda 403/429 carry `code` (`invalid_key`, `suspended`, `expired`, `not_contracted`, `email_quota`) → `ServiceBlocked` → `service/service_status.record_blocked` (table `service_status`, one row), no alert; `GET /system/service-status` (refreshes via `{action:status}` at most every 15 min; `?refresh=true` admin) feeds `ServiceStatusBanner` (red = blocked, yellow = expires in <= 7 days). Sanitizes SQL parameters; no passwords/tokens/bodies. 
- Lambda `aws/assignation_notifier/` (flat modules; `handler.py` ships as `lambda_function.py` via `aws/tools/package.py`, upload `aws/build/notifier.zip` manually): header `x-api-key` → sha256 → DynamoDB `xborder_tenants` (single table: `COMPANY#<id>/STATE`, `TOKEN#<sha256>/META` holds only `tenant_id`, `UNIQUE#RFC|SCAC|NAME#.../GUARD`). Company inactive/expired → 403 (expiry flips `active=false`); service not contracted → 403; emails counted per send (not per recipient) per UTC `cycle_month` vs `max_emails` (12000) → 429, released if SES fails; `{action:"users", active_users}` → 409 over `max_users` (15); `{action:"status"|"services"}` (installer `deploy/lib.ps1` reads `.services`). Email `{to:[...], subject, html}` (SES); WhatsApp `{channel:"whatsapp", params:[3]}` (Meta; token and `SUPPORT_WHATSAPP_TO` only in the Lambda); support email `{channel:"support_email", subject, html}` → `SUPPORT_EMAIL_TO`. No `TENANTS`/`LAMBDA_API_TOKEN` anymore. 
- Companies: input/output shapes in `aws/tenants/schemas.py` (Pydantic: `RegisterCompany`, `UpdateCompany` extra=forbid, `RenewCompany`, `CompanyOut` = what leaves, never token/hash; `validation_error` → 400 `{error, fields}` in Spanish). The admin Lambda ships Pydantic built for Linux/Python 3.12 by `aws/tools/package.py` (`admin_api/requirements.txt`; keep `LAMBDA_PYTHON`/`LAMBDA_PLATFORM` = template `Runtime`/`Architectures`); the notifier has no dependencies. Backend check: `python -m scripts.check_aws` (status only, sends nothing). `aws/tenants/registry.py` is the only admin logic (returns `(status, body)`, never the token or its hash); used only by `aws/admin_api/handler.py` (Lambda `xborder_admin`, HTTP API + Cognito JWT authorizer, group `admins` re-checked in code, MFA). No CLI with AWS credentials: the owner manages companies with `aws/tools/admin.py` (Cognito SRP login + MFA via `pycognito`, then the admin API; config in gitignored `aws/tools/admin.json` from stack `xborder-admin` outputs). Token is emailed to the company's `onboarding_email` only; renew keeps the token, `rotate` replaces it. `aws/infra/template.yaml` (SAM) = table + Cognito + admin API + `NotifierTablePolicy`. Backend: `EmployeeService` (with `LambdaClientDep`) calls `report_users` after adding a CSR user, before commit; only a Lambda 409 blocks (409 to the user); no AWS / network error = allowed. Test env: `dynamodb` (DynamoDB Local, in memory); `bridge.py` seeds `test-email-key` + `test-full-key`. 

## Shipment domain

- `ShipmentAssign` + `ShipmentEventModel`. `tracking_number`, `customer_tracking`, `cliente`, `origen`, `destination`, `truck`, `assignation`, `type_operation=northbound|southbound`, `service_type=trailer_53ft|consolidated`. `schema/shipment_shcema.py` (misspelled). 
- `POST /shipment/create`, `GET /shipment/` (dashboard: undelivered + delivered today), `GET /shipment/history` (`status=delivered|pending|canceled`, `date_from`/`date_to` by assignment day, `client_id`, `type_operation`, `q` (every word must match some visible field; `icontains` autoescaped), `sort_by` (`HistorySortField` = frontend column keys in `shipmentColumns.ts`) + `sort_dir`, empties last; search/sort run on the whole history before paging; page `/history`, read-only; **Excel export** ("Descargar Excel"): `useHistoryExport` pages through `/shipment/history` (limit 100, max 10,000 rows) with the current filters/search/sort and writes `.xlsx` in the browser via `write-excel-file` (lazy import, `worker:false`, explicit `autoFilter` range); headers = `SHIPMENT_COLUMNS` labels in the UI language (`domain/shipmentExport.ts`); desktop needs `webview.settings["ALLOW_DOWNLOADS"]`; the mock handler reuses `searchShipments`/`sortShipments`), `PUT /shipment/{id}/update`, `PATCH /shipment/{id}/delete` (= cancel: body `{reason}` 5-255 required, sets `is_active=False` + `cancel_reason`/`canceled_at` via `schema_upgrade.upgrade_shipment_schema`; already canceled → 409; canceled shipments can't be updated → 409; UI "Cancelar embarque" in the dashboard edit modal). Current JWT required. **Carta Porte UUID** (`cfdi_uuid`, optional, for the DODA): typed or read from the stamped XML **in the browser** (`features/shipments/domain/cartaPorte.ts`, `TimbreFiscalDigital@UUID`; the file is never uploaded), with non-blocking warnings when `EntradaSalidaMerc` (Entrada=southbound) or `Remolque@Placa` differ from the form; backend normalizes to uppercase, 422 on bad format, 409 if another active shipment has it; sent in the assignment email (`notify_assigment`, CFDI row) at create and re-sent when it's added/changed on update. `POST` duplicate `tracking_number` 409; client reference validation; `customer_tracking` + `tracking_number`. 
- Active `UnitTruck` `state="ACTIVA"` + open `UnitAssignment` operator; `driver`; `unit_number`. `trailer_53ft` creates `Trailer`; `consolidated` + `consolidate_guide`. `ClientReferenceRule`. 

## Gotchas

1. Backend from `backend/`; `.env` `backend/.env`; venv; `pip install -r requirements.txt`; `init_db` needs `bcrypt`; `main.py` auto-creates tables; `init_db` seeds. 
2. `DATABASE_URL` > `DB_BACKEND`; `SQLITE_PATH`; `DB_NAME`; `DB_DRIVER`; empty env unset; `DATABASE_URL=` empty. `get_database_url` alembic `hide_password=False`; startup prints `hide_password=True`. 
3. `npm test` chains; `npm run build` fails if `tsc` fails; `npx vite build` can build despite TS; Vitest has no config (`vitest.setup.mjs` not wired); no stylelint/oxfmt config currently; `stylelint-config-standard-scss` installed but no config. `npm run stylelint` quoted `**/*.css` can fail on Windows/npm-cmd; `npx stylelint **/*.css` checks. 
4. `oxlint` `Frontend/oxlint.config.ts`: `no-console`, `curly`, `eqeqeq`, `no-unused-vars`, `no-alert`, `prefer-template`; `no-console` off `*.story.tsx`. `oxfmt` `*.{ts,tsx,css}`; `format:write` mutates. 
5. `npm run generate:api` needs backend; `VITE_USE_MOCK`; `VITE_API_URL`. 
6. Docker projects: `border_crossin_testing`, `border_crossin_e2e`, production `xborder` (database in `external` volume `<project>_mysql_data`; XML in the bind-mounted `xml` folder, testing `./xml_pruebas`). MySQL pinned (8.4.8). Every `String` column needs a length (MySQL). Frontend nginx proxies the API on the same origin; no `VITE_API_URL` in images. 
7. `npm install` package lock; `packageManager=npm@10.8.2`. `husky`. `.env`, `.venv`, `node_modules`, `dist`, `*.db`, logs, `sftp_data` not source. 

## References

`PROJECT_CONTEXT.md`, `README.md`, `backend/.env.example`, `Frontend/.env.example`, `docker-compose.yml`, `erDiagram.mmd`, `Frontend/oxlint.config.ts`, `Frontend/vitest.setup.mjs`, `Frontend/nginx/`, `backend/alembic.ini`, `backend/main.py`, `backend/model/db_model.py`.
