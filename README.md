# lafabrique.ai

Personal tech blog. Built with Hugo (custom theme, no third-party theme), searched with Pagefind, deployed to Cloudflare Pages.

**Live**: https://lafabrique.ai

The visual identity (a "product range": one colour field, pictogram and number per post) is specified in `design/BRAND.md` (the branding guidelines), with exact values in `design/tokens.json` and the Hugo mechanics in `design/IMPLEMENTATION.md`. Those files are the source of truth for every template and style decision.

## Quick start

```bash
# Hugo extended (pinned in Taskfile.yml), Node (for npx), Python 3, https://taskfile.dev
task setup       # checks the Hugo version, creates .venv with PyYAML (diagram generator)
task serve       # http://localhost:1313, drafts included, no search
task build       # diagrams + hugo --minify + Pagefind index into public/
task cf:deploy   # PREVIEW deploy to Cloudflare Pages
```

Search only exists in a built site: after `task build`, serve `public/` (for example `python3 -m http.server -d public`).

## Deployment

**Platform**: Cloudflare Pages, project `lafabrique-ai`. Deploys are manual (`wrangler`, no git integration).

```bash
task cf:deploy        # preview deploy (branch other than main)
task cf:deploy:prod   # production (--branch=main), asks for confirmation
```

Production cutover is the author's decision. `static/_redirects` carries the old Material archive and category URLs.

## Structure

```
.
├── hugo.toml                  # site config: slug permalinks, goldmark unsafe, taxonomy
├── Taskfile.yml               # setup, serve, diagrams, build, cf:deploy
├── content/
│   ├── _index.md              # home (layout: layouts/_default/home.html)
│   ├── blog/                  # posts: YYYY-MM-DD-slug.md, URL is /blog/<slug>/
│   │   └── *.diagram.yaml, *.ns.yaml, *.chart.yaml   # figure specs, next to the post that uses them
│   └── family/_content.gotmpl # generates /family/<key>/ pages from data/families.yaml
├── data/
│   ├── families.yaml          # the seven families: colours, labels, categories, pictograms
│   └── keys/                  # identification keys for the key shortcode
├── layouts/                   # theme: baseof, home, blog, family, partials, render hooks, shortcodes
├── assets/                    # css/main.css, js/main.js
│   └── diagrams/
│       ├── drawn/             # hand-made SVGs, maintained by hand
│       └── generated/         # written by `task diagrams`, do not edit
├── static/                    # fonts, favicon, robots.txt, _redirects, assets/images/<post>/
├── tools/
│   ├── excalidraw2svg.py      # Excalidraw scene to house-style SVG
│   ├── lfdiagram.py           # YAML spec to SVG (style A diagrams)
│   ├── lfns.py                # YAML spec to animated north/south flow SVG (one tenant, one figure)
│   ├── lfchart.py             # YAML spec to chart SVG (bars, climb, grid, timeline)
│   ├── lfharness.py           # animated harness scene, run by hand into assets/diagrams/drawn/
│   ├── lflora.py              # animated LoRA scene, run by hand into assets/diagrams/drawn/
│   ├── lfsftgrpo.py           # animated SFT vs GRPO scene, run by hand into assets/diagrams/drawn/
│   ├── lfprecision.py         # animated 4-bit vs bf16 adapter scene, run by hand into assets/diagrams/drawn/
│   ├── lfgroup.py             # animated GRPO group scene, run by hand into assets/diagrams/drawn/
│   ├── lfleak.py              # animated evaluation leak scene, run by hand into assets/diagrams/drawn/
│   ├── lfscene.py             # shared helpers of the newer animated scenes
│   ├── lfhover.py             # shared: hover or tap a step header to see that step alone
│   ├── lftrace.py             # animated replay of a training conversation, run by hand into assets/diagrams/drawn/
│   ├── lfprune.py, lfgate.py, lfstale.py, lfagent.py  # scenes of series post 4
│   ├── lfmoe.py, lfquant.py, lfwatch.py  # scenes of series post 3, run by hand into assets/diagrams/drawn/
│   ├── llmk8s_data.py         # chart specs of the Live, Die, Repeat series, from ../llm-k8s run data
│   ├── mkdocs2hugo.py         # one-shot MkDocs to Hugo post converter (see below)
│   ├── check-tokens.py        # design/tokens.json vs CSS and families.yaml
│   ├── check-links.py         # internal links and anchors of a built site
│   ├── url-parity.py          # live sitemap vs build comparison
│   └── url-parity.txt         # last parity report
├── design/                    # branding guidelines: identity spec, reference prototypes (never published)
│   ├── diagram-sources/       # editable sources and superseded diagrams
│   └── reference/             # approved HTML prototypes and type specimen
├── notes/
│   └── lab-notes/             # raw lab output behind the Kube-OVN posts
└── .ai/                       # AI assistant guidelines
```

## Writing a post

Create `content/blog/YYYY-MM-DD-slug.md`. The URL comes from `slug`, which is the title lowercased with spaces turned into hyphens (this is how the old Material site derived URLs; keep it for old posts, pick a clean slug for new ones).

```yaml
---
date: 2026-12-01
title: "Title that states what the post does"
slug: "title-that-states-what-the-post-does"
description: "One or two sentences. Used as the lede and for SEO."
categories: [Kubernetes, Networking]
authors: [coulof]
# draft: true            # excluded from production builds
# family: net            # main topic, overrides the category mapping
# subtopic: Kube-OVN     # shown on cards and in the strip; data/subtopics.yaml can also file it under another topic
# callouts:              # optional, max 3, figures that appear in the text
#   - {value: "3", label: "nodes, upgraded one at a time"}
# spec:                  # optional rail card
#   - {k: Cluster, v: "3 SL Micro 6.1 nodes, K3s"}
---

Intro paragraph(s).

<!--more-->

## First section
```

Do not repeat the title as an H1: the template renders it. Use `<!--more-->` (exact form) to end the summary.

### Family

The family (colour, pictogram, label) comes from `categories`, first match in the order of `data/families.yaml`: AI, Networking, Virtualization (Harvester, Virtualization, Disaster Recovery), Storage (Storage, Dell), Linux (Linux, SUSE), Tools (Tools, Development, DevOps, Ansible, Announcements), then Kubernetes as default. Set `family:` to override.

The post number (`No. 038`) is computed at build time by publication order among non-draft posts. It is never stored.

### Markdown specifics

| Need | Write |
|---|---|
| Note, tip, warning | GitHub alert: `> [!NOTE] Title` then `> body` |
| Collapsible block | `{{< details title="..." >}}…{{< /details >}}` |
| Figure with `Fig. N` caption | `![Caption text](/assets/images/<post>/file.png)` alone in its paragraph |
| Video with `Film N` caption | `{{< video src="..." poster="..." caption="..." >}}` (`loop=true` for a short decorative loop) |
| Diagram | `{{< diagram "name" "Caption" >}}`, spec in `content/blog/name.diagram.yaml` |
| Decision key | `{{< key "name" >}}`, rows in `data/keys/name.yaml` |
| Link to another post | `[text]({{< relref "YYYY-MM-DD-slug.md" >}})` |

Images and inlined diagrams in a post open in a lightbox on click (Enter on keyboard, Esc to close); images wrapped in a link are left alone.

External links open in a new tab and get a `↗` marker automatically; do not add icons or `{target=...}`. Emoji are stripped from displayed titles only.

### Diagrams

Write `content/blog/<name>.diagram.yaml` (see `content/blog/kube-ovn-gateways.diagram.yaml`), run `task diagrams` (also part of `task build` and `task serve`), commit the generated `assets/diagrams/generated/<name>.svg`.

North/south flow figures (a client, a gateway, a router, a VM, with the packet rewritten on the way) use `tools/lfns.py` instead: write `content/blog/<name>.ns.yaml` (see `kube-ovn-vpc-ns-nat.ns.yaml`; `file:` names the output) and run `task diagrams`.

Hand-drawn diagrams (Excalidraw or by hand) go in `assets/diagrams/drawn/<name>.svg` and use the same `{{< diagram "name" "Caption" >}}` shortcode. Use CSS variables with hex fallbacks (see an existing file) so they follow dark mode. Names must be unique across `drawn/` and `generated/`. Keep editable sources and old versions in `design/diagram-sources/`, never in `static/`.

### Images

Store in `static/assets/images/<post-directory>/` and reference as `/assets/images/<post-directory>/file.png`.

Some files there are referenced by no post on purpose: they keep URLs of the old MkDocs site working for links from other sites (for example `kvovn-topo/*.svg`, `bgp-harvester/*.png`, `favicon.*`). Do not delete them as orphans.

### Writing style

- American English
- No em dashes (use commas, colons, or split sentences)
- French punctuation everywhere (space before : ; ! ?), not inside code, URLs or YAML
- Active voice, concise sentences
- See `.ai/BLOG_QUALITY_GUIDELINES.md` for full guidelines

## Migration from MkDocs

The site moved from MkDocs Material (end of life 2026-11-05) to Hugo. `tools/mkdocs2hugo.py` converted the posts; it reads the old `docs/blog/posts/*.md`, which now only exist in git history (last commit with MkDocs sources: the one before "hugo: remove MkDocs sources"). To re-run it, check those files out into a scratch directory and pass `--src`/`--dst`.

`tools/url-parity.txt` records that every live post URL exists in the Hugo build.

The old weekly hero-banner cron (`tools/hero-gen/weekly-refresh.sh`) is retired. **It must be disabled on the build machine (`bestcow`)**, otherwise it will keep generating banners and committing them.

## Infrastructure

- **DNS**: Cloudflare (nameservers)
- **Hosting**: Cloudflare Pages (direct upload via wrangler, no git integration)
- **Domain**: lafabrique.ai
- **Source**: GitHub (coulof/lafabrique.ai)
- **Build machine**: bestcow (openSUSE Leap)

## Important notes

- **No Git LFS.** Images are stored as regular files in git. Do not enable LFS.
- **No auto-deploy.** Cloudflare Pages is not connected to GitHub. Deploys are manual via `task cf:deploy`.
- Toolchain is pinned in `Taskfile.yml` (Hugo extended, Pagefind, Node). Bump deliberately.
