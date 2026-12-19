#!/usr/bin/env bash
# Tell IndexNow (Bing, Yandex and others) that URLs changed: tools/indexnow.sh <url>...
# Run it by hand after a deploy. The deploy script never calls it.
set -euo pipefail

HOST="www.matteomattei.com"
KEY="91e8d3501a4208f9afa7990d41a2252d"
KEY_LOCATION="https://$HOST/$KEY.txt"
ENDPOINT="https://api.indexnow.org/indexnow"

if [ "$#" -lt 1 ]; then
  echo "usage: tools/indexnow.sh <url> [<url>...]" >&2
  exit 2
fi

urls=""
for url in "$@"; do
  case $url in
    https://"$HOST"/*) ;;
    *) echo "not a URL of https://$HOST/: $url" >&2; exit 2 ;;
  esac
  case $url in
    *'"'*|*\\*) echo "invalid character in URL: $url" >&2; exit 2 ;;
  esac
  urls="${urls:+$urls,}\"$url\""
done

payload=$(printf '{"host":"%s","key":"%s","keyLocation":"%s","urlList":[%s]}' "$HOST" "$KEY" "$KEY_LOCATION" "$urls")
curl --fail-with-body --silent --show-error \
  -H 'Content-Type: application/json; charset=utf-8' \
  --data "$payload" "$ENDPOINT"
echo "submitted $# URL(s) to IndexNow"
