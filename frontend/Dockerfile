# syntax=docker/dockerfile:1

# ---------- Estágio 1: build de produção do Angular ----------
FROM node:22-alpine AS build
WORKDIR /app
COPY package*.json ./
# "npm ci" usa o package-lock.json (instalação reproduzível); sem lock, cai para "npm install".
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi
COPY . .
# A API é chamada pelo navegador, então a URL é gravada no build (padrão: http://localhost:8000).
ARG API_URL=http://localhost:8000
RUN sed -i "s|http://localhost:8000|${API_URL}|" src/environments/environment.ts \
 && npm run build

# ---------- Estágio 2: Nginx (sem root) servindo os arquivos estáticos ----------
FROM nginxinc/nginx-unprivileged:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist/kogui-frontend/browser /usr/share/nginx/html
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
  CMD wget -q --spider http://127.0.0.1:8080/ || exit 1
