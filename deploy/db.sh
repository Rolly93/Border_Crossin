#!/bin/bash
# Se ejecuta DENTRO del contenedor de MySQL (lo copia lib.ps1). Uso: db.sh backup|restore
set -euo pipefail
export MYSQL_PWD="$MYSQL_ROOT_PASSWORD"
DB="$MYSQL_DATABASE"
BACKUP=/tmp/xb-backup.sql.gz
RESTORE=/tmp/xb-restore.sql.gz
sql() { mysql -uroot -N -B "$@"; }

# Completo = comprimido sano, con la marca final de mysqldump y al menos una tabla.
verify() {
    gzip -t "$1"
    zcat "$1" | tail -n 1 | grep -q '^-- Dump completed'
    zcat "$1" | grep -c '^CREATE TABLE'
}

case "${1:-}" in
backup)
    rm -f "$BACKUP"
    mysqldump -uroot --single-transaction --routines --triggers --no-tablespaces --set-gtid-purged=OFF "$DB" | gzip > "$BACKUP"
    saved=$(verify "$BACKUP")
    tables=$(sql -e "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='$DB' AND table_type='BASE TABLE'")
    [ "$saved" = "$tables" ] || { echo "Respaldo incompleto: $saved de $tables tablas" >&2; exit 1; }
    echo "$saved"
    ;;
restore)
    verify "$RESTORE" > /dev/null
    # Primero en una base temporal: si el archivo no sirve, los datos actuales no se tocan.
    sql -e "DROP DATABASE IF EXISTS xb_restore_check; CREATE DATABASE xb_restore_check CHARACTER SET utf8mb4"
    zcat "$RESTORE" | mysql -uroot xb_restore_check
    sql -e "DROP DATABASE xb_restore_check"
    sql -e "DROP DATABASE IF EXISTS \`$DB\`; CREATE DATABASE \`$DB\` CHARACTER SET utf8mb4"
    zcat "$RESTORE" | mysql -uroot "$DB"
    rm -f "$RESTORE"
    ;;
*)
    echo "Uso: db.sh backup|restore" >&2
    exit 2
    ;;
esac
