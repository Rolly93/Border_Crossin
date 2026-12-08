#!/bin/sh
# Elige HTTP o HTTPS al arrancar, según exista el certificado.
set -e
target=/etc/nginx/conf.d/default.conf
if [ -s /certs/server.crt ] && [ -s /certs/server.key ]; then
    port=""
    case "${HTTPS_PORT:-443}" in
        443) ;;
        *[!0-9]*) echo "HTTPS_PORT no es valido" >&2; exit 1 ;;
        *) port=":$HTTPS_PORT" ;;
    esac
    sed "s/__PORT__/$port/" /etc/nginx/xborder/https.conf > "$target"
    echo "XBorder: HTTPS"
else
    cp /etc/nginx/xborder/http.conf "$target"
    echo "XBorder: HTTP (sin certificado)"
fi
