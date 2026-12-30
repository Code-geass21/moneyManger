FROM node:20-alpine AS frontend-builder
WORKDIR /build
COPY frontend/package.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

FROM nginx:1.27-alpine
COPY nginx/nginx.conf.template /etc/nginx/templates/default.conf.template
COPY --from=frontend-builder /build/dist /usr/share/nginx/html
EXPOSE 80
