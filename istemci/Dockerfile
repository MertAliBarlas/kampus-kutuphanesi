# 1. aşama: TypeScript denetimi ve derleme
FROM node:24-slim AS derleme
WORKDIR /uygulama
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
# İstemci ve API aynı adresten sunulur; istekler /api altına gider.
ENV VITE_API_URL=/api
RUN npm run build

# 2. aşama: yalnız derlenmiş dosyalar ve nginx
FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=derleme /uygulama/dist /usr/share/nginx/html
EXPOSE 80
