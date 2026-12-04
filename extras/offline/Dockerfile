FROM python:3.13-alpine AS build
WORKDIR /site
COPY html-source/ ./html-source/
RUN python html-source/build.py

FROM ghcr.io/nginx/nginx-unprivileged:stable-alpine-slim
COPY --from=build /site/Python-ID.html /usr/share/nginx/html/index.html
