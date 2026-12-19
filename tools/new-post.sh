#!/usr/bin/env bash
# Create a bilingual post skeleton: tools/new-post.sh <slug> <topic>
set -euo pipefail

cd "$(dirname "$0")/.."

if [ "$#" -ne 2 ]; then
  echo "usage: tools/new-post.sh <slug> <topic: linux|programming|ai>" >&2
  exit 2
fi

slug=$1
topic=$2

if ! [[ $slug =~ ^[a-z0-9][a-z0-9.-]*$ ]]; then
  echo "invalid slug: $slug (use [a-z0-9][a-z0-9.-]*)" >&2
  exit 2
fi
case $topic in
  linux|programming|ai) ;;
  *) echo "invalid topic: $topic (linux|programming|ai)" >&2; exit 2 ;;
esac

dir="content/posts/$slug"
if [ -e "$dir" ]; then
  echo "already exists: $dir" >&2
  exit 1
fi

today=$(date +%F)
mkdir -p "$dir"
for lang in en it; do
  sed -e "s/^date: DATE$/date: $today/" \
      -e "s/SLUG/$slug/g" \
      -e "s/TOPIC/$topic/g" \
      "archetypes/posts/index.$lang.md" > "$dir/index.$lang.md"
done
echo "created $dir/index.en.md and $dir/index.it.md"

cat <<CHECKLIST

Checklist before publishing:
  [ ] description in both files is 70-160 characters (the build fails otherwise)
  [ ] seoTitle set if the title plus " · Matteo Mattei" is over 60 characters
  [ ] at least 2 links to other posts in the body (both languages)
  [ ] link the new post from 1-2 older related posts
  [ ] remove "draft: true" from both files, then tools/deploy.sh
  [ ] tools/indexnow.sh https://www.matteomattei.com/$slug/
  [ ] request indexing of the URL in Google Search Console
CHECKLIST
