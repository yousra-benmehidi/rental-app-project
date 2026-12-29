# Etape 1 : construire le site (fichiers statiques)
FROM node:22-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# Etape 2 : servir les fichiers avec nginx (sans droits root, port 8080)
FROM nginxinc/nginx-unprivileged:mainline-alpine
# Mise a jour des paquets du systeme (failles Trivy), puis retour a l'utilisateur non-root
USER root
RUN apk upgrade --no-cache
USER 101
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 8080
