# matteomattei.com on Hugo: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebuild matteomattei.com on Hugo with the new "colour per topic + top masthead" design, bilingual IT/EN, with every old URL preserved, the Disqus comments archived statically, the FormSubmit contact form, and the 70 old posts reviewed in English and translated into Italian.

**Architecture:** Hugo site with no external theme (layouts in `layouts/`, CSS in `assets/`, fonts in `static/fonts/`). The Jekyll → Hugo migration is done by one-off Python scripts in `tools/migrate/`, with unit tests. Two check scripts (`check_urls.py`, `check_translations.py`) stay in the repo as guard rails on the build and the content. The site is generated into `_site/` (Hugo's default `public/` clashes with the existing `public/` asset folder, which moves to `static/public/`).

**Tech Stack:** Hugo 0.154.5 (Debian package `hugo`), Python 3.14 + PyYAML + pytest in `tools/migrate/.venv`, FormSubmit, rsync.

**Spec:** `docs/superpowers/specs/2026-12-18-restyling-hugo-design.md` (product: `PRODUCT.md`; visual reference: `.impeccable/mocks/evolve/evoluzioni.html`, sections B and C).

## Global Constraints

- Masthead colour by topic: Linux and generic pages `#033649`, AI `#3A1F4D`, Programming `#1B2A5C`. Initial M's and accents red `#E5322D`.
- Chips: Linux `#F2A541`, Programming `#3BB4C1`, AI `#E86A92`. Code block `#0E2731`.
- Fonts: Abril Fatface (name only), Source Sans 3 (text and headings), JetBrains Mono (code). Self-hosted woff2 files, no Google Fonts at runtime.
- No external scripts: no Disqus, ShareThis, Google Fonts or analytics. The only third party is the FormSubmit `action`.
- English is the default language and has no prefix. Italian lives under `/it/`. `topic` ∈ `linux` | `programming` | `ai`.
- Every current post URL (e.g. `/full-web-server-setup-with-debian-12-bookworm/`) and `/atom.xml`, `/feed.xml`, `/sitemap.xml`, `/robots.txt` keep working.
- Form: FormSubmit to matteo.mattei@gmail.com, then the alias after activation. Fields name/email/message, `_honey`, `_captcha=false`, `_template=table`, `_subject`, `_next`. The form, the help box and Contacts never name a company.
- Removed: VAT number, Services page, Facebook/X/Google+ links. Social links: LinkedIn, GitHub and RSS only.
- `.private/` (raw Disqus export) is never committed and never read by the build.
- Code blocks are never translated or altered by the language review.
- Commits: conventional format (`feat:`, `fix:`, `chore:`, `docs:`), **only with Matteo's explicit authorisation** (skill `git-commit-discipline`). The "Commit" steps below mean: show the diff and ask.

## Review Focus

1. Old permalinks that differ from the file name, or contain dots and digits (`/install-couchdb-1.6.x-on-debian-7-wheezy/`, `/convert-old-nodejs-application-to-es6-modules/` from a file named `...applications...`): the URL must stay identical. Test in `check_urls.py` against the list captured from Jekyll (Task 1) and in `test_migrate_posts.py` (Task 2).
2. HTML in Disqus comments with `<script>`, `onerror=`, or `javascript:` links: it must come out harmless, with links `rel="nofollow ugc"`. Test in Task 4.
3. Disqus threads whose `link` is `http://`, has no `www`, has no trailing slash, or points to a page rather than a post: they must map to the right path, and unmapped threads go into the report instead of disappearing. Test in Task 4.
4. A post title containing `&`, quotes or `?`, carried by the "Need help with this?" box to the contact page: the `from` parameter must be encoded and shown escaped. Test in Task 7.
5. A translation that touches a code block (a translated comment, a changed IP, a dropped line): it must fail the check. Test in Task 9.

---

### Task 1: Hugo scaffolding and capture of the old URLs

**Files:**
- Create: `hugo.toml`, `layouts/_default/baseof.html` (minimal), `tools/migrate/requirements.txt`, `tools/migrate/legacy-urls.txt`, `tools/migrate/check_urls.py`, `tools/migrate/tests/test_check_urls.py`
- Move: `public/` → `static/public/`, `CNAME`, `robots.txt` → `static/`
- Modify: `.gitignore` (add `tools/migrate/.venv/`, `/resources/`, `.hugo_build.lock`)

**Interfaces:**
- Produces: `legacy-urls.txt` (one path per line, e.g. `/atom.xml`, `/about/`), `check_urls.py <site_dir> <urls_file>` → exit 0 if every path exists in the output (a path ending in `/` means `index.html`), otherwise exit 1 and the missing paths listed on stderr.

- [ ] **Step 1:** `sudo apt install hugo` (Matteo runs it), then `hugo version`. Expected: `v0.154.5`.
- [ ] **Step 2:** Before touching anything, run `bundle exec jekyll build`, then `cd _site && find . -name '*.html' -o -name '*.xml' -o -name '*.txt' | sed 's#^\.##; s#index\.html$##' | sort > ../tools/migrate/legacy-urls.txt`. Remove from the list the paths the spec drops on purpose (`/services/` stays, as an alias). Expected: about 120 lines, including the 70 permalinks.
- [ ] **Step 3:** Create the venv: `python3 -m venv tools/migrate/.venv && tools/migrate/.venv/bin/pip install -r tools/migrate/requirements.txt` (`pyyaml`, `pytest`).
- [ ] **Step 4: Failing test** `test_check_urls.py`: `test_reports_missing_path` (temporary dir with `a/index.html`, list `/a/` `/b/` → exit 1, stderr contains `/b/`), `test_dir_path_maps_to_index_html`, `test_file_path_exact` (`/atom.xml`), `test_ignores_blank_lines_and_comments`. Run `tools/migrate/.venv/bin/pytest tools/migrate/tests/test_check_urls.py -v` → FAIL.
- [ ] **Step 5:** Implement `check_urls.main(argv: list[str]) -> int` → tests PASS.
- [ ] **Step 6:** `hugo.toml`: `baseURL = "https://www.matteomattei.com/"`, `publishDir = "_site"`, `defaultContentLanguage = "en"`, `defaultContentLanguageInSubdir = false`, `[languages.en]` weight 1, `[languages.it]` weight 2, `contentDir` shared, `taxonomies = { tag = "tags", topic = "topics" }`, `[pagination] pagerSize = 10`, `[markup.highlight] noClasses = false`, `[markup.goldmark.renderer] unsafe = true` (the old posts contain inline HTML). Run `hugo` → build with no errors.
- [ ] **Step 7: Commit** `chore: scaffold hugo site and capture legacy urls`.

### Task 2: Post migration (front matter, topic, slug)

**Files:**
- Create: `tools/migrate/migrate_posts.py`, `tools/migrate/topics.yaml`, `tools/migrate/tests/test_migrate_posts.py`, `content/posts/<slug>/index.en.md` ×70 (generated)

**Interfaces:**
- Produces: `convert_front_matter(jekyll: dict, filename: str) -> dict` with keys `title, description, date, url, slug, topic, tags`. `assign_topic(categories: list[str]) -> str`. `migrate(src_dir: Path, dest_dir: Path) -> list[Path]`. Slug = permalink without slashes.

- [ ] **Step 1: Failing tests:**
  - `test_date_from_filename` (`2024-07-23-full-...md` → `2024-07-23`)
  - `test_url_keeps_permalink_exactly` (`/install-couchdb-1.6.x-on-debian-7-wheezy/`)
  - `test_slug_from_permalink_not_filename` (`convert-old-nodejs-application-to-es6-modules`)
  - `test_categories_become_tags`
  - `test_drops_layout_author_img_url`
  - `test_topic_programming_when_language_dominates` (`[php, mysql]` → `programming`)
  - `test_topic_linux_by_default` (`[tricks]` → `linux`)
  - `test_body_preserved_byte_for_byte`
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Implement. `topics.yaml` lists the categories that mean `programming`: `php, python, nodejs, javascript, jquery, html5, ajax, c/c++, qt, pyside, erlang, algorithms, py2exe, tk, thread, cryptography`. Everything else is `linux`. The first category in the list that appears in `topics.yaml` decides. Output front matter in YAML.
- [ ] **Step 4:** Tests PASS. Run `migrate(_posts, content/posts)` and write `tools/migrate/topics-report.md` (table: date | title | categories | assigned topic) **for Matteo to review**.
- [ ] **Step 5:** `hugo` builds, then `check_urls.py _site tools/migrate/legacy-urls.txt`: the 70 permalinks must not be in the missing list (other pages will still be missing).
- [ ] **Step 6: Commit** `feat: migrate jekyll posts to hugo page bundles`.

### Task 3: Converting Gists into code blocks

**Files:**
- Create: `tools/migrate/gists.py`, `tools/migrate/gist-cache/<id>.json`, `tools/migrate/tests/test_gists.py`, `tools/migrate/tests/fixtures/gist-sample.json`
- Modify: the 24 `content/posts/*/index.en.md` files with `{% gist %}`

**Interfaces:**
- Produces: `replace_gist_tags(markdown: str, fetch: Callable[[str], dict]) -> str`. `fetch_gist(gist_id: str) -> dict` (GitHub API `https://api.github.com/gists/<id>`, cached in `gist-cache/`).

- [ ] **Step 1: Failing tests:**
  - `test_single_file_gist_becomes_fenced_block` (language from the extension: `.py`→`python`, `.php`→`php`, `.sh`→`bash`, otherwise none)
  - `test_multi_file_gist_one_block_per_file_with_filename_caption`
  - `test_gist_with_explicit_file_arg` (`{% gist user/id file.py %}`)
  - `test_content_with_triple_backticks_uses_longer_fence`
  - `test_no_gist_tags_left`
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Tests PASS.
- [ ] **Step 5:** Run on the 24 posts (31 tags). Check: `grep -r "{% gist" content/` returns nothing. The cache is committed so the result can be reproduced.
- [ ] **Step 6: Commit** `feat: inline github gists as code blocks`.

### Task 4: Static archive of the Disqus comments

**Files:**
- Create: `tools/migrate/comments.py`, `tools/migrate/sanitize.py`, `tools/migrate/tests/test_comments.py`, `tools/migrate/tests/test_sanitize.py`, `tools/migrate/tests/fixtures/disqus-sample.xml` (synthetic data only, never taken from the real export), `data/comments/<slug>.json` (generated), `tools/migrate/comments-report.md`

**Interfaces:**
- Produces: `sanitize(html: str) -> str`. Allowed: `p, br, a[href], code, pre, b, i, u, em, strong, blockquote`. `href` must be `http(s)` only. Links get `rel="nofollow ugc"`.
- Produces: `thread_path(link: str) -> str | None` (normalises scheme, www and trailing slash, and returns the path).
- Produces: `extract(xml_gz: Path) -> dict[str, list[Comment]]`. `Comment = {id, parent, name, date, html}`, ordered by date.
- Output `data/comments/<key>.json`: the key is the path without slashes (`how-to-shrink-raspberry-pi-backup-images`), and pages use the same rule (`projects-archimede`).

- [ ] **Step 1: Failing tests:**
  - `test_sanitize_strips_script_and_event_handlers`
  - `test_sanitize_rejects_javascript_href`
  - `test_sanitize_adds_rel_nofollow_ugc`
  - `test_thread_path_normalises_http_nowww_noslash` (`http://matteomattei.com/foo` → `/foo/`)
  - `test_extract_skips_deleted_and_spam`
  - `test_extract_keeps_parent_links`
  - `test_extract_outputs_no_username_or_email`
  - `test_unmapped_threads_listed_in_report`
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement with stdlib only (`gzip`, `xml.etree`, `html.parser`). **Step 4:** Tests PASS.
- [ ] **Step 5:** Run on `.private/disqus-export.xml.gz`. Expected: about 449 comments, distributed so that the totals per post roughly match the public counts (406 visible on posts, the rest on pages). Paste the report in `comments-report.md` (counts per path plus unmapped threads).
- [ ] **Step 6: Commit** `feat: archive disqus comments as static data` (do not add `.private/`).

### Task 5: Visual system, masthead and home

**Files:**
- Create: `assets/css/tokens.css`, `assets/css/base.css`, `assets/css/masthead.css`, `assets/css/home.css`, `static/fonts/*.woff2`, `layouts/_default/baseof.html`, `layouts/partials/masthead.html`, `layouts/partials/topic-chip.html`, `layouts/partials/head.html`, `layouts/index.html`, `layouts/_default/list.html`, `layouts/_default/terms.html`, `i18n/en.yaml`, `i18n/it.yaml`

**Interfaces:**
- Consumes: front matter `topic` (Task 2).
- Produces: partial `masthead.html` with context `.` (a page) → sets `data-topic` on `<body>`. The topic colour comes from the variable `--masthead-bg`, defined in `tokens.css` for `[data-topic=linux|programming|ai]`, with `#033649` as the default. Partial `topic-chip.html` with context a topic string. i18n keys used by later tasks: `help_title`, `help_body`, `help_button`, `weekly_title`, `weekly_body`, `comments_archive`, `read_minutes`, `all_topics`, `topic_linux`, `topic_programming`, `topic_ai`, `contact_*`.

- [ ] **Step 1:** Fonts: `/home/matteo/.claude/skills/impeccable/scripts/impeccable font-fetch "Abril Fatface"`, then the same for `Source Sans 3` and `JetBrains Mono` → `static/fonts/`, with `@font-face` and `font-display: swap`.
- [ ] **Step 2:** Masthead as in mockup B:
  - left: photo 92px with a 4px red ring (`/public/site_images/matteo_5.jpg`);
  - next to it: the name in Abril with the M's in `<span>`, and the bio below;
  - on the right: the IT/EN switch, using `.Translations`, or the home of the other language when the page has no translation;
  - underneath: the menu (Blog, Projects, About, Personal, Contacts) with the active item underlined in red;
  - icons: LinkedIn, GitHub, RSS only, as SVGs.
  - Below 768px the photo and the name stack vertically and the menu scrolls horizontally.
- [ ] **Step 3:** Home: the latest post highlighted at the top, then a paginated list (chip, date, minutes, title, description). The filters All/Linux/Programming/AI are links to `/topics/<t>/`. The sidebar holds "Need help?" (red button → contacts) and "One post a week" (RSS).
- [ ] **Step 4: Verification:** `hugo server`, then `/home/matteo/.claude/skills/impeccable/scripts/impeccable first-viewport http://localhost:1313/ --thesis .masthead --action .help-box a --capture .impeccable/review` → `desktop.png` and `mobile.png` with no overflow. Also capture 320/768/1440 px. Contrast ≥ 4.5:1 for the text on the three masthead colours. Run `impeccable detect --json` on `layouts/` and `assets/` and fix the mechanical findings.
- [ ] **Step 5: Commit** `feat: add masthead, home and topic design system`.

### Task 6: Post page, code and comments archive

**Files:**
- Create: `layouts/posts/single.html`, `layouts/partials/help-box.html`, `layouts/partials/comments-archive.html`, `assets/css/post.css`, `assets/css/chroma.css` (generated with `hugo gen chromastyles --style=github-dark`, then the colours tuned to `#0E2731`)
- Modify: `hugo.toml` (`[markup.highlight] lineNos=false`)

**Interfaces:**
- Consumes: `data/comments/<key>.json` (Task 4), partials and i18n (Task 5).
- Produces: `help-box.html` → link to `(relLangURL "contacts/")?from=<urlquery .Title>`.

- [ ] **Step 1:** Post page: chip, date, minutes, title, a column of at most 72ch. `hl_lines` lines get a background in the topic colour at 20% (`.hl` in `chroma.css`, using `--topic-tint`).
- [ ] **Step 2:** At the end of the post: `help-box` in the topic's light tint, then `comments-archive`, shown only if data exists for the key. Nested replies, the heading "Comments from the old site", no forms. The Italian version shows a link "N comments in English" pointing to the EN page instead of the comments.
- [ ] **Step 3: Verification:**
  - `hugo server`; open `/how-to-shrink-raspberry-pi-backup-images/` (with comments), `/list-of-some-useful-openssl-commands/` (code), and an AI page with a test front matter (remove it afterwards).
  - Captures at 320/1440 px. Code blocks wider than the column scroll horizontally without widening the page.
  - `impeccable detect --json`.
- [ ] **Step 4: Commit** `feat: add post layout, code styling and comments archive`.

### Task 7: Static pages, contact form and FormSubmit

**Files:**
- Create: `content/about/index.en.md`, `content/projects/**` (from `projects/`), `content/personal/**`, `content/publications/index.en.md`, `content/sponsors/index.en.md`, `content/contacts/index.en.md` + `index.it.md`, `content/thanks/index.en.md` + `content/thanks/index.it.md` (`url: /it/grazie/`), `layouts/contacts/single.html`, `layouts/projects/single.html` (image + Flickr album as in `_layouts/project.html`), `layouts/404.html`, `content/tags/_index.md`

**Interfaces:**
- Consumes: help-box `?from=` (Task 6), comments-archive (also on pages with comments).

- [ ] **Step 1:** Port the pages, keeping their current URLs (`url:` in the front matter). Remove: the VAT number, the Facebook, Twitter and Google+ links in About and Contacts. Keep: address, phone, emails, map, CV. Sponsors stays out of the menu.
- [ ] **Step 2:** Form: `action="https://formsubmit.co/matteo.mattei@gmail.com"` (to be replaced with the alias after activation, see Step 4), `method="POST"`. Fields: `name`, `email`, `message`, hidden `_subject` = "matteomattei.com: <from or 'contact'>", `_template=table`, `_captcha=false`, `_honey` hidden by CSS, `_next` = absolute URL of the thank-you page in the same language.
  - A small inline script reads `from` with `URLSearchParams`, writes it with `textContent` into a "About: …" line and into the hidden `from` field.
  - Labels and errors in both languages. Native validation (`required`, `type=email`).
- [ ] **Step 3: Verification:**
  - With `hugo server`, open `/contacts/?from=Tips%20%26%20%22tricks%22%3F` and check that the text shows `Tips & "tricks"?` with no HTML interpreted. Try `?from=<img src=x onerror=alert(1)>` too: it must show as text.
  - Do **not** submit the form to FormSubmit without Matteo: the first submission sends the activation email.
- [ ] **Step 4:** Matteo submits a test from the local site, confirms the email from FormSubmit and passes on the alias. Replace the address in `action` with the alias.
- [ ] **Step 5: Commit** `feat: port static pages and add formsubmit contact form`.

### Task 8: Feeds, aliases and complete URL check

**Files:**
- Modify: `hugo.toml` (`[outputFormats]` `ATOM` with `baseName = "atom"`, `RSSFEED` with `baseName = "feed"`, `[outputs] home = ["html", "rss", "atom", "rssfeed"]` on EN only, IT `["html", "rss"]`), front matter aliases
- Create: `layouts/index.atom.xml`, `layouts/index.rssfeed.xml`

- [ ] **Step 1:** Feeds: `/atom.xml` (Atom, the last 10 EN posts, same format as today's `atom.xml`), `/feed.xml` (RSS 2.0 EN), `/it/index.xml` (RSS IT).
- [ ] **Step 2:** Aliases:
  - `/services/` → `/contacts/`
  - `/tags.html` → `/tags/`
  - `/feed.R.xml` → `/feed.xml` (alias page)
  - `/page2/`…`/page7/` → `/page/2/`…, generated from `legacy-urls.txt`
- [ ] **Step 3: Verification:** `hugo --gc --minify && tools/migrate/.venv/bin/python tools/migrate/check_urls.py _site tools/migrate/legacy-urls.txt` → exit 0, nothing missing. Validate `_site/atom.xml` and `_site/feed.xml` with `python3 -c "import xml.etree.ElementTree as E;E.parse('_site/atom.xml')"`.
- [ ] **Step 4: Commit** `feat: preserve legacy feeds and urls`.

### Task 9: Publishing workflow, deploy and Jekyll cleanup

**Files:**
- Create: `archetypes/posts/index.en.md`, `archetypes/posts/index.it.md`, `tools/migrate/check_translations.py`, `tools/migrate/tests/test_check_translations.py`, `tools/new-post.sh`
- Modify: `tools/deploy.sh`, `README.md`
- Delete (after Task 8 passes): `_config.yml`, `Gemfile`, `Gemfile.lock`, `_layouts/`, `_includes/`, `_posts/`, `_drafts/`, `index.html`, `atom.xml`, `feed.xml`, `feed.R.xml`, `sitemap.xml`, `tags.html`, `404.html`, `about/`, `contacts/`, `projects/`, `personal/`, `publications/`, `sponsors/`, `services/`, `.bundle/`, `vendor/`, `.jekyll-cache/`, `static/public/css/hyde*.css`

**Interfaces:**
- Produces: `check_translations.main(argv) -> int`. For every `content/posts/*/index.en.md`: the matching `index.it.md` exists, and the list of fenced code blocks (content plus language) is identical between the two files. Exit 1 with the differences on stderr.
- Produces: `tools/new-post.sh <slug> <topic>` → creates both files from the archetypes with the same date and `topic`.

- [ ] **Step 1: Failing tests:**
  - `test_missing_it_file_fails`
  - `test_identical_code_blocks_pass`
  - `test_translated_comment_in_code_fails`
  - `test_changed_ip_in_code_fails`
  - `test_dropped_code_block_fails`
  - `test_prose_differences_ignored`
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** PASS.
- [ ] **Step 5:** `deploy.sh`: `hugo --gc --minify && check_urls.py ... && rsync -v -rz --checksum --delete _site/ contabo:/var/www/vhosts/matteomattei.com/public_html/ && ssh contabo chown web5002:web5002 -R /var/www/vhosts/matteomattei.com/public_html/`. **Do not run it**: the deploy goes live only with Matteo's explicit OK.
- [ ] **Step 6:** Delete the Jekyll files, then `hugo --gc` + `check_urls` → still green. README: a short section "New post" (`tools/new-post.sh`, `hugo server -D`, `tools/deploy.sh`).
- [ ] **Step 7: Commit** `chore: remove jekyll and add publishing workflow`.

### Tasks 10–16: Language review (EN) and Italian translation of the old posts

Seven batches of 10 posts in chronological order (2008→2024): Task 10 = posts 1–10, … Task 16 = posts 61–70. The batches are independent of each other and can go in parallel once Task 9 is done.

**Files per batch:** modify the 10 `index.en.md` files, create the 10 `index.it.md` files, add a section to `docs/content-review-notes.md`.

**Rules (all batches):**
- EN: fix grammar, spelling, punctuation and unclear sentences. Keep the first person, the brevity and "Note:". Leave code, commands, file names, URLs and technical content untouched. Don't add paragraphs.
- When a correction would change the meaning (or the technical content looks wrong), don't apply it. Write it in `content-review-notes.md` (post, sentence, doubt).
- IT: translate the whole text with the same tone (Matteo's direct "I", "Nota:" for notes). Fenced code blocks are copied byte for byte, comments inside them included. Italian front matter: the `title` and `description` are translated, with `url: /it/<slug>/` and the same `date`, `topic` and `tags`.

- [ ] **Step 1:** Review the 10 EN files of the batch.
- [ ] **Step 2:** Write the 10 `index.it.md` files.
- [ ] **Step 3: Verification:** `check_translations.py content/posts` → no errors for the batch's posts (the others are still missing until their batch). `hugo` builds. Read two posts from the batch in IT and EN with `hugo server`.
- [ ] **Step 4:** `git diff --stat` and `git diff --word-diff` on the EN files, for Matteo.
- [ ] **Step 5: Commit** `docs(content): review and translate posts <n>-<m>`.

After Task 16: `check_translations.py content/posts` → exit 0 over all 70 posts, and `check_urls` is still green.
