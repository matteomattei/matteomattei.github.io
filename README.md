# matteomattei.com

Source of my personal website and blog, built with [Hugo](https://gohugo.io/).
The site is bilingual: English is the default language (no URL prefix) and
Italian lives under `/it/`.

## New post

```sh
tools/new-post.sh <slug> <topic>   # topic: linux | programming | ai
```

This creates `content/posts/<slug>/index.en.md` and `index.it.md` with the same
date, topic and `draft: true`. Write both texts, then remove `draft: true`.
Fenced code blocks must be identical in both languages (never translate them).

## Preview

```sh
hugo server -D
```

## Tests and checks

```sh
tools/migrate/.venv/bin/pytest -q tools/migrate/tests
tools/migrate/.venv/bin/python tools/migrate/check_translations.py content/posts
hugo --gc --minify && tools/migrate/.venv/bin/python tools/migrate/check_urls.py _site tools/migrate/legacy-urls.txt
```

`check_translations.py` accepts `--only slug1,slug2` to check a subset.

## SEO and publishing

### Build-time lint

Every post page runs `layouts/partials/seo-lint.html`. The build fails (`errorf`)
when a post has:

- no translation (needs both `index.en.md` and `index.it.md`);
- a rendered title over 60 characters (same logic as the `<title>`, so set `seoTitle`);
- a front matter `description` outside 70-160 characters;
- a `topic` not in `linux | programming | ai`, or `topics` without it;
- 0 tags, a tag missing from `data/tags.yaml`, or (posts dated 2026-12-19 or later) more than 6 tags;
- an `<h1` in the body or an `<img` without alt text.

Posts dated 2026-12-19 or later also get a warning with fewer than 2 links to
other posts. A broken `ref`/`relref` fails the build too. To add a tag, list it
in `data/tags.yaml` on purpose.

### Checklist for a new post

`tools/new-post.sh` prints it: description length, `seoTitle` if needed, 2
internal links, link the post from 1-2 older ones, deploy, `tools/indexnow.sh
<url>`, request indexing in Search Console.

### Redirects and IndexNow

- `nginx-redirects.conf` is built into `_site/` with one `location = ... { return 301 ...; }`
  per Hugo alias (both languages) and per legacy `/pageN/` URL. `tools/deploy.sh`
  does not upload it nor change the server config: copy it by hand when it changes
  to `/etc/nginx/snippets/matteomattei-redirects.conf` and `include` it inside the vhost `server` block (not in `conf.d/`: that is included at `http` level, where `location` is invalid), then `nginx -t && systemctl reload nginx`.
- `tools/indexnow.sh <url>...` notifies IndexNow (Bing and others). The key file is
  `static/<key>.txt`. Run it by hand after a deploy.

### Owner actions (not done by the code)

- Google Search Console: verify the domain with a DNS TXT record, submit
  `https://www.matteomattei.com/sitemap.xml`, then import the site in Bing Webmaster Tools.
- Redirect `http://` to `https://` and non-`www` to `www` with a single 301 hop.
- Make the server answer unknown URLs with a real 404 status (serve `/404.html`).
- Include the generated nginx redirects file in the vhost (above).
- Watch the access logs and Search Console coverage for 8-12 weeks after the migration.

## Deploy

```sh
tools/deploy.sh
```

Builds the site, verifies that every legacy URL still exists, then syncs
`_site/` to the server with rsync.

The previous Jekyll site is kept on the `jekyll` branch.
