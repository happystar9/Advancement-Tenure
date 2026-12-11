FROM node:22-alpine AS deps

WORKDIR /app

COPY package.json pnpm-lock.yaml ./
RUN corepack enable && corepack prepare pnpm@9.15.9 --activate && pnpm install --frozen-lockfile

FROM deps AS development

COPY . .

EXPOSE 80

CMD ["sh", "-c", "pnpm install --frozen-lockfile && exec pnpm dev --host ${FRONTEND_HOST} --port ${FRONTEND_PORT}"]

FROM deps AS build

COPY . .
RUN pnpm build

# No WORKDIR here: one on a directory the base image already has adds an empty
# layer, which breaks syft's registry source when the image is SBOM-scanned.
FROM nginx:alpine AS production

COPY default.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
