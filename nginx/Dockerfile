# ==============================
# 1단계: React Build
# ==============================
FROM node:22-alpine AS frontend-build

WORKDIR /frontend

COPY frontend/package*.json ./

RUN npm ci

COPY frontend/ .

RUN npm run build


# ==============================
# 2단계: Nginx
# ==============================
FROM nginx:alpine

RUN rm /etc/nginx/conf.d/default.conf

COPY nginx/nginx.config /etc/nginx/conf.d/default.conf

COPY --from=frontend-build \
    /frontend/dist \
    /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]