# Frontend imajı: React uygulaması statik dosyalara derlenir, Caddy sunar ve /api
# isteklerini backend'e yönlendirir. Build bağlamı repo kökü: docker build -f frontend/Dockerfile .
FROM node:24-alpine AS build
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend ./
# Uygulama shared/ altındaki örnek JSON'u içe aktarıyor.
COPY shared /app/shared
RUN npm run build

FROM caddy:2-alpine
COPY deploy/Caddyfile /etc/caddy/Caddyfile
COPY --from=build /app/frontend/dist /srv
