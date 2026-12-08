# Instalar XBorder en el servidor de una empresa

Requisitos: Windows 10/11, Docker Desktop, 8 GB de memoria, 20 GB libres.

## Preparar el equipo

1. Instala Docker Desktop y activa *Start Docker Desktop when you sign in*. Docker Desktop es gratis
   solo para empresas con menos de 250 empleados **y** menos de 10 millones de dólares de ingresos al año.
2. Docker Desktop arranca al iniciar sesión en Windows: configura el inicio de sesión automático para
   que el sistema vuelva solo después de un apagón, y desactiva la suspensión del equipo.
3. En el módem, reserva una **IP fija** para este equipo.
4. En Windows, marca la red Wi-Fi como **Privada**. Los invitados deben usar otra red.

## Instalar

Descomprime el zip y, en PowerShell **como administrador**:

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1
```

1. Pide primero la **llave de AWS**. Presiona **Enter** si la empresa no contrató correos ni WhatsApp.
2. Pide el usuario y token de solo lectura del registro (solo la primera vez).
3. Al terminar abre `/onetime`: crea **en ese momento** el primer administrador.
4. Guarda una copia de `C:\XBorder\.env.production` **fuera del equipo**. Contiene las llaves: sin ella
   no se pueden leer las configuraciones SFTP ni los RFC, licencias, gafetes y tags, ni siquiera con
   un respaldo.

En SFTP, como carpeta local escribe solo un nombre (por ejemplo `expeditors`). Los XML quedan en
`C:\XBorder\xml\expeditors`. Puedes borrar los antiguos: si hay que reenviar uno, el sistema lo vuelve a
crear con los datos del embarque.

## HTTPS en los demás equipos

El instalador activa HTTPS con un certificado propio de la empresa. El servidor ya confía en él; en cada
computadora o teléfono se instala **una sola vez** (mientras no se haga, el navegador muestra una
advertencia). Solo sirve para este servidor y direcciones de red privada.

Estando en la red de la empresa, abre `http://IP-DEL-SERVIDOR/ca.crt` y:

| Equipo | Pasos |
|---|---|
| Windows | Abre el archivo → *Instalar certificado* → *Equipo local* → *Colocar todos los certificados en el siguiente almacén* → *Entidades de certificación raíz de confianza* |
| Android | Ajustes → busca *Certificado de CA* → *Instalar de todos modos* → elige `ca.crt` |
| iPhone/iPad | Permite la descarga → Ajustes → *Perfil descargado* → *Instalar*. Después: General → Información → *Configuración de confianza de certificados* → actívalo |
| Mac | Abre el archivo → Llavero *Sistema* → doble clic en *XBorder...* → Confiar → *Siempre* |

- Firefox en Windows: si muestra advertencia, en `about:config` activa `security.enterprise_roots.enabled`.
- Entra con `https://IP-DEL-SERVIDOR`. Si cambia la IP, ejecuta `enable-https.ps1`; los equipos no tienen
  que volver a instalar nada. Si cambia el **nombre** del servidor, sí.
- Instalaciones anteriores: actualiza con `install.ps1` del zip nuevo y luego ejecuta `enable-https.ps1`.
- `C:\XBorder\ca` tiene la llave de la autoridad: no la copies ni la compartas.

## Tareas comunes (en `C:\XBorder`)

| Tarea | Comando |
|---|---|
| Actualizar a la versión más nueva | `powershell -ExecutionPolicy Bypass -File update.ps1` |
| Agregar o cambiar la llave de AWS | `powershell -ExecutionPolicy Bypass -File configure-aws.ps1` |
| Quitar AWS | `powershell -ExecutionPolicy Bypass -File configure-aws.ps1 -Remove` |
| Activar HTTPS o renovarlo (cambió la IP) | `powershell -ExecutionPolicy Bypass -File enable-https.ps1` |
| Respaldar ahora | `powershell -ExecutionPolicy Bypass -File backup.ps1` |
| Restaurar un respaldo | `powershell -ExecutionPolicy Bypass -File restore.ps1 -File backups\archivo.sql.gz` |

Una actualización respalda y comprueba los datos antes de cambiar nada. Si la versión nueva no arranca,
regresa sola a la anterior con todos los datos. También puedes ejecutar `install.ps1` de un zip nuevo.

### Actualizaciones desde la aplicación

La tarea programada **XBorder actualizaciones** (`update-agent.ps1`, cada 5 minutos) busca una versión
nueva cada 6 horas. Cuando hay una, el administrador ve un aviso en la aplicación y elige **Actualizar
ahora**, **Programar** (fecha y hora, hasta 30 días) o **Más tarde**. Al confirmar, el servidor la
instala solo con `update.ps1` (respaldo, comprobación y regreso automático si falla). Todos los usuarios
ven la hora programada y el resultado. El registro queda en `C:\XBorder\updates\last-update.log`.

- El equipo debe estar encendido y con la sesión de Windows iniciada (Docker Desktop corre ahí).
- Si la actualización se interrumpe (apagón, reinicio), el agente vuelve a levantar la versión que estaba
  instalada y lo informa en la aplicación.
- Desde la aplicación solo cambian las imágenes. Si una versión trae cambios en los scripts o en
  `docker-compose`, hay que instalar su zip con `install.ps1`.

Hay un respaldo diario a las 13:00 en `C:\XBorder\backups` (últimos 30). Cópialos a otro disco: si el
equipo se daña, los que estén dentro se pierden con él.

**Nunca** borres el volumen `xborder_mysql_data` de Docker ni uses *Clean / Purge data* o *Factory
reset* en Docker Desktop: ahí están los datos.

## XBorder Desktop (un solo .exe, sin Docker)

Para empresas pequeñas (hasta ~15 usuarios en la misma red). Todo va en `XBorder.exe`: el sistema,
la base de datos (SQLite) y su propia ventana.

1. Copia `XBorder-x.y.z.exe` a una carpeta fija del equipo que hará de servidor (por ejemplo
   `C:\XBorder Desktop\XBorder.exe`) y ábrelo. La primera vez Windows pide permiso de administrador
   para que los demás equipos puedan conectarse (solo redes **privadas**).
2. Crea el primer administrador en la pantalla de alta inicial.
3. **Otros equipos y celulares** de la misma red: botón **Conectar otro equipo** (arriba a la derecha)
   o el ícono junto al reloj. Muestra la dirección (`http://192.168.x.x:8765`) y un código QR.
   Reserva la IP del equipo en el router para que no cambie; también funciona `http://NOMBRE-PC:8765`.
4. **Llave de AWS** (correos y alertas): ícono junto al reloj → *Llave de AWS...*

- Cerrar la ventana **no** apaga el sistema: sigue en el ícono junto al reloj para los demás.
  *Salir* lo detiene para todos. El equipo debe quedar encendido (sin suspender).
- Si la red de Windows está como **Pública**, los demás no podrán conectarse: cámbiala a Privada.
- **Datos** en `C:\ProgramData\XBorder Desktop` (base, llaves `settings.env`, XML, respaldos).
  Reemplazar o actualizar el .exe no los toca. **Nunca** borres esa carpeta ni `settings.env`:
  sin la llave los datos cifrados no se pueden leer. Copia `backups\` y `settings.env` a otro disco.
- **Respaldo diario** automático en `backups\` (últimos 30) y uno antes de cada actualización.
- **Actualizaciones:** igual que en Docker (aviso al administrador: ahora, programar o más tarde).
  Se descarga el .exe nuevo del release publicado, se comprueba, se respalda la base y se cambia
  el programa. Si la versión nueva no arranca, regresa sola a la anterior con los datos de antes;
  el anterior queda como `XBorder.old.exe`.
- Windows SmartScreen o el antivirus pueden avisar la primera vez (el .exe no está firmado):
  *Más información → Ejecutar de todas formas*.

Construirlo (en tu equipo): `powershell -ExecutionPolicy Bypass -File deploy\build-desktop.ps1 -Version 1.0.0`
→ `deploy\dist\XBorder-1.0.0.exe` + `latest.json`. Con GitHub Actions lo hace `release.yml` al subir la
etiqueta; **publica** el release (no borrador) para que los equipos instalados lo vean.
