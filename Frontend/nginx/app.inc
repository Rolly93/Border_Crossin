# Contenido común de HTTP y HTTPS.
root /usr/share/nginx/html;
index index.html;
server_tokens off;

# Se resuelve en cada petición: el backend cambia de IP al actualizarse.
resolver 127.0.0.11 valid=5s ipv6=off;
set $backend http://backend:8000;

# Baseline browser protections
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "SAMEORIGIN" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;

# This CSP only prevents framing; it is not a complete XSS policy.
add_header Content-Security-Policy "frame-ancestors 'self';" always;

gzip on;
gzip_vary on;
gzip_min_length 1024;
gzip_types
    text/plain
    text/css
    application/javascript
    application/json
    application/xml
    image/svg+xml;

# FastAPI routes: must match the backend router prefixes exactly. Frontend
# routes (/clients, /units, /employee, /dashboard...) must not match here.
location ~ ^/(client|sftp|unit|employees|user|system|shipment|health)(/|$) {
    proxy_pass $backend;
    proxy_http_version 1.1;

    # $http_host conserva el puerto; con $host las redirecciones del backend lo perdían.
    proxy_set_header Host $http_host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $remote_addr;
    proxy_set_header X-Forwarded-Proto $scheme;

    proxy_connect_timeout 5s;
    proxy_read_timeout 90s;
    proxy_send_timeout 90s;
}

# Server-sent events (SSE)
location /events/ {
    # Preserves the /events/ prefix in the forwarded URI.
    proxy_pass $backend;
    proxy_http_version 1.1;

    # $http_host conserva el puerto; con $host las redirecciones del backend lo perdían.
    proxy_set_header Host $http_host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $remote_addr;
    proxy_set_header X-Forwarded-Proto $scheme;

    proxy_buffering off;
    proxy_cache off;
    proxy_read_timeout 86400s;
}

# Do not apply this policy to index.html or API responses.
location ~* \.(?:js|css|png|jpg|jpeg|gif|ico|svg|woff2?)$ {
    expires 1y;
    add_header Cache-Control "public, immutable" always;

    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    add_header Content-Security-Policy "frame-ancestors 'self';" always;
}

# React Router fallback
location / {
    try_files $uri $uri/ /index.html;

    # index.html nunca se guarda: tras actualizar, el navegador carga la versión nueva.
    add_header Cache-Control "no-cache" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    add_header Content-Security-Policy "frame-ancestors 'self';" always;
}

# Solo responde si nginx está funcionando (healthcheck, también con HTTPS).
location = /nginx-health {
    access_log off;
    return 200;
}
