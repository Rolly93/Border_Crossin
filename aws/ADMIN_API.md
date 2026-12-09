# XBorder admin API: contract for a client app

Written for whoever builds the company-management app (React Native or Flutter, phone + desktop) in a separate repository. It replaces `aws/tools/admin.py` (CLI) with a UI. Everything below is what the deployed AWS stack already does; the app only calls it.

## What the service does

XBorder installations (desktop exe or Docker server) authenticate against AWS with a **company key** (`x-api-key`). The owner manages those companies: register, renew, suspend, change limits, rotate keys. The app is the owner's tool for that. It never sees or handles company keys: they are emailed to the company.

| Piece | Where | Notes |
|---|---|---|
| DynamoDB table `xborder_tenants` | `aws/infra/template.yaml` | Single table: `COMPANY#<id>/STATE`, `TOKEN#<sha256>/META` (only `tenant_id`), `UNIQUE#RFC\|SCAC\|NAME#.../GUARD` |
| Notifier Lambda `xborder_email_notifier` | `aws/assignation_notifier/` | Used by installations (emails via SES, WhatsApp via Meta, support alerts, license status). **Not for the app.** |
| Admin Lambda `xborder_admin` + HTTP API | `aws/admin_api/handler.py` → logic in `aws/tenants/registry.py`, shapes in `aws/tenants/schemas.py` | **The app talks only to this.** |
| Cognito user pool + app client | `aws/infra/template.yaml` | Admin login. Self sign-up off, MFA (TOTP) **required**, group `admins`. |

SAM stack `xborder-admin`, region `us-east-1`, runtime python3.12 x86_64. Stack outputs the app needs: `AdminApiUrl`, `UserPoolId`, `AppClientId` (read them with `aws cloudformation describe-stacks --stack-name xborder-admin` or the console; they are config, not secrets, but keep them out of public repos).

## Login (Cognito)

- App client: **no client secret**, flows `ALLOW_USER_SRP_AUTH` + `ALLOW_REFRESH_TOKEN_AUTH`. Use SRP (Amplify Auth in React Native; `amazon_cognito_identity_dart_2` or Amplify in Flutter).
- Challenges to handle, in the order they can appear:
  - `NEW_PASSWORD_REQUIRED`: first login of an admin created by the stack.
  - `MFA_SETUP`: `AssociateSoftwareToken` → show the secret as a QR (`otpauth://totp/XBorder:<email>?secret=<code>&issuer=XBorder`) → `VerifySoftwareToken` with the 6-digit code.
  - `SOFTWARE_TOKEN_MFA`: ask for the 6-digit code.
  - `SELECT_MFA_TYPE`: answer `SOFTWARE_TOKEN_MFA`.
- Send the **access token** as `Authorization: Bearer <AccessToken>`. Access/ID tokens last 60 min, refresh token 7 days. Store the refresh token in secure storage (Keychain / Keystore / Windows Credential Locker), never in plain files.
- The API Gateway JWT authorizer returns **401** without a valid token. The Lambda returns **403** `{"error": "Solo administradores"}` if the user is not in group `admins`.

## Endpoints

Base URL = `AdminApiUrl`. JSON in and out. Throttling: 10 req/s, burst 20. **No CORS is configured**: fine for native apps; a web build would need `CorsConfiguration` added to `AdminApi` in the template.

| Method | Path | Body | Success |
|---|---|---|---|
| GET | `/companies` | | 200 `{"companies": [CompanyOut, ...]}` sorted by name |
| POST | `/companies` | `RegisterCompany` | 201 `{"status":"registered", tenant_id, rfc, services, max_users, max_emails, expiration_date, token_sent_to}` |
| GET | `/companies/{rfc}` | | 200 `CompanyOut` |
| PATCH | `/companies/{rfc}` | `UpdateCompany` (at least one field) | 200 `CompanyOut` |
| POST | `/companies/{rfc}/renew` | `{"months": 1..24}` (default 1) | 200; extends expiry and reactivates |
| POST | `/companies/{rfc}/revoke` | `{}` | 200; `active=false` (installations get `suspended`) |
| POST | `/companies/{rfc}/activate` | `{}` | 200; 409 if already expired (use renew) |
| POST | `/companies/{rfc}/rotate-token` | `{}` | 200 `{"status":"rotated","token_sent_to": email}`; old key stops working at once |

### Shapes (`aws/tenants/schemas.py` is the source of truth)

- **RegisterCompany** (unknown fields → 400):
  - `rfc`: 12-13 chars, uppercased.
  - `company_name`: 2-200 chars.
  - `scac`: 2-4 letters.
  - `onboarding_email`: where the key is emailed.
  - `services`: `["email","whatsapp"]` subset, default both.
  - `max_users`: 1-1000, default 15.
  - `max_emails`: 1-1,000,000 per UTC month, default 12000.
  - `expiration_date`: optional, `YYYY-MM-DD` or Unix timestamp, must be future; default one month.
- **UpdateCompany:** any of `services`, `max_users`, `max_emails`, `onboarding_email`. RFC, SCAC and name never change.
- **CompanyOut** (what to display):
  - Identity and contact: `tenant_id`, `rfc`, `company_name`, `scac`, `onboarding_email`, `services`.
  - Status: `active`, `expiration_date` (Unix s), `expired`.
  - Usage: `max_users`, `active_users`, `max_emails`, `emails_sent`, `cycle_month` (`YYYY-MM`).
  - Timestamps: `users_reported_at`, `created_at`, `updated_at` (Unix s).
  - Audit: `updated_by` (admin email).
  - Never includes the key or its hash.

### Errors

Body is always `{"error": "<Spanish message, show it as is>", "fields": [...]?}`.

| Status | Meaning |
|---|---|
| 400 | Validation error. `fields` lists the bad inputs; highlight them in the form. |
| 401 | No or expired token. Refresh it; if refresh fails, log in again. |
| 403 | Not in the `admins` group. |
| 404 | No company with that RFC, or unknown route. |
| 409 | One of: RFC, SCAC or name already taken (`fields` says which); company already expired on `activate`; key changed concurrently on `rotate-token` (retry). |
| 502 | Saved, but the email with the key failed. Includes `detail` and, on register, `tenant_id`. Offer "rotate-token" to resend. |

## Ideas for the app screens

- **Company list:** status badge (active / suspended / expired / expires in <= 7 days), users `active_users/max_users`, emails `emails_sent/max_emails`.
- **Detail:** actions renew (months picker), suspend/activate, rotate key (confirm: the installation stops sending until the new key is pasted), edit limits and services.
- **New company form:** validates the same rules client-side and still shows the server's 400 `fields`.
- **"Upload data manually":** creating or editing companies through these endpoints. There is no bulk-import endpoint yet; add one in `registry.py` + `handler.py` if needed.

## Changing the backend

Logic: `aws/tenants/registry.py` (returns `(status, body)`). Package: `python aws/tools/package.py` → upload `aws/build/admin.zip` to `xborder_admin`. Pydantic is built for Linux / Python 3.12 (`LAMBDA_PYTHON` / `LAMBDA_PLATFORM` in `package.py` must match the template's `Runtime` / `Architectures`). Infra changes: `sam deploy` on `aws/infra/template.yaml`.
