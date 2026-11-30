FROM node:22-alpine AS builder

WORKDIR /app

COPY package*.json ./
# Sin scripts: "prepare" instala husky, que no aplica en la imagen.
# legacy-peer-deps: openapi-typescript (solo desarrollo) aún pide TypeScript 5.
RUN npm ci --ignore-scripts --legacy-peer-deps

COPY . .
# Sin VITE_API_URL: la API se llama en el mismo origen (nginx la reenvía).
RUN npm run build

FROM nginx:1.28-alpine

ARG APP_VERSION=dev
LABEL org.opencontainers.image.version=$APP_VERSION

COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

HEALTHCHECK --interval=5s --timeout=3s --start-period=10s --retries=6 \
    CMD wget -q -O /dev/null http://127.0.0.1/ || exit 1

CMD ["nginx", "-g", "daemon off;"]
