# AGENTS.md — Border_Crossin

## Layout

- Monorepo: `backend/` FastAPI + `Frontend/` React/TypeScript/Vite + `aws/` Lambda (`aws/assignation_notifier/handler.py`, boto3 SES email sender). No root JS workspace.
- Backend layered `routes/` → `service/` / `utility/` → `repository/` → `model/`; `deps/auth.py`; `schema/`. Run backend from `backend/`; imports are `from database import engine`, `from config.config import Env`. `main.py` `Base.metadata.create_all` + `upgrade_unit_schema`.
- Frontend feature-based `Frontend/src/features/` + `pages/` + `components/`; package `mantine-vite-template`; React 19, TS 6, Vite 8, Mantine. `Frontend/src/mocks/` + `VITE_USE_MOCK=true`; `Frontend/src/types/api.d.ts` generated.
- SQLAlchemy DB. No `.github/workflows`; no repo-local OpenCode config. This `AGENTS.md` + `PROJECT_CONTEXT.md` are repo instructions/context; `README.md` XML schema; `erDiagram.mmd` ER.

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
- `alembic` (`alembic.ini`, `migrations/`); `get_database_url()` for alembic. No backend test suite in repo.

Frontend from `Frontend/`:

- `npm run dev`, `npm run preview`
- `npm run typecheck` (`tsc --noEmit`)
- `npm run lint` = `oxlint .` + `stylelint '**/*.css' --cache`; `npm run oxlint`, `npm run stylelint`
- `npm run format:test`, `npm run format:write`
- `npm run vitest`, `npm run vitest:watch`; **no test files currently**; single test `npx vitest run src/path/file.test.ts`; Vitest `jsdom`, `vitest.setup.mjs`, MSW
- `npm run build` = `tsc && vite build`; `npx vite build` skips typecheck
- `npm test` = `typecheck && format:test && lint && vitest && build`; no CI to enforce; currently not guaranteed green
- `npm run generate:api` (backend `:8000/openapi.json` → `src/types/api.d.ts`)
- `npm run storybook`, `npm run storybook:build`

## Environment / security

- **`ENVIRONMENT`** (`backend/config/environment.py`, checked before the DB connection): `development` (default, no restrictions), `testing` (only `fake-lambda` and SFTP host `sftp`), `production` (refuses weak/test keys, SQLite, `CORS_ORIGINS=*`, non-https or simulator `ENDPOINT_AWS`; no `/docs`). `/health` returns `environment` + `version`; `EnvironmentBanner` shows PRUEBAS. `LOGIN_RATE_LIMIT` (default `10/minute`). 
- **Schema changes must be additive** through idempotent `utility/schema_upgrade.py` (Alembic is not run at startup); `deploy/update.ps1` backs up, verifies, and rolls back. PowerShell scripts: 5.1-compatible, ASCII only. 
- `backend/.env`: `JWT_SECRET_KEY`, `FERNET_KEY`, `ALGORITHM=HS256`, `ACCESS_TOKEN_EXPIRE_MINUTES=30`, `DATABASE_URL`, `DB_*`, SFTP/mail, `SQLITE_PATH`. `backend/.env.example`. 
- JWT secret = `JWT_SECRET_KEY` or legacy `SECRET_KEY`. Fernet = `FERNET_KEY` or legacy `SECRET_KEY`. `SECRET_KEY` deprecated. Surrounding quotes stripped. Required for JWT + SFTP password encryption. Don’t print secrets. 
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

- `service/alerting.py` `report(kind, title, detail, location, ctx)` → `app_error` row (`repository/app_error_repository.py`); same fingerprint within 15 min only bumps `count` (anti-flood); otherwise notifies in a daemon thread: email via `AssignationLambdaClient.send_notice` to `ALERT_EMAILS`, WhatsApp via `AssignationLambdaClient.send_whatsapp` (3 params) if `ALERT_WHATSAPP_ENABLED=true`. Missing env = no-op. Never raises; channel failures only logged. 
- **Only server errors:** unhandled exceptions (caught in `main.py` `log_requests` middleware, inside CORS → `500 {"detail": "... Código: <id>"}`), `HTTPException` ≥500, SFTP final failure, client-email failure, SFTP decrypt failure. **Never 4xx.** Duplicates are user errors: services validate first (400/409) and `utility/db_errors.duplicate_message` turns any unique-constraint error that slips through into a 409 without alert (other integrity errors still alert). Admin list: `GET /system/errors`. Sanitizes SQL parameters; no passwords/tokens/bodies. 
- Lambda `aws/assignation_notifier/handler.py`: header `x-api-key`; per-company keys in `TENANTS` (`key_sha256` + `services`; create with `python aws/create_tenant_key.py <company> email whatsapp`), legacy `LAMBDA_API_TOKEN` = all services. Email `{to:[...], subject, html}` (SES); WhatsApp `{channel:"whatsapp", params:[3]}` (Meta; token and recipient `SUPPORT_WHATSAPP_TO` live only in the Lambda). Service not contracted -> 403. Env vars max 4 KB total. Redeploy manually. 

## Shipment domain

- `ShipmentAssign` + `ShipmentEventModel`. `tracking_number`, `customer_tracking`, `cliente`, `origen`, `destination`, `truck`, `assignation`, `type_operation=northbound|southbound`, `service_type=trailer_53ft|consolidated`. `schema/shipment_shcema.py` (misspelled). 
- `POST /shipment/create`, `GET /shipment/`, `PUT /shipment/{id}/update`, `PATCH /shipment/{id}/delete`. Current JWT required. `POST` duplicate `tracking_number` 409; client reference validation; `customer_tracking` + `tracking_number`. 
- Active `UnitTruck` `state="ACTIVA"` + open `UnitAssignment` operator; `driver`; `unit_number`. `trailer_53ft` creates `Trailer`; `consolidated` + `consolidate_guide`. `ClientReferenceRule`. 

## Gotchas

1. Backend from `backend/`; `.env` `backend/.env`; venv; `pip install -r requirements.txt`; `init_db` needs `bcrypt`; `main.py` auto-creates tables; `init_db` seeds. 
2. `DATABASE_URL` > `DB_BACKEND`; `SQLITE_PATH`; `DB_NAME`; `DB_DRIVER`; empty env unset; `DATABASE_URL=` empty. `get_database_url` alembic `hide_password=False`; startup prints `hide_password=True`. 
3. `npm test` chains; `npm run build` fails if `tsc` fails; `npx vite build` can build despite TS; no Vitest tests → Vitest exits 1; no stylelint/oxfmt config currently; `stylelint-config-standard-scss` installed but no config. `npm run stylelint` quoted `**/*.css` can fail on Windows/npm-cmd; `npx stylelint **/*.css` checks. 
4. `oxlint` `Frontend/oxlint.config.ts`: `no-console`, `curly`, `eqeqeq`, `no-unused-vars`, `no-alert`, `prefer-template`; `no-console` off `*.story.tsx`. `oxfmt` `*.{ts,tsx,css}`; `format:write` mutates. 
5. `npm run generate:api` needs backend; `VITE_USE_MOCK`; `VITE_API_URL`. 
6. Docker projects: `border_crossin_testing`, `border_crossin_e2e`, production `xborder` (database in `external` volume `<project>_mysql_data`; XML in the bind-mounted `xml` folder, testing `./xml_pruebas`). MySQL pinned (8.4.8). Every `String` column needs a length (MySQL). Frontend nginx proxies the API on the same origin; no `VITE_API_URL` in images. 
7. `npm install` package lock; `packageManager=npm@10.8.2`. `husky`. `.env`, `.venv`, `node_modules`, `dist`, `*.db`, logs, `sftp_data` not source. 

## References

`PROJECT_CONTEXT.md`, `README.md`, `backend/.env.example`, `Frontend/.env.example`, `docker-compose.yml`, `erDiagram.mmd`, `Frontend/oxlint.config.ts`, `Frontend/vitest.setup.mjs`, `Frontend/nginx/`, `backend/alembic.ini`, `backend/main.py`, `backend/model/db_model.py`.
