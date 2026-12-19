# SEO, Social Sharing and Bilingual Pages Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every page exists in EN and IT. The 70 existing posts and every future weekly post get indexed and found as widely as possible. Readers can share each post on their social networks.

**Architecture:** Everything is generated at build time by Hugo templates. There are no third-party scripts and no trackers. Share buttons are plain links, plus one small inline script for "copy link" and the native share sheet.

**Tech Stack:** Hugo 0.154.5 extended, Go templates, Hugo image processing, and the Python 3 tools in `tools/migrate/` (venv `tools/migrate/.venv`).

**Spec:** The owner's requests (2026-12-19), verbatim:
- "lavora molto sulla SEO, voglio che i post vecchi e futuri vengano indicizzati il piu' possibile"
- "voglio anche dare la possibilita' agli utenti … di poter condividere ogni post sui propri social (linkedin, facebook, instagram, X, etc...)"
- "traduci anche le pagine che non fanno parte degli articoli dei post per averle quindi in doppia lingua"
- address "Localita' Palazzo 75B a Camugnano (BO)", which is already the address on the site.

The audit findings are in `.superpowers/sdd/seo-audit-summary.md`. Base design: `docs/superpowers/specs/2026-12-18-restyling-hugo-design.md`.

## Global Constraints

- No external JavaScript, trackers, share SDKs, or third-party requests on page load. Share targets are plain `<a>` links.
- Inline script allowed for the share bar only: write with `textContent` and `.value`, never `innerHTML`.
- URLs never change. `tools/migrate/check_urls.py <build> tools/migrate/legacy-urls.txt` must exit 0.
- `check_translations.py content/posts` exits 0. Fenced and `<pre>` code in posts is never modified.
- Every user-visible string goes through i18n with both `en.yaml` and `it.yaml`. The IT copy is natural Italian addressed with "tu".
- Build: `hugo --gc --minify --cleanDestinationDir -d <scratch dir>`. Never build into `_site`.
- Never run `tools/deploy.sh`, rsync or ssh. No git commands that change state. Nothing is ever committed.
- Author: name "Matteo Mattei"; url https://www.matteomattei.com/about/.
- sameAs: https://www.linkedin.com/in/matteomattei/ and https://github.com/matteomattei.
- `params.author` in `hugo.toml` holds the author data; templates read it from there.
- Thin-term threshold: `params.seoMinTermPosts = 3`. Fewer posts means noindex,follow and no sitemap entry. Use this one param everywhere.
- Never name a company in the form, the help box or the contacts page. Chip2Bit stays only as a factual CV line on About.

## Review Focus

1. Titles with `&`, quotes or `<`, such as "Backup & Restore LDAP database" or `c/c++`, must stay valid and escaped in JSON-LD, OG meta, share URLs and `mailto:`. Build the JSON-LD with `dict` and `jsonify`, and build share URLs with `urlquery`.
2. IT pages must carry IT values everywhere: `og:locale it_IT`, an IT description, `inLanguage it`, IT share text, and IT breadcrumbs. They must not fall back to EN.
3. Thin-term `noindex` and sitemap exclusion must use the same threshold and the same count, so no URL is both in the sitemap and noindex.
4. After tag merges and topic moves, every legacy URL still resolves and no post loses its EN/IT tag parity.
5. Without JavaScript the share bar still works: links show, and the copy and native buttons stay hidden until JS confirms support.

---

### Task 1: Bilingual static pages + contacts map

**Files:** new `index.it.md` / `_index.it.md` beside every non-post page:
- `content/about/`
- `content/projects/_index` and the 8 project pages
- `content/personal/_index`, `family/_index`, the 2 family pages, `trips`
- `content/personal/apicoltura/_index` and `2014-08_smielatura`
- `content/publications/`
- `content/sponsors/`

Also `content/contacts/index.{en,it}.md`, plus any layout that hard-codes EN-only behaviour for these sections (`lang-switch.html`, `projects/single.html`, the personal list templates).

- [ ] **URLs.** IT page URL = `/it/` + the same EN path (for example `/it/about/`, `/it/projects/webfax/`). Set `url:` only where the EN file sets one.
- [ ] **Front matter.** Same date, same aliases (prefixed `/it`, only if the EN page has aliases and the IT alias doesn't collide), translated title and description.
- [ ] **Translation.** Faithful, natural Italian in Matteo's direct tone, addressing the reader as "tu". Technical terms stay in English where Italians use them. Code, HTML embeds, iframes, image paths and file links stay identical; translate only `title`/`alt` attributes.
  - The jpolygon `example.html` is untouched. Both language pages must link to it correctly.
- [ ] **Apicoltura.** These pages are written in Italian but served as EN. The Italian text moves to `index.it.md`. `index.en.md` gets a faithful English translation of it.
- [ ] **About and CV.** The CV content is translated too. Chip2Bit stays, as factual CV. The CV PDF link stays the same file.
- [ ] **Nav and language switch.** On these pages they now go to the real translation. Verify on `/about/` ↔ `/it/about/` and a project page.
- [ ] **Contacts map.** Change both iframes to search by address instead of fixed coordinates: `https://maps.google.com/maps?q=Localit%C3%A0+Palazzo+75%2FB%2C+40032+Camugnano+BO&t=h&z=15&output=embed`. Keep the other attributes. The address text stays "Località Palazzo 75/B, 40032 Camugnano, Bologna", which is already correct.
- [ ] **Verify.** Build. Every non-post EN page has an IT twin with reciprocal hreflang and `<html lang=it>`, and the apicoltura EN page is in English. check_urls exits 0. Paragraph-count parity per pair (script). Record in `docs/content-review-notes.md` under "## Static pages" any wording doubts for Matteo.

### Task 2: Head metadata, structured data, social image

**Files:**
- `layouts/partials/head.html`
- new `layouts/partials/seo/{meta,jsonld,og-image,title,description}.html`
- new `assets/og/base.png` plus the topic-bar PNGs
- new `assets/og/font.ttf` and `assets/og/FONT-LICENSE.txt`
- new `tools/og/make_base.py`
- `hugo.toml`
- `i18n/*.yaml`
- new `content/topics/{linux,programming}/_index.{en,it}.md`
- the thanks pages' front matter
- `layouts/partials/masthead.html`
- `layouts/_default/list.html`

- [ ] **Titles** (`seo/title.html`, used by `<title>`, `og:title` and `twitter:title`):
  - Base: `.Params.seoTitle`, else `.Title`. Append ` · Matteo Mattei` only if the result stays ≤ 60 characters.
  - Home EN: "Matteo Mattei – Linux, programming and AI guides".
  - Home IT: "Matteo Mattei – Guide su Linux, programmazione e AI".
  - Term and list pages take the same i18n string as their visible H1, so tag "linux" and topic "linux" get different titles and EN differs from IT.
  - Paginated pages keep the existing "· Page N" / "· Pagina N" suffix.
  - `personal/trips` gets a real title in both languages.
- [ ] **Descriptions** (`seo/description.html`):
  - Order: `.Description`; for term pages, i18n `tag_description` / `topic_description` with name and count; for other pages, `.Summary` plainified and trimmed to 155 characters; finally the site bio, only on home and about.
  - Write the descriptions and a 1–2 sentence intro, rendered above the list by `_default/list.html`, for each topic page in `content/topics/linux/_index.{en,it}.md` and `content/topics/programming/_index.{en,it}.md`.
- [ ] **Robots meta.** Emit `<meta name="robots" content="noindex, follow">` for:
  - term pages with fewer than `seoMinTermPosts` pages in the current language;
  - 404 (which also gets no canonical);
  - pages with front matter `robotsNoIndex: true` (set it on both thanks pages).
- [ ] **Open Graph and Twitter** (`seo/meta.html`):
  - `og:type` is `article` for posts, `website` elsewhere.
  - Also: `og:title`, `og:description`, `og:url` (equal to the canonical), `og:site_name`, `og:locale` (`en_US` / `it_IT`) and `og:locale:alternate` for each translation.
  - Posts also get `article:published_time`, `article:modified_time`, `article:author` and one `article:tag` per tag.
  - `twitter:card = summary_large_image`, plus `og:image`, `og:image:width`, `og:image:height` and `og:image:alt`.
- [ ] **Social card image** (`seo/og-image.html`, returns a resource):
  - If `.Params.images` is set, use its first entry.
  - Otherwise generate a 1200×630 PNG per post and language at build time: `assets/og/base.png` (solid `#0E2731`), plus the title drawn with `images.Text` in white, wrapped, about 64px, left-aligned with an 80px margin, using `assets/og/font.ttf`. Draw "matteomattei.com" at the bottom, plus a 12px bar in the post's topic colour along the left edge, via `images.Overlay` of a small solid PNG per topic.
  - Create the base and bar PNGs with a Python stdlib script (zlib+struct) in `tools/og/make_base.py`.
  - Font: copy a bold OFL or Apache font with Latin Extended from the system: Noto Sans Bold (`/usr/share/fonts/truetype/noto/`) or Lato Bold. Note its licence in `FONT-LICENSE.txt`.
  - Non-post pages use one site card from the same generator with the site title.
- [ ] **JSON-LD** (`seo/jsonld.html`): one `<script type="application/ld+json">` holding an `@graph` built with `dict`, `slice` and `jsonify`.
  - Person: `@id https://www.matteomattei.com/about/#person`, name, url, image (absolute `/public/logo_professtional.jpg`), jobTitle "Computer engineer", sameAs from `params.author`.
  - WebSite: `@id <lang home>#website`, name, url, inLanguage, publisher → the Person `@id`. Emit it on every page.
  - Posts get BlogPosting:
    - headline and description;
    - datePublished `.Date` and dateModified `.Lastmod` (RFC 3339);
    - inLanguage, mainEntityOfPage, url;
    - image (the og image URL);
    - keywords (tags), articleSection (the topic display name);
    - author and publisher → the Person `@id`;
    - commentCount, only when the archived comments shown on the page are more than 0.
  - About, both languages, gets ProfilePage with mainEntity → the Person `@id`.
  - Posts also get BreadcrumbList: Blog (language home) → Topic → Post, with localized names and absolute URLs. Task 4 renders the same trail visibly.
- [ ] Change the masthead LinkedIn link to `https://www.linkedin.com/in/matteomattei/`.
- [ ] **Avatar priority.** `fetchpriority="high"` on the masthead avatar only on the home pages.
- [ ] **Verify.** Build, then for `backup-restore-ldap-database` (EN and IT), `/`, `/it/`, `/tags/wget/`, `/topics/linux/`, `/about/`, `/it/about/` and `/404.html`:
  - every JSON-LD block parses with Python `json.loads`;
  - OG tags are present and IT values on IT pages;
  - one og image is 1200×630 with a readable title (view the PNG);
  - a script counts duplicate `<title>` values across all non-alias pages: 0;
  - check_urls exits 0.

### Task 3: Crawl and sitemap hygiene, archive, freshness, tags, topics

**Files:**
- new `layouts/sitemap.xml`
- new `content/posts/_index.{en,it}.md`
- new `layouts/posts/list.html`
- `hugo.toml`
- `layouts/index.atom.xml`
- `layouts/partials/rss-feed.xml`
- `layouts/partials/post-meta.html`
- `layouts/partials/masthead.html` (nav)
- `archetypes/posts/index.{en,it}.md`
- tag and topic front matter in `content/posts/*/index.{en,it}.md`
- `tools/migrate/topics-report.md`
- `static/CNAME` and `static/public/css/syntax.css` (delete)
- `PRODUCT.md`

- [ ] **Archive.** `/posts/` and `/it/posts/` become an archive: every post in that language, grouped by year with the newest year first, not paginated. Each entry shows title, date and topic chip.
  - Title: "All guides by year" / "Tutte le guide per anno"; real descriptions.
  - Add it to the main nav as "Archive" / "Archivio".
- [ ] **Sitemap.** A custom `layouts/sitemap.xml` based on Hugo's embedded one that excludes:
  - term pages under the threshold;
  - pages with `robotsNoIndex`;
  - 404.

  Keep the xhtml hreflang links and add x-default (the EN URL) where translations exist.
- [ ] **Outputs and lastmod.**
  - In `hugo.toml`: `[outputs] section = ["html"]`, `taxonomy = ["html"]`, `term = ["html"]`. Keep every existing home and feed output, and check that `/index.xml`, `/it/index.xml`, `/atom.xml`, `/feed.xml` and `/feed.R.xml` still build.
  - `[frontmatter] lastmod = ["lastmod", "date"]`. Do NOT enable `enableGitInfo`.
- [ ] **Updated date.** `post-meta.html` shows "Updated on <date>" / "Aggiornato il <date>" when `.Lastmod` is after `.Date`.
- [ ] **Atom.** Each entry gets `<updated>` from `.Lastmod` and `<published>` from `.Date`. The feed `<updated>` is the newest post's Lastmod, not `now`. RSS and Atom self-links point at their own file.
- [ ] **Tag merges** in both language files of every post: `raspberrypi`→`raspberry`, `mail`→`email`, `virtual`→`virtualization`, `https`→`http`. Delete `relax` and `jokes`.
  - Confirm none of these tag URLs is in `legacy-urls.txt`. If one is, add an alias to the merged term.
- [ ] **Topic reassignment** to linux (`topic: linux`, `topics: [linux]`, both languages):
  - full-web-server-setup-with-debian-7-wheezy, -8-jessie, -9-stretch, -10-buster, -11-bullseye, -12-bookworm
  - configure-production-web-server-with-debian-8-jessie
  - enable-ssh-authentication-without-password-using-rsa-keypair
  - monitor-ssh-access-and-send-email-when-someone-logins
  - secure-php-installation-disabling-dangerous-functions
  - install-yum-and-php-pear-on-centos-5
  - install-couchdb-1.6.x-on-debian-7-wheezy
  - install-imagemagick-with-php-imagick-extension-on-centos
  - php-fatal-error-with-phpmyadmin-and-apc

  Note the move and its reason in `topics-report.md`.
- [ ] **Archetypes.** Add `lastmod:` (empty), `seoTitle: ""`, `images: []` and `series: ""`, each with a one-line comment.
- [ ] **Cleanup.** Delete `static/CNAME` and `static/public/css/syntax.css` (grep first that nothing references it).
- [ ] **PRODUCT.md.** Correct the line saying old posts stay EN-only: everything is bilingual now.
- [ ] **Verify.** Build. The sitemap parses. A script fetches every sitemap URL's HTML from the build and asserts there is no robots noindex: 0 hits. Archive pages list 70 posts each. Feeds parse. check_urls exits 0. check_translations exits 0. pytest is green.

### Task 4: Internal linking, share bar, on-page templates

**Files:**
- `layouts/posts/single.html`
- `layouts/partials/post-meta.html`
- new `layouts/partials/{related,post-nav,breadcrumbs,share}.html`
- `layouts/partials/help-box.html`
- new `layouts/_default/_markup/render-image.html`
- `hugo.toml` `[related]`
- the CSS bundle (a new `assets/css/share.css` or `post.css`)
- `i18n/*.yaml`

- [ ] **Breadcrumbs** (`breadcrumbs.html`): `<nav aria-label=…><ol>`, showing Blog › <Topic> › <post title>. The last item is `aria-current="page"` and not a link. Use the same names and URLs as the Task 2 BreadcrumbList.
- [ ] **Post meta.** The topic chip on post pages becomes a link to its topic page. Tags appear as links under the meta line, but only tags with ≥ `seoMinTermPosts` posts.
- [ ] **Related posts.**
  - `[related]`: `includeNewer = true`, `threshold = 60`, `toLower = true`, indices `tags` (weight 100), `topics` (weight 60) and `date` (weight 10).
  - `related.html` shows up to 4 entries from `site.RegularPages.Related .` in the current language, under the heading "Related guides" / "Guide correlate", each with title, date and topic chip.
- [ ] **Previous and next** (`post-nav.html`): links to the older and newer posts in the same language, with the post title as anchor text, labelled "Older" / "Newer" ("Più vecchio" / "Più recente"). Verify the direction of `PrevInSection` and `NextInSection` against the dates.
- [ ] **Share bar** (`share.html`), placed after the post body and before the help box:
  - Heading "Share this guide" / "Condividi questa guida".
  - Links, all `target="_blank" rel="noopener noreferrer nofollow"`, with the url and text encoded via `urlquery`:
    - LinkedIn: `https://www.linkedin.com/sharing/share-offsite/?url=`
    - Facebook: `https://www.facebook.com/sharer/sharer.php?u=`
    - X: `https://x.com/intent/post?url=…&text=…`
    - WhatsApp: `https://wa.me/?text=<title> <url>`
    - Telegram: `https://t.me/share/url?url=…&text=…`
    - Reddit: `https://www.reddit.com/submit?url=…&title=…`
    - Email: `mailto:?subject=…&body=…`, with no target.
  - Each link has a small inline SVG mark (single-path, `currentColor`, `aria-hidden`) plus a visible text label. Use simple glyphs, not copied trademark artwork files.
  - Two `<button hidden>`s, revealed by a tiny inline script:
    - "Copy link" / "Copia link": `navigator.clipboard.writeText`, then "Copied" / "Copiato" for 2s through an `aria-live="polite"` span.
    - "More apps…" / "Altre app…": `navigator.share({title, url})`, shown only if `navigator.share` exists. This is the route to Instagram and every installed app on phones.
  - The script reads data from `data-` attributes, never via `innerHTML`. No-JS: buttons stay hidden.
  - Style: compact pill row consistent with the topic chips and tokens, a visible focus ring, hover in the topic colour, wrapping on mobile. 44px minimum touch target.
- [ ] **Help box.** Add `rel="nofollow"` to the contacts link.
- [ ] **Images** (`render-image.html`): for local images under `static/public/posts_images`, mount that folder as an asset as well and use `images.Config` or `resources.Get` to emit `width`, `height`, `loading="lazy"` and `decoding="async"`. Keep alt and title. Empty alt → `warnf` with the page path.
- [ ] **Verify.** Build. On `full-web-server-setup-with-debian-12-bookworm` (EN and IT) and `backup-restore-ldap-database`:
  - breadcrumbs, related (4 same-language items), prev/next, share links;
  - share URLs decode back to the exact page URL and title, including `&`;
  - the `mailto` is valid.

  In the preview browser (`preview_start` name `hugo`), at 375px and 1280px: screenshot the share bar and related block, test copy link, and check for no console errors. check_urls exits 0.

### Task 5: On-page content pass (posts, EN + IT; metadata, headings and alt only)

**Files:** `content/posts/*/index.{en,it}.md` (front matter, prose heading lines and alt text only; never code), `docs/content-review-notes.md`.

- [ ] **Headings.**
  - In the 7 posts with body H1s (the six full-web-server-setup-with-debian-* and how-to-sysbench-on-debian-centos-ubuntu), both languages: `# ` heading lines outside code → `## `, existing `## ` → `### `. Also handle setext `===` underlines.
  - Turn bold-only lines that act as headings into `###` with the same text, in those 7 posts and in how-to-directly-print-from-web-browser.
- [ ] **Series links.**
  - At the top of the Debian 7, 8, 9, 10 and 11 guides and configure-production-web-server-with-debian-8-jessie, add one line after the front matter in both languages:
    - EN: `> **Newer version:** [Full web server setup with Debian 12 (Bookworm)](/full-web-server-setup-with-debian-12-bookworm/)`
    - IT: "Versione più recente", linking `/it/full-web-server-setup-with-debian-12-bookworm/` with the IT title.
  - At the end of Debian 12, add "Older versions of this guide" / "Versioni precedenti di questa guida" listing the others, with links per language.
- [ ] **Descriptions.** Rewrite every description outside 110–160 characters to 110–155 characters:
  - lead with the problem and the tool or command;
  - write it for a person searching, honestly matching the post;
  - no "A simple guide on how to";
  - natural IT for IT files.
- [ ] **seoTitle.** For every post whose title plus " · Matteo Mattei" exceeds 60 characters and whose bare title exceeds 55, add `seoTitle:` of 60 characters or less in both languages. It keeps the main keywords first and doesn't change the H1 or URL.
- [ ] **Alt text.** Improve weak alt text (for example "VMWARE", "VMWARE SHRINK ERROR", "phpmysql") to describe the image, per language.
- [ ] **Changelog.** Record every changed description and title in a table in `docs/content-review-notes.md` under "## SEO pass".
- [ ] **Verify.** `check_translations.py content/posts` exits 0. A script checks that every post in both languages has a description of 110–160 characters and a rendered `<title>` of 60 characters or less. Built post pages have exactly 1 `<h1>`. check_urls exits 0.

### Task 6: Publishing guardrails for future posts, server redirects, IndexNow

**Files:**
- new `layouts/partials/seo-lint.html` (called once from `posts/single.html`)
- new `data/tags.yaml`
- `hugo.toml`
- new output format `redirects` plus `layouts/index.redirects.conf`
- `tools/deploy.sh`
- new `tools/indexnow.sh`
- new `static/<key>.txt`
- `tools/new-post.sh`
- `README.md`

- [ ] **Build-time lint** (`seo-lint.html`), for posts only, with `errorf` (the build fails) on:
  - a missing translation;
  - a rendered title over 60 characters;
  - a description missing or outside 70–160 characters;
  - topic not in {linux, programming, ai}, or `topics` not containing it;
  - 0 or more than 6 tags;
  - a tag not in `data/tags.yaml` (seed the file with every tag in use after Task 3);
  - `<h1` in `.Content`;
  - an `<img` without alt.

  Use `warnf` for fewer than 2 links to other posts in the body, only for posts dated 2026-12-19 or later. Set `refLinksErrorLevel = "ERROR"`.
- [ ] **Self-test.** Prove each `errorf` fires with throwaway fixture posts in a scratch copy of the site (never in `content/`), and record commands and outputs in the report.
- [ ] **Redirects.** A home-only output format `redirects` (mediaType text/plain, baseName `nginx-redirects`, suffix conf, isPlainText, notAlternative) prints:
  - `location = <old> { return 301 <new>; }` for every alias of every page in both languages;
  - every legacy `/pageN/` redirect.

  `deploy.sh` excludes it from rsync and prints where it is and how to `include` it in the nginx vhost. The deploy never changes server config itself.
- [ ] **IndexNow.** `tools/indexnow.sh URL...` POSTs JSON to `https://api.indexnow.org/indexnow` with host `www.matteomattei.com`, the key, and keyLocation. Generate a 32-hex key into `static/<key>.txt`.
  - `deploy.sh` does not call it. Do not run it.
- [ ] **New-post script.** `tools/new-post.sh` prints a checklist after creating the files:
  - description length;
  - seoTitle if needed;
  - 2 internal links;
  - link the new post from 1–2 older posts;
  - deploy;
  - `tools/indexnow.sh <url>`;
  - request indexing in Search Console.
- [ ] **README.** Add a "SEO and publishing" section: the lint, the checklist, and owner actions (Search Console via DNS TXT and sitemap submission, Bing import, http→https and non-www→www 301 in one hop, the real 404 status, the nginx redirects include, log monitoring for 8–12 weeks).
- [ ] **Verify.** The real build passes with the lint on all 70 posts. Fixture failures are proven. The redirects file lists every alias and legacy rule. check_urls exits 0, and pytest is green.
