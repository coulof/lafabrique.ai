> **Done (2026-11).** The migration is complete and the MkDocs sources are removed. Kept for history; the current rules are in `README.md`, `.ai/CLAUDE.md` and `design/VISUAL_IDENTITY.md`.

# Brief: migrate lafabrique.ai from MkDocs Material to Hugo

You are migrating the personal blog at https://lafabrique.ai (repo `coulof/lafabrique.ai`) from MkDocs Material to Hugo, and applying a new visual identity at the same time.

Read these first, in order:

1. `VISUAL_IDENTITY.md`: the design spec. It is the source of truth for every template and style decision.
2. `reference/*.html`: approved prototypes. Open them in a browser. `range.html` is the homepage, `post.html` is a full post page, `diagram-studies.html` shows the diagram styles, `type-specimen.html` shows the type choice (Geist + Geist Mono).
3. The repo's own `README.md` and `.ai/` folder: current build, deploy and writing rules.

## Why Hugo

Material for MkDocs reached end of life on 2026-11-05. The new design throws away the Material theme anyway, so the migration and the redesign happen together. Hugo was already the planned target (see the repo README).

## Ground rules

- Work on a branch `hugo-migration`. Commit per phase with clear messages. Open a PR at the end.
- **Do not deploy to production.** Preview deploys only (`wrangler pages deploy` without `--branch=main`). The author approves cutover.
- Do not delete the MkDocs files until URL parity is proven (phase 7). Then remove them in a separate commit.
- No Git LFS. Images stay as regular files.
- Do not rewrite post content. Only mechanical syntax conversion. If a post needs a judgement call, list it in the PR description instead of editing it.
- Pin versions: Hugo extended (latest stable at the time you start), Pagefind, Node. Record them in `Taskfile.yml`.

## Current state (facts)

- MkDocs 1.x + Material, blog plugin. Config in `mkdocs.yml`.
- 38 published posts in `docs/blog/posts/YYYY-MM-DD-slug.md`. Front matter: `date`, `authors`, `categories`, `title`, `description` (missing on about 30 older posts), sometimes `draft`.
- Live post URLs: `/blog/<slug>/`, where `<slug>` is **derived from the title** by Material (Python-Markdown `toc.slugify`: NFKD, drop non-word chars, lowercase, spaces and hyphens become `-`). It is not the filename. Example: `/blog/patching-and-upgrading-sl-micro-from-rancher/`.
- Material also serves `/blog/archive/<year>/` and `/blog/category/<name>/`.
- Other pages: `docs/index.md` (home), `docs/resume.md` (not in nav, keep at `/resume/`), `docs/robots.txt`, `docs/BingSiteAuth.xml`.
- Images and videos: `docs/assets/images/<post-dir>/...`, referenced from posts as `../../assets/images/...`.
- Nav has external links: Chat my Resume (HuggingFace), kvtools, Live Poll, GIA, Pastebin.
- Deploy: `task cf:deploy` → `mkdocs build` → `npx wrangler pages deploy site/` to the Cloudflare Pages project `lafabrique-ai`. Cloudflare is not connected to GitHub; deploys are manual.
- To retire: `overrides/`, `docs/stylesheets/extra.css`, `docs/javascripts/extra.js`, `docs/assets/theme-config.json`, `tools/hero-gen/` and its weekly cron, `docs/assets/images/banner/`, root `1.png`, `2.png`, `3.png`.

### MkDocs-specific syntax found in posts

| Syntax | Occurrences | Conversion |
|---|---|---|
| `<!-- more -->` | 37 files | `<!--more-->` (Hugo needs the exact form) |
| `:material-*:`, `:simple-*:` icons | 263 hits, 31 files | Remove, including the space before them |
| `{target="_blank"}` | 56 hits, 5 files | Remove; the link render hook handles external links |
| `!!! type "Title"` + indented body | 25, 17 files | GitHub alert: `> [!TYPE] Title` then `> ` + body, de-indented |
| `??? type "Title"` (details) | 1 | `{{< details title="..." >}}…{{< /details >}}` shortcode |
| `../../assets/images/...` | 67, 20 files | `/assets/images/...` (files moved to `static/assets/images/`) |
| Links to other posts as `YYYY-MM-DD-slug.md` | a few | `{{< relref "YYYY-MM-DD-slug.md" >}}` |
| Raw `<video>` HTML | several | Keep. Goldmark `unsafe = true` |
| First `# H1` equal to the title | most posts | Remove (the template renders the title) |

`tools/convert_post_prototype.py` already does most of this for one post (it renders HTML directly). Reuse its regexes in your converter, but output Markdown for Hugo.

## Phases

### Phase 1 — Scaffold

- `hugo new site` structure at the repo root (or `site/` if cleaner; decide and document). Content in `content/blog/`, home in `content/_index.md`, resume in `content/resume.md`.
- `hugo.toml` essentials:
  - `baseURL = "https://lafabrique.ai/"`
  - `[permalinks] blog = "/blog/:slug/"`
  - `[markup.goldmark.renderer] unsafe = true`
  - `[markup.highlight] noClasses = false` (style with CSS classes per `VISUAL_IDENTITY.md`)
  - `[taxonomies] category = "categories"`
  - Summary via `<!--more-->`
  - RSS for home and `/blog/`.
- No third-party theme. Build the theme in `layouts/` and `assets/`.
- Fonts: self-host Geist and Geist Mono woff2 (latin + latin-ext) in `static/fonts/`.

### Phase 2 — Content conversion

Write `tools/mkdocs2hugo.py` (keep it in the repo; it must be re-runnable on the original files):

1. Read each `docs/blog/posts/*.md`.
2. Front matter: keep `date`, `title`, `description`, `categories`, `authors`, `draft`. Add `slug:` computed with the exact Material algorithm. Keep `description` empty if missing; do not invent text.
3. Body: apply the conversion table above.
4. Write to `content/blog/<same filename>.md`.
5. Print a report: per file, the counts of each conversion plus anything it could not convert.

Move `docs/assets/images/` to `static/assets/images/`. Move `robots.txt` and `BingSiteAuth.xml` to `static/`.

### Phase 3 — Data and helpers

- `data/families.yaml`: the seven families from `VISUAL_IDENTITY.md` §3 (key, English, French, field, on-field colour, category list, pictogram SVG). Order equals resolution priority.
- Partial `family.html`: returns the family for a page (front matter `family:` first, then the first category match, default `k8s`).
- Partial `number.html`: the post's number (`No. 038`), by publication order among non-draft posts, oldest = 001.
- Partial `pictogram.html`: inline SVG from the data file.

### Phase 4 — Templates

Follow `VISUAL_IDENTITY.md` §5–6 and match the prototypes.

- `baseof.html`: masthead (logo, nav, Find field), footer.
- `home.html`: headline, stats strip, shelf (9 latest: 1 big + 8 small), range (7 families with counts), index (all posts).
- `blog/single.html`: family band, optional hero media, sticky rail (contents + optional spec), article, callouts before first H2 when `callouts:` exists, "Next in the range" (two cards).
- `blog/list.html` and `categories` taxonomy pages: index rows.
- Family pages: `/family/<key>/` listing that family's posts (use the range buttons on home to link here).
- Render hooks:
  - `render-link.html`: external links get `target="_blank" rel="noopener"` and a `↗` marker; internal links unchanged.
  - `render-image.html`: `<figure>` with numbered `Fig. N` caption from the alt or title text.
  - `render-codeblock.html`: caption strip (language, line count, Copy button), ligatures off.
  - `render-blockquote.html`: GitHub alerts → note component.
  - `render-heading.html`: anchor ids (used by the contents rail).
- Shortcodes: `details`, `video` (poster + caption `Film N`), `diagram` (inlines a generated SVG), `key` (decision key from YAML, style C).
- Strip emoji from displayed titles only.
- Accessibility and responsiveness per §5 and §11 of the identity file. Test at 360px, 768px, 1280px.

### Phase 5 — Diagrams

- Copy `tools/lfdiagram.py` into the repo. Diagram specs live next to posts as `<name>.diagram.yaml`.
- Taskfile task `diagrams`: regenerate every `*.diagram.yaml` to SVG in `assets/diagrams/`.
- `{{< diagram "name" >}}` inlines the SVG (not as `<img>`, so dark mode works) inside a numbered figure.
- Do not convert existing raster images. The Kube-OVN example (`tools/kubeovn-gateways.yaml`) is the acceptance test: it must render like study A in `reference/diagram-studies.html`.

### Phase 6 — Search

- Pagefind runs after `hugo`: `npx pagefind --site public`.
- Index only post bodies and titles (`data-pagefind-body` on the article).
- The Find field in the masthead opens Pagefind results styled as index rows. `/` focuses it.

### Phase 7 — URL parity and redirects

1. Fetch `https://lafabrique.ai/sitemap.xml`, extract every URL.
2. Build Hugo, extract URLs from `public/sitemap.xml`.
3. Every live `/blog/<slug>/` URL must exist in the new build. Zero misses for posts. Fix slugs, not redirects, for posts.
4. Write `static/_redirects` (Cloudflare Pages format) for everything else:
   - `/blog/archive/*` → `/blog/` (301)
   - `/blog/category/<name>/` → the matching family page or `/blog/` (301)
   - anything else in the live sitemap without a new home.
5. Commit the parity report (`tools/url-parity.txt`).

### Phase 8 — Build, deploy, docs

- `Taskfile.yml`: `setup`, `serve` (`hugo server`), `diagrams`, `build` (`task diagrams && hugo --minify && npx pagefind --site public`), `cf:deploy` (preview: `npx wrangler pages deploy public/ --project-name lafabrique-ai`), `cf:deploy:prod` (adds `--branch=main`, **do not run it**).
- Remove the hero-gen tasks and document that the weekly cron must be disabled on the build machine (`bestcow`). Do not touch that machine yourself.
- Update `README.md` (structure, commands, new post template with optional `family`, `callouts`, `spec`) and `.ai/CLAUDE.md`.
- New post template:

```yaml
---
date: 2026-12-01
title: "Title that states what the post does"
description: "One or two sentences. Used as the lede and for SEO."
categories: [Kubernetes, Networking]
authors: [coulof]
# family: net            # optional override
# callouts:              # optional, max 3, figures from the text
#   - {value: "3", label: "nodes, upgraded one at a time"}
# spec:                  # optional rail card
#   - {k: Cluster, v: "3 SL Micro 6.1 nodes, K3s"}
---
```

### Phase 9 — QA (do all, report results in the PR)

- [ ] Every post builds, no Hugo warnings.
- [ ] URL parity: 0 missing post URLs.
- [ ] Visual check against the prototypes for: home, `patching-and-upgrading-sl-micro-from-rancher` (videos, code, table, note), `following-a-packet-through-ovn-on-kubevirt` (images, long code), `blackwell-gpus-for-local-llms...` (tables, numbers), one 2020 post with no description.
- [ ] Light and dark mode on all of the above.
- [ ] No horizontal overflow at 360px.
- [ ] Link check (lychee or htmltest): no broken internal links.
- [ ] Lighthouse: accessibility ≥ 95, performance ≥ 90 on home and one long post.
- [ ] RSS validates.
- [ ] Pagefind finds "ovn", "harvester", "powerflex".
- [ ] Preview deploy URL in the PR description.

## Out of scope

- The terminal-style homepage (`reference/terminal-homepage.html`): a possible later enhancement.
- Re-tagging posts to rebalance families.
- Redrawing existing diagrams or images.
- Changing any post's wording.

## Open questions to surface in the PR (do not decide alone)

1. Keep the space before colons in English posts or not.
2. Which posts should get `callouts` and `spec` (none are set by the migration).
3. Whether to delete `docs/assets/images/banner/` and the root PNGs from history or just from the tree.
