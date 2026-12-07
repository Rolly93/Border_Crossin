# AWS: avisos y control de empresas

```
aws/
├── assignation_notifier/   Lambda de avisos (xborder_email_notifier): correo SES + WhatsApp Meta
├── admin_api/handler.py    Lambda de administración (xborder_admin), detrás de Cognito
├── tenants/                Alta y control de empresas: registry.py (lógica), schemas.py, mailer.py
├── infra/                  template.yaml (SAM) y create_table.py (DynamoDB Local)
├── tools/                  admin.py (administrar empresas), package.py (arma los zip), check_lambda.py/.bat
└── email_test/             bridge.py (Lambda simulada) y e2e.py (pruebas en Docker)
```

## Cómo funciona el acceso

Cada empresa tiene un registro en la tabla DynamoDB `xborder_tenants` con su RFC, nombre, SCAC,
correo de alta, servicios (`email`, `whatsapp`), vigencia, límites y una **llave**. La llave se
envía por correo a la empresa al darla de alta; en la tabla solo queda su sha256.

| Regla | Valor por defecto | Qué pasa al pasarse |
|---|---|---|
| RFC, SCAC y nombre únicos | — | 409 al dar de alta |
| Vigencia (`expiration_date`) | 1 mes | 403 "Servicio vencido" y la empresa queda inactiva hasta `renew` |
| Correos por mes (`max_emails`, por envío: 1 correo a 4 personas cuenta 1) | 12,000 | 429; el contador se reinicia el día 1 (UTC) |
| Usuarios activos (`max_users`) | 15 | El backend no deja crear el usuario (409) |

Renovar **no cambia la llave**. `rotate` envía una llave nueva y la anterior deja de servir.

Contrato de la Lambda de avisos (header `x-api-key`):

- Correo: `{"to": [...], "subject": "...", "html": "..."}`
- WhatsApp a soporte: `{"channel": "whatsapp", "params": [3 textos]}` -> `SUPPORT_WHATSAPP_TO`
- Correo a soporte: `{"channel": "support_email", "subject": "...", "html": "..."}` -> `SUPPORT_EMAIL_TO`
  (requiere `email` contratado; no cuenta en el límite mensual). Los destinos de soporte solo
  existen en la Lambda: las instalaciones no los configuran.
- Estado: `{"action": "status"}` (o `"services"`, lo usa el instalador)
- Usuarios: `{"action": "users", "active_users": N}` (lo manda el backend al crear usuarios)

## Administrar empresas

Todo pasa por la API de administración: tu usuario de Cognito (grupo `admins`), contraseña y
código MFA. No hay otra forma de cambiar empresas, ni siquiera con tus credenciales de AWS por CLI.

### Desde tu PC: `aws/tools/admin.py`

```bash
pip install -r aws/requirements.txt
python aws/tools/admin.py setup                  # una vez, después de sam deploy
python aws/tools/admin.py register --rfc ABC010101AB1 --name "Transportes X" --scac ABCD --email it@x.com
python aws/tools/admin.py list
python aws/tools/admin.py renew --rfc ABC010101AB1     # mes siguiente, misma llave
python aws/tools/admin.py revoke --rfc ABC010101AB1    # suspende
python aws/tools/admin.py activate --rfc ABC010101AB1
python aws/tools/admin.py update --rfc ABC010101AB1 --max-users 20
python aws/tools/admin.py rotate --rfc ABC010101AB1    # solo si la llave se filtró (pide confirmar)
python aws/tools/admin.py shell                        # un inicio de sesión, varios comandos
```

Cada comando pide correo, contraseña y código MFA (la contraseña no sale de tu PC: SRP). La
primera vez te pide cambiar la contraseña temporal y activar el MFA en tu app de autenticación.

SES en modo sandbox solo entrega a correos verificados: verifica el correo de la empresa o pide
acceso de producción en SES.

### Desde una app (móvil o de escritorio)

Base: salida `AdminApiUrl` de `sam deploy`. Todas las rutas piden
`Authorization: Bearer <token de Cognito>` de un usuario del grupo `admins`.

| Método | Ruta | Cuerpo |
|---|---|---|
| GET | `/companies` | — |
| POST | `/companies` | `rfc, company_name, scac, onboarding_email` (+ `expiration_date`, `max_users`, `max_emails`, `services`) |
| GET | `/companies/{rfc}` | — |
| PATCH | `/companies/{rfc}` | `max_users`, `max_emails`, `services`, `onboarding_email` |
| POST | `/companies/{rfc}/renew` | `{"months": 1}` |
| POST | `/companies/{rfc}/revoke` · `/activate` · `/rotate-token` | — |

La app inicia sesión con Cognito (Amplify Auth o SRP, client id = salida `AppClientId`) y manda el
access token. El MFA (app de autenticación) es obligatorio.

## Publicar

```bash
python aws/tools/package.py                  # arma aws/build/notifier.zip y aws/build/admin/
cd aws/infra && sam deploy --guided          # stack xborder-admin: tabla, Cognito, API y xborder_admin
```

`sam deploy --guided` pide `SesSenderEmail` y `AdminEmail` (Cognito te envía la contraseña
temporal; al entrar por primera vez configuras el MFA).

Lambda de avisos (`xborder_email_notifier`, se sigue subiendo a mano):

1. Code > Upload from > .zip file > `aws/build/notifier.zip`. Handler: `lambda_function.lambda_handler`.
2. Configuration > Permissions > rol > Add permissions > Attach policies: la política de la salida
   `NotifierTablePolicyArn`. **Quita del rol cualquier otro permiso de DynamoDB** (por ejemplo
   `AmazonDynamoDBFullAccess`): si queda uno amplio, la restricción no sirve. Con esta política la
   Lambda solo lee la empresa y su llave, y solo cambia `active`, `emails_sent`, `cycle_month`,
   `active_users` y `users_reported_at`; no puede crear empresas ni cambiar llaves, límites,
   servicios o vigencia.
3. Variables: quita `TENANTS` y `LAMBDA_API_TOKEN`; deja SES y WhatsApp, y agrega `SUPPORT_EMAIL_TO`
   (tu correo para alertas de errores; varios separados por coma). `DYNAMODB_TABLE` solo si
   la tabla no se llama `xborder_tenants`.
4. Revisa todo con `aws/tools/check_lambda.bat`, y la conexión del backend con
   `python -m scripts.check_aws` (desde `backend/`; solo consulta el estado, no envía nada).

## Pruebas locales

`docker compose -f docker-compose.e2e.yml up -d --build --wait` levanta DynamoDB Local; la
Lambda simulada crea la tabla y dos empresas (`test-email-key` solo correo, `test-full-key`
correo y WhatsApp). `run --rm e2e` prueba altas, repetidos, cuotas, vigencia, llaves, la API de
administración y el límite de usuarios del backend.
