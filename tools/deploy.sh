#!/usr/bin/env bash
# Build the Hugo site, verify legacy URLs and translations, then publish to the server.
set -euo pipefail

cd "$(dirname "$0")/.."

hugo --gc --minify --cleanDestinationDir
tools/migrate/.venv/bin/python tools/migrate/check_urls.py _site tools/migrate/legacy-urls.txt
tools/migrate/.venv/bin/python tools/migrate/check_translations.py content/posts
rsync -v -rz --checksum --delete --exclude nginx-redirects.conf _site/ contabo:/var/www/vhosts/matteomattei.com/public_html/
ssh contabo chown web5002:web5002 -R /var/www/vhosts/matteomattei.com/public_html/

echo
echo "nginx redirects: _site/nginx-redirects.conf (not uploaded, the deploy never touches server config)."
echo "Copy it to the server when it changes and include it in the vhost server block:"
echo "  include /etc/nginx/snippets/matteomattei-redirects.conf;"
echo "(use snippets/, not conf.d/: conf.d is included at http level, where location blocks are invalid.)"
