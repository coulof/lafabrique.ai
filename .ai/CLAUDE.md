# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

Personal blog at https://lafabrique.ai. Hugo (extended) with a custom theme, Pagefind search, Cloudflare Pages hosting. Migrated from MkDocs Material in 2026-11. The design source of truth is `design/BRAND.md` (rules), `design/tokens.json` (values) and `design/IMPLEMENTATION.md` (Hugo mechanics); where a prototype in `design/reference/` disagrees, they win. Run `python3 tools/check-tokens.py` after touching colours.

## Commands

```bash
task setup       # check Hugo version, create .venv (PyYAML for the diagram generator)
task serve       # hugo server -D
task diagrams    # content/**/*.diagram.yaml -> assets/diagrams/generated/*.svg
task build       # diagrams + hugo --minify + pagefind into public/
task cf:deploy   # PREVIEW deploy. Never run cf:deploy:prod without the author's approval.
```

Versions (Hugo, Pagefind, Node) are pinned in `Taskfile.yml`.

## Architecture

- `content/blog/YYYY-MM-DD-slug.md`: posts. URL is `/blog/<slug>/` from the `slug` front matter. Old posts keep the slug Material derived from the title (changing one breaks a live URL; `tools/url-parity.txt`).
- `data/families.yaml`: seven families (colour, label, categories, pictogram). Order is resolution priority. `layouts/partials/family.html` resolves a page's family; `number.html` computes `No. 0NN` by publication order.
- `layouts/`: `_default/baseof.html`, `_default/home.html`, `blog/single.html` (band, rail, article, next), `family/single.html`, partials, `_default/_markup/render-*.html` hooks (link, image, codeblock, blockquote, heading), shortcodes (`details`, `video`, `diagram`, `key`).
- `assets/diagrams/drawn/` (hand-made) and `assets/diagrams/generated/` (from `task diagrams`): inlined by the `diagram` shortcode. Superseded sources live in `design/diagram-sources/`. `static/assets/images/` is for screenshots, photos and charts only.
- `assets/css/main.css`, `assets/js/main.js`: all styling and behaviour. No framework, no theme.
- `static/`: fonts (self-hosted Geist), images under `static/assets/images/<post>/`, `_redirects`, `robots.txt`.

## Rules

- Never change a post's wording as part of a theme or tooling change. Mechanical syntax conversion only.
- Colour, type and component rules come from the identity file: no gradients, no shadows, two font weights, family colour as field or accent only, no warm neutrals.
- Do not add third-party themes, JS frameworks or runtime requests to external font or script hosts.
- Posts must not overflow horizontally at 360px. Wide tables and diagrams scroll inside their own container.
- Do not deploy to production, and do not enable Git LFS.
- Writing rules for posts: `.ai/BLOG_QUALITY_GUIDELINES.md`.

`.ai/instructions.md` is the original MkDocs brief and is kept for history only.
