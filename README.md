# goeasyerp.com

Static landing page for [GoEasyERP](https://github.com/hansjlachmann/goeasyerp), packaged as a
small nginx container (linux/arm64 and linux/amd64).

- `site/` – HTML, CSS, logos, favicons and self-hosted fonts (Inter, IBM Plex Mono; SIL OFL)
- `releases/` – one JSON file per GoEasyERP release; the Docker build turns them into `/releases/`
  (`scripts/make-releases.py`)
- `apps/` – the Apps page: `released.json` is written from the app list
  ([goeasyerp-apps](https://github.com/hansjlachmann/goeasyerp-apps)), never by hand; `planned.json` holds
  the apps in development
- `nginx.conf`, `security-headers.inc` – server config (gzip, caching, security headers, `/healthz`)
- `Dockerfile` – `nginxinc/nginx-unprivileged:alpine`, listens on 8080, non-root

## Run locally

```sh
docker build -t goeasyerp-web .
docker run --rm -p 8080:8080 goeasyerp-web
```

Open <http://localhost:8080>; health check at <http://localhost:8080/healthz>.

## Release notes

n8n adds `releases/<version>.json` when a GoEasyERP release is published. The file can also be
written by hand:

```json
{"version": "0.1.256", "date": "2026-12-27", "new": ["One plain sentence."], "changed": [], "fixed": []}
```

## Apps

The workflow `update-apps.yml` checks the app list every day. When an app or a version is new, it commits
`apps/released.json` and builds the website. Start it by hand in the Actions tab to update at once.
An app in `apps/planned.json` disappears from "In development" when an app with its prefix is released.

## Image

GitHub Actions builds and pushes `ghcr.io/hansjlachmann/goeasyerp.com` on every push to `main`
(`latest`) and on `v*` tags (the version).

## Licence

MIT, see [LICENSE](LICENSE). Fonts keep their own SIL Open Font Licence (see `site/assets/fonts/`).
