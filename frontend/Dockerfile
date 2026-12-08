FROM node:22-alpine@sha256:4e5e4d771c83a7427bf92fa7706b43a3bb0e0374ff2583319a4af2e46e05e694 AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN apk upgrade --no-cache \
    && npm install --global npm@12.2.3 --ignore-scripts --no-audit --no-fund
# npm 12.2.3 bundles tar 7.5.22 and declares compatibility with tar 7.
RUN npm install --prefix /tmp/npm-tar --install-strategy=nested --no-save --ignore-scripts --no-audit --no-fund tar@7.5.24 \
    && npm_modules="$(npm root --global)/npm/node_modules" \
    && rm -rf "$npm_modules/tar" \
    && mv /tmp/npm-tar/node_modules/tar "$npm_modules/tar" \
    && rm -rf /tmp/npm-tar
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY index.html tsconfig.json vite.config.ts ./
COPY src/ src/
RUN npm run build
FROM nginx:1.30-alpine@sha256:8eb04fe3b385090e9aa02961f77398ad09b6bf33ab07f6669a5bb7acce22c0d3
RUN apk upgrade --no-cache
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
