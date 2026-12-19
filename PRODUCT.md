# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary: readers who are technical practitioners: Linux sysadmins, developers, and people adopting AI tools in their own work. Most arrive from a search engine or a shared link while trying to solve a concrete problem, often with a terminal open beside the article. They want to copy a working command or config and understand why it works.

Secondary: a reader who needs hands-on help after reading (a small company or a professional with a server, a script or an AI integration to sort out). For them the site's job is to make writing to Matteo directly easy.

## Product Purpose

Matteo Mattei's personal website and technical blog (matteomattei.com, online since 2006). It publishes practical guides on Linux system administration, programming, and AI, with a target of one new post per week. Success means steady readership and returning readers, plus the occasional direct contact from someone who needs help.

## Positioning

The guides come from twenty years of running real servers and writing real software. They are written by the person who used them, command by command. They skip theory and marketing and show what was actually typed, in order, with the gotchas noted.

## Operating Context

- Posts are Markdown files with YAML front matter (title, description, permalink, categories). There are 70 posts from 2008 to 2024, each in English and Italian.
- Everything is bilingual: all 70 posts and every page exist in English and Italian, and new posts are published in both languages.
- The site is built locally and deployed with `tools/deploy.sh` to Matteo's own server (Contabo). It is not hosted on GitHub Pages.
- There are also Projects, About (with CV), and Personal (hobbies, family, trips, part of it in Italian) sections.

## Capabilities and Constraints

- Generator: currently Jekyll 4.4 with kramdown/GFM and Rouge highlighting. Whether to stay on Jekyll is an **open decision**.
- Existing post permalinks (e.g. `/full-web-server-setup-with-debian-12-bookworm/`) must keep working.
- The site must have a contact form that delivers the message to Matteo personally. The form must not mention any company.
- The Services page is removed.
- The VAT number is removed from the site. Matteo has no VAT number of his own.
- Personal data stays: postal address, phone, emails, map on the contact page, CV, and personal pages. This is a personal site and that is Matteo's explicit choice.
- Twitter, Facebook, and Google+ links are outdated. Which social links to keep is **undecided**.
- Taxonomy: the three main topics are Linux (sysadmin), Programming, and AI. The old posts carry more granular categories (linux, server, php, mysql, python, security…).

## Brand Commitments

- Name: Matteo Mattei. Domain: matteomattei.com.
- Voice (from the existing posts): first person, direct, practical, and brief. A short intro sentence is followed by numbered or bulleted steps with code blocks, and side notes are introduced with "Note:". Example: "Just a brief description of what you need and the actual command, no more!"
- Existing assets: photos of Matteo (`public/site_images/matteo_*.jpg`), a professional portrait (`public/logo_professtional.jpg`), and the CV in PDF and Markdown.

## Evidence on Hand

- 70 real posts in `_posts/`, ten project pages in `projects/`, and the CV in `public/`.
- There are no testimonials, client logos, or readership numbers. Do not invent them.

## Product Principles

1. Reading and copying code come first. Every design choice serves someone following a guide step by step.
2. Make it personal, not corporate: one person's notebook, signed by name.
3. Make publishing weekly cheap. A new post is one Markdown file per language, with nothing else to touch.
4. Keep help to a direct, human conversation: an inviting form, no sales funnel.
