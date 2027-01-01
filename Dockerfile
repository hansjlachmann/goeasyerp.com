# The release notes page is built from releases/*.json, the Apps page from apps/*.json.
FROM --platform=$BUILDPLATFORM python:3-alpine AS releases
WORKDIR /src
COPY scripts/make-releases.py scripts/
COPY releases/ releases/
RUN python3 scripts/make-releases.py out/index.html
COPY scripts/make-apps.py scripts/
COPY apps/ apps/
RUN python3 scripts/make-apps.py out-apps/index.html

FROM nginxinc/nginx-unprivileged:alpine

# nginx.conf is a server block, so it replaces the default site config.
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY security-headers.inc /etc/nginx/conf.d/security-headers.inc
COPY site/ /usr/share/nginx/html/
COPY --from=releases /src/out/ /usr/share/nginx/html/releases/
COPY --from=releases /src/out-apps/ /usr/share/nginx/html/apps/

EXPOSE 8080
USER 101
