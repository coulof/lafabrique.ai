# la fabrique: Hugo implementation

How the Hugo site applies `BRAND.md`. Read `BRAND.md` first; this file only covers site mechanics. Values come from `tokens.json`, and `python3 tools/check-tokens.py` verifies that `assets/css/main.css` and `data/families.yaml` still match it. Where this file and the code disagree, fix one of them in the same change.

## Where it lives in code

| Concern | File |
|---|---|
| Tokens, type, components | `assets/css/main.css` (neutrals via `light-dark()`, `--petrol`, `--rule`, fonts) |
| Family colours, labels, pictograms | `data/families.yaml`, `layouts/partials/pictogram.html` |
| Masthead, strip, package, index | `layouts/partials/` |
| Fonts (self-hosted) | `static/fonts/` (Geist and Geist Mono, latin and latin-ext woff2) |
| Favicon, logo | `static/favicon.svg` (inline `prefers-color-scheme`), logo inline in `layouts/partials/masthead.html` |
| Diagram and chart generators | `tools/lf*.py`, run by `task diagrams` |
| Published figures | `assets/diagrams/{generated,drawn}/` |
| Search | Pagefind, built by `task build` |

`static/assets/images/favicon.*` are kept only for old URLs.

## Family resolution

A post's family comes from its `categories`, first match in this order (the order of `data/families.yaml`):

1. `ai` ← AI
2. `net` ← Networking
3. `virt` ← Harvester, Virtualization, Disaster Recovery
4. `sto` ← Storage, Dell
5. `os` ← Linux, SUSE
6. `tool` ← Tools, Development, DevOps, Ansible, Announcements
7. `k8s` ← everything else (default)

An explicit `family: <key>` in front matter overrides the mapping. Known imbalance: about half of the archive resolves to Storage (Dell era). Accept it as history unless the author re-tags.

## Theme details

- Dark mode: CSS `light-dark()` with `color-scheme: light dark`; no toggle.
- Side padding `max(4vw, 16px)`. Body text 16px under 640px, code 12.5px under 640px.
- Titles: emoji are stripped at render time (kept in front matter; the slug ignores them).
- `<strong>` renders as a family-tint highlight.
- Dates are `DD.MM.YYYY`; number (`No. 038`) is computed at build time by publication order, never stored; Read is `.ReadingTime` + ` min`.
- Ligatures off in code: `font-variant-ligatures: none`.

## Components

### Masthead
Logo left, navigation (Latest, Topics, Index, then the `main` menu entries from `hugo.toml`, which open in a new tab), Find field right (`/` focuses it). 1.5px ink rule below. No hero image.

### Marking strip
Order: **No. · Family (EN / FR) · Date · Read · Tags**. The Tag is the sub-topic when a post sets `subtopic:` (for example Kube-OVN), otherwise the first category that is not the family. `data/subtopics.yaml` can also file a sub-topic under a second family, so the post is listed and counted under both topics.

### Package (post card)
Solid family field, family text colour. Top row: number left, family EN/FR right (Geist Mono). Pictogram in the middle. Title at the bottom, then the marking strip on a `currentColor` rule (Date, Read, Tag). Min height 360px; the featured card spans 6 columns × 2 rows.

### Shelf (homepage)
Headline, stats strip (Posts, Since, Families, Reading time, Latest), then the 9 latest posts: 1 big + 8 small (4 per row). The grid must be filled, no holes.

### Topics
Seven families (anchor `#topics`) in one row on wide screens: 6px family-colour top rule, pictogram, count (two digits), English label, French label. Clicking filters the index.

### Index
Every post, newest first. Columns: No., colour swatch, title, family, date + reading time. On mobile: swatch + title + date.

### Post page
1. **Band**: full-width family field with number, family EN/FR, pictogram, title, lede (front matter `description`), marking strip.
2. Optional **hero media** under the band (first video or image).
3. **Rail** (3 columns, sticky): numbered contents with a family-colour marker on the active section; a spec card (optional front matter `spec:` list). Under 1000px the rail moves above the text and collapses into a toggle on mobile.
4. **Article** (columns 4–12).
5. **Next in the range**: two package cards.

### Callouts (key figures)
Optional front matter `callouts:` (list of `{value, label}`, max 3). Inserted before the first H2. Only figures that appear in the post text.

### Links
External links open in a new tab through a render hook (no `{target}` attributes in Markdown) and get the `↗`.

### Code blocks
`--card` background, 3px corners. Caption strip: language, line count, Copy button (right). Syntax colouring: comments `--mute`, strings and numbers `--petrol`, keys and keywords ink 500, punctuation `--mute`. Diff: added lines on the Linux tint, removed lines on the AI tint.

### Notes (admonitions)
Family tint background, 3px family-colour top rule, label (`Note`, `Warning`) in Geist Mono `--mute`, title in Geist 19px. Generated from GitHub-style alerts `> [!NOTE] Title`.

### Figures and video
Full article width, 3px corners. Caption below on a hairline: `Fig. N` / `Film N` (Geist Mono), counted by CSS counters in reading order. Video uses a poster frame; `controls` unless it is a short looping intro. Images and inlined diagrams open in a lightbox (native `<dialog>`: click or Enter to open, Esc to close); an image wrapped in a link is left alone.

### Search (Find)
Pagefind index, results styled as index rows, `/` shortcut. `reference/terminal-homepage.html` is a discarded idea.

### Pictogram variation
Implemented in `layouts/partials/pictogram.html`: the AI ring moves to another cell of its grid (post number mod 9); the virtualization square alternates between its base (outline, white centre, even numbers) and its inverse (solid, hollow centre, odd numbers).

## Diagrams and charts

Specs sit next to the post in `content/blog/` (`*.diagram.yaml`, `*.ns.yaml`, `*.chart.yaml`). Generated SVGs go to `assets/diagrams/generated/`, hand-made scenes to `assets/diagrams/drawn/`. The `diagram` shortcode inlines a file by name from either folder, so names must be unique across both. Style C keys live in `data/keys/` and render through the `key` shortcode.

| Generator | Input | Notes |
|---|---|---|
| `tools/lfdiagram.py` | `*.diagram.yaml` | Style A. Colour keys `eg`, `ovn`, `nat` map to families `net`, `os`, `virt`. Optional `animate:` list for reveal order. |
| `tools/lfns.py` | `*.ns.yaml` | North/south flows. |
| `tools/lfchart.py` | `*.chart.yaml` | bars, climb, grid, dots, timeline, waffle. Data helpers in `llmk8s_data.py`. |
| `tools/lf*.py` scene scripts | none (hand-laid in code) | Animated scenes, built on `lfscene.py`; output to `drawn/`. |
| `tools/excalidraw2svg.py` | Excalidraw scene | Renders in the house style. |

`task diagrams` runs the YAML generators. Scene scripts are run by hand.

Status colours are defined in `tools/lfscene.py` (`RED`) and the scene scripts (`AMBER` in `lfagent.py`); keep them in line with `tokens.json`.

Animation: `assets/js/main.js` adds `armed`, then `play`, to `svg.lf-play` when it scrolls into view, and counts up `[data-count]` numbers. Disabled under `prefers-reduced-motion`.

## Updating the identity

1. Change `tokens.json` (values) and `BRAND.md` (rules) together.
2. Mirror the change in `assets/css/main.css` and `data/families.yaml`.
3. Run `python3 tools/check-tokens.py`.
4. Update this file if the mechanics changed.
