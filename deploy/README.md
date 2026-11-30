# Instalar XBorder en el servidor de una empresa

Requisitos: Windows 10/11, Docker Desktop, 8 GB de memoria, 20 GB libres.

## Preparar el equipo

1. Instala Docker Desktop y activa *Start Docker Desktop when you sign in*. Docker Desktop es gratis
   solo para empresas con menos de 250 empleados **y** menos de 10 millones de dólares de ingresos al año.
2. Docker Desktop arranca al iniciar sesión en Windows: configura el inicio de sesión automático para
   que el sistema vuelva solo después de un apagón, y desactiva la suspensión del equipo.
3. En el módem, reserva una **IP fija** para este equipo.
4. En Windows, marca la red Wi-Fi como **Privada**. Los invitados deben usar otra red: la conexión es
   HTTP y alguien dentro de la misma red podría capturar contraseñas.

## Instalar

Descomprime el zip y, en PowerShell **como administrador**:

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1
```

1. Pide primero la **llave de AWS**. Presiona **Enter** si la empresa no contrató correos ni WhatsApp.
2. Pide el usuario y token de solo lectura del registro (solo la primera vez).
3. Al terminar abre `/onetime`: crea **en ese momento** el primer administrador.
4. Guarda una copia de `C:\XBorder\.env.production` **fuera del equipo**. Contiene las llaves: sin ella
   no se pueden leer las configuraciones SFTP, ni siquiera con un respaldo.

En SFTP, usa como carpeta local una dentro de `/data/xml` (por ejemplo `/data/xml/expeditors`).

## Tareas comunes (en `C:\XBorder`)

| Tarea | Comando |
|---|---|
| Actualizar a la versión más nueva | `powershell -ExecutionPolicy Bypass -File update.ps1` |
| Agregar o cambiar la llave de AWS | `powershell -ExecutionPolicy Bypass -File configure-aws.ps1` |
| Quitar AWS | `powershell -ExecutionPolicy Bypass -File configure-aws.ps1 -Remove` |
| Respaldar ahora | `powershell -ExecutionPolicy Bypass -File backup.ps1` |
| Restaurar un respaldo | `powershell -ExecutionPolicy Bypass -File restore.ps1 -File backups\archivo.sql.gz` |

Una actualización respalda y comprueba los datos antes de cambiar nada. Si la versión nueva no arranca,
regresa sola a la anterior con todos los datos. También puedes ejecutar `install.ps1` de un zip nuevo.

Hay un respaldo diario a las 13:00 en `C:\XBorder\backups` (últimos 30). Cópialos a otro disco: si el
equipo se daña, los que estén dentro se pierden con él.

**Nunca** borres el volumen `xborder_mysql_data` de Docker ni uses *Clean / Purge data* o *Factory
reset* en Docker Desktop: ahí están los datos.
