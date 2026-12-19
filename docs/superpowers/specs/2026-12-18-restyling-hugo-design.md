# Restyling of matteomattei.com and migration to Hugo: design

Date: 2026-12-18 · Status: approved by Matteo on 2026-12-18 (decisions marked *builder's call* are proposals he can still change)

## Intent

matteomattei.com is Matteo Mattei's personal site and blog, online since 2006, with 70 posts in English from 2008 to 2024. Matteo wants to start posting again, about **once a week**, on Linux system administration, programming and AI, and to publish every new post in **both English and Italian**.

Today the site looks dated (the Hyde theme from 2013). Its personality is still worth keeping: the petrol-blue block, the name in Abril Fatface with red initials, and the round photo. The goal is to keep that personality, make the site lighter and more colourful, and make weekly bilingual publishing cheap.

The audience is mostly readers who arrive from a search engine with a concrete problem and a terminal open. Sometimes one of them needs hands-on help and writes to Matteo directly. Product truth is in `PRODUCT.md`.

## Goals

- A new look that evolves the current identity (details under "Visual design").
- Migration from Jekyll 4.4 to **Hugo**, with all 70 old posts and their current URLs preserved.
- Bilingual site: interface in IT and EN, and every post in both languages.
- **The 70 old posts**: the English text gets a language review (grammar, spelling, clarity), keeping Matteo's voice and leaving commands, code and technical content untouched. Each post gets an Italian translation (`index.it.md`) in the same direct style. Outdated content is not updated: a 2010 post stays a 2010 post. Where a correction would change the meaning, it is flagged to Matteo instead of applied.
- Publishing a new post means writing two Markdown files (IT and EN) and running deploy. Nothing else to touch.
- A contact form via **FormSubmit** delivering to **matteo.mattei@gmail.com**, plus a "Need help with this?" box at the end of every post that leads to it.
- Three main topics: Linux, Programming, AI, each with its own colour.

## Non-goals

- Updating the technical content of the old posts (versions, deprecated commands).
- A dark theme.
- New comment systems, newsletters, analytics.
- Writing the new articles. That is a separate project, done after this one.

## Anti-goals (failures even if everything technically works)

- An anonymous or "dull" site. Matteo rejected four directions that dropped the petrol, the red initials and the photo. Those three elements stay recognizable.
- Broken old URLs: links from Google and other sites must keep working.
- Steering requests for help to a company. The form, the help box and the contact page never mention a company: help goes through a personal conversation. (About and the CV can still name employers and clients as they do today.)
- A site heavier than today's: no ShareThis, no external scripts beyond what is listed here.

## Constraints

- Deployed on Matteo's own server (Contabo) with rsync, as in `tools/deploy.sh`. It is not hosted on GitHub Pages.
- Remove the VAT number from the whole site. Matteo has no VAT number of his own.
- Personal data stays where it is (address, phone, emails, map, CV, personal pages). This is Matteo's explicit choice.
- Remove the Services page.

## Approaches considered

| Approach | Pros | Cons |
|---|---|---|
| Stay on Jekyll | Posts and Gists work as they are, and deploy doesn't change | Bilingual support needs a plugin (jekyll-polyglot) or translations linked by hand, and Ruby/bundler must still be maintained |
| **Hugo (chosen)** | Native multilingual (`index.it.md`/`index.en.md` side by side, translations linked automatically), a single binary, near-instant builds | One-off migration: templates to rewrite (needed anyway for the redesign) and 31 Gists to convert |
| Astro | Modern, with interactive components | Brings in Node/npm, which is overkill for a blog of text guides |

Matteo picked Hugo because the deciding requirement is weekly bilingual publishing.

## Visual design (decided by Matteo)

Proposal **"C: colour per topic"** with **B's top masthead**. The reference mockup is `.impeccable/mocks/evolve/evoluzioni.html` (sections B and C).

- **Masthead at the top**, full width: round photo with a red ring (`public/site_images/matteo_5.jpg`), the name "Matteo Mattei" in **Abril Fatface** with the initial **M**s in red, a one-line bio, the menu (Blog, Projects, About, Personal, Contacts) and the IT/EN switch. The active menu item is marked by a red line underneath.
- **The masthead colour depends on the topic of the page**:
  - Linux and the generic pages (home, archive, about…): petrol `#033649`
  - AI: plum `#3A1F4D`
  - Programming: deep blue `#1B2A5C`
- **Topic chips** (bright colours on a light background): Linux amber `#F2A541`, Programming turquoise `#3BB4C1`, AI pink `#E86A92`. They appear next to the date on every post and in the filters on the home page (All / Linux / Programming / AI).
- **Text**: Source Sans 3 for body and headings, JetBrains Mono for code. Abril Fatface for the name only. Fonts are self-hosted (no Google Fonts at runtime).
- **Code**: dark block (`#0E2731`) with syntax colours consistent with the palette. Lines marked with `{hl_lines=[…]}` get a highlighter in the topic's colour. This is the way to point out "the line that matters".
- **Home**: the latest post highlighted at the top (*builder's call*: no "next post" box with a future date, which would go stale the first week a post is skipped), then the list of posts with chip, date, reading time, title and description. A sidebar holds the "Need help?" box (red button "Write to me") and "One post a week" (RSS link).
- **End of every post**: the "Need help with this?" box in the topic's light tint, with a "Write to me" button that leads to the contact page.
- Light background, generous spacing, readable column (about 65–75 characters), responsive down to 320px.

## Content and URLs

- Old posts: `content/posts/<slug>/index.en.md` (English, reviewed) with `url:` equal to today's permalink (e.g. `/full-web-server-setup-with-debian-12-bookworm/`), plus `index.it.md` (Italian translation) at `/it/<same-slug>/`.
- New posts: page bundle `content/posts/<slug>/index.en.md` + `index.it.md`. The English one lives at `/<slug>/`, the Italian one at `/it/<slug>/`.
- English is the default language and has no `/en/` prefix. Italian lives under `/it/`.
- Front matter for new posts: `title`, `description`, `date`, `topic` (`linux` | `programming` | `ai`), `tags`, plus `translationKey` if the slugs differ. A Hugo archetype prepares both files.
- Topic of old posts: assigned by migration from their current categories. Linux by default (system, server, network, security categories), Programming when the dominant category is a language (php, python, nodejs, javascript, c, qt…). Matteo reviews the resulting table before it's final.
- Since every post will have its translation, the Italian lists show Italian posts only. (If a post is ever without a translation, it appears marked "EN".)
- The 31 `{% gist %}` tags (in 24 posts) become normal code blocks, with the content copied from the Gists.
- Pages to carry over: About (with the CV in `public/`), Projects (ten pages), Personal (beekeeping, family, trips), Contacts, Tags, 404.
- Services is removed. `/services/` redirects to `/contacts/`.
- Feeds: `/atom.xml` (Atom) and `/feed.xml` (RSS) stay at the same URLs with the English content, as today. The Italian feed is `/it/index.xml`, with the Italian posts only. `/feed.R.xml` (feed for the "R" category) redirects to `/feed.xml`. Plus `sitemap.xml` and `robots.txt`.
- *Builder's call*: the home and lists are paginated. The topic filters are links to taxonomy pages (`/topics/linux/`, `/it/topics/linux/`…), not JavaScript filters. The Tags page stays for the fine-grained tags.
- *Builder's call*: secondary old URLs are kept with Hugo `aliases` (meta-refresh pages, no changes to the nginx config). This covers `/page2/`… → `/page/2/`, `/tags.html` → `/tags/`, `/services/` → `/contacts/`, and `/feed.R.xml`. The Projects and Personal subpages keep their current URLs.
- *Builder's call*: `/sponsors/` and `/publications/` are carried over as they are, at the same URLs. Sponsors stays out of the menu, as it is today.
- *Builder's call*: the interface (menu, labels, dates, help box) is in both languages. Of the static pages, only Contacts, the thank-you page and 404 get an Italian version. About, Projects and Personal stay as they are (Personal is already partly in Italian). On a page with no translation, the IT/EN switch leads to the home of the other language.

## Contact form

- Contacts page: today's data stays, with the form added.
- Form via **FormSubmit** (`https://formsubmit.co/`). On the first submission, FormSubmit sends a confirmation email to matteo.mattei@gmail.com: Matteo clicks it. After activation, FormSubmit provides a random alias to put in `action` instead of the plain address, so it isn't exposed in the HTML. Use the alias.
- Fields: name, email, message. Optional hidden field with the title of the source post when the reader arrives from "Need help with this?" (e.g. `/contacts/?from=<post title>`).
- FormSubmit options: `_subject` with the post title, `_template=table`, `_captcha=false` plus a `_honey` honeypot field, and `_next` pointing to a thank-you page on the site.

## Deploy and workflow

- `tools/deploy.sh`: `hugo --minify` followed by today's rsync and chown, without yui-compressor.
- Remove ShareThis (banner and side buttons).
- New post: `hugo new posts/<slug>/index.en.md` (and `.it.md`), write, run `hugo server` to check, then `tools/deploy.sh`.

## Left to the builder

- Hugo theme structure, partials, and how to apply the topic colour to the masthead.
- The Chroma highlighting theme, consistent with the palette.
- Script and details for migrating front matter and Gists.
- How to verify: Hugo build without errors, a check that all 70 old URLs and the feeds exist in the output, captures at 320/768/1440 px, contrast ≥ 4.5:1.

## Open decisions (Matteo's)

- ~~Disqus comments~~ **decided: static archive**. There are 406 comments in 37 posts (public Disqus counts, 2026-12-18). The export is already in `.private/disqus-export.xml.gz`, which is ignored by git: it also contains deleted and spam comments, and it must never be committed or published. Only the visible comments go into the generated data (not deleted, not spam: about 449 out of 740), with name, date, sanitised text and parent. No usernames or other metadata. The comments stay on the English version of the post, and the Italian version links to them. The migration turns it into per-post data, and the template shows it at the end of the post as a read-only archive ("Comments from the old site"): author, date, text, with replies nested and the HTML sanitised. No Disqus scripts. New questions go through "Need help with this?". Isso (SQLite, self-hosted) can be added later from the same export.
- ~~Social links~~ **decided**: LinkedIn, GitHub and RSS only. Facebook and X are removed for now (also from About and Contacts) and may come back later.
