# --- Stage 1: build статики Vite ---
FROM node:20-alpine AS builder

WORKDIR /app

# Адрес API подставляется в билд статики, поскольку Vite инлайнит env-переменные.
ARG VITE_API_BASE=http://localhost:8021
ENV VITE_API_BASE=${VITE_API_BASE}

COPY package.json package-lock.json* ./
RUN npm ci || npm install

COPY . .
RUN npm run build

# --- Stage 2: раздача статики через nginx ---
FROM nginx:1.27-alpine

COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
