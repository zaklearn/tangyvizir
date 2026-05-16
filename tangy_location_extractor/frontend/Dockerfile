# Build context must be the module root (tangy_location_extractor/) so nginx/ is available.
# Stage 1 : Build Angular
FROM node:20-alpine AS builder
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ .
RUN npm run build

# Stage 2 : Serve via Nginx
FROM nginx:alpine
COPY --from=builder /app/dist/tangy-location-extractor /usr/share/nginx/html/tangy-location-extractor
COPY nginx/nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
