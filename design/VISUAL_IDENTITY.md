# la fabrique — visual identity

Status: shipped on Hugo, refreshed 2026-12-09 (direction approved 2026-11-30). This is the branding reference for lafabrique.ai and describes what the site ships. Reference prototypes live in `reference/` (open them in a browser). Where this file and a prototype disagree, this file wins. Where this file and the code disagree, fix one of them in the same change.

### Where it lives in code

| Concern | File |
|---|---|
| Tokens, type, components | `assets/css/main.css` (neutrals, `--petrol`, `--rule`, fonts) |
| Family colours, labels, pictograms | `data/families.yaml`, `layouts/partials/pictogram.html` |
| Masthead, strip, package, index | `layouts/partials/` |
| Fonts (self-hosted) | `static/fonts/` |
| Favicon, logo | `static/favicon.svg`, `layouts/partials/masthead.html` |
| Diagram and chart generators | `tools/lf*.py`, run by `task diagrams` |
| Published figures | `assets/diagrams/{generated,drawn}/` |

## 1. Idea

The blog is a **product range**, in the spirit of Stockholm Design Lab's work for Askul and Polestar.

- Every post is a **product**: one family colour field, one pictogram, one number, one marking strip.
- Restraint over decoration: no hero illustrations, no AI-generated art, no gradients, no shadows, no rotating themes.
- Science over fiction: titles state what the post does, figures come from the text.
- One typeface family, two widths: **Geist** for reading, **Geist Mono** for labels, numbers and code.

## 2. Name and logo

- Wordmark: `la fabrique`, lowercase, Geist 500, letter-spacing `-0.035em`, followed by `.ai` in Geist Mono 400, `--mute`, 0.62em, no tracking (decided 2026-11-30, option A of the wordmark study). The accessible name and the page title use the plain domain `lafabrique.ai`.
- Symbol: a **set square** (équerre). It doubles as the L of *la* and as a workshop tool.

```svg
<svg viewBox="0 0 26 26"><path d="M2 2h5v17h17v5H2z" fill="currentColor"/><path d="M11 2h13v13z" fill="currentColor" opacity=".35"/></svg>
```

- Favicon: the symbol alone (`static/favicon.svg`), ink on white, with an inline `prefers-color-scheme` rule that flips it to light ink in dark mode. `static/assets/images/favicon.*` are kept only for old URLs.
- Never: the old `LAFABRIQUE.AI` Goldman wordmark, `.ai` in colour or in a tag block, theme names in the title ("Warm week"), emoji in the title.

## 3. Colour

### Neutrals

Plain white ground. No warm off-whites, beiges or browns (too close to Anthropic and Mistral).

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg` | `#ffffff` | `#101214` | Page |
| `--ink` | `#101214` | `#eef0f3` | Text, rules, arrows |
| `--mute` | `#5f646c` | `#8d939b` | Secondary text, labels |
| `--hair` | `#dfe1e5` | `#2a2e33` | Hairline dividers |
| `--card` | `#f2f3f5` | `#1a1d21` | Code blocks, inline code, diagram question blocks, search field |
| `--rule` | = `--ink` | = `--ink` | Structural rules |
| `--petrol` | `#0b5f7a` | `#7cc4dd` | Syntax strings and numbers, small accents |

Dark mode follows `prefers-color-scheme`. Use CSS `light-dark()` with `color-scheme: light dark`; no theme toggle is required.

### Families ("Signal" palette)

Seven families. Each has a solid field colour, a text colour for use on that field, a bilingual label and a pictogram.

| Key | English | French | Field | Text on field |
|---|---|---|---|---|
| `ai` | AI | Intelligence artificielle | `#f2581d` | `#0f1115` |
| `net` | Networking | Réseau | `#0b5f7a` | `#ffffff` |
| `virt` | Virtualization | Virtualisation | `#2c46d1` | `#ffffff` |
| `sto` | Storage | Stockage | `#d4f04c` | `#0f1115` |
| `os` | Linux | Système | `#30ba78` | `#0f1115` |
| `tool` | Tools | Outils | `#c7b9f7` | `#1f1446` |
| `k8s` | Kubernetes | Kubernetes | `#1c1f24` | `#eef0f3` |

Rules:

- Linux green `#30ba78` is fixed (nod to SUSE). Do not change it.
- Field colours are identical in light and dark mode.
- A family colour is used as a **solid field** (cards, post band, diagram outcomes) or as an **accent** (link underline, list bullets, contents marker, note rule). Never as body text colour on white.
- Tint for highlights and notes: the family colour at about 14% over `--bg` (`color-mix(in srgb, <field> 14%, var(--bg))`).
- Never place two families of similar lightness side by side without a gap (the shelf grid gap of 16px is enough).

### Status colours (diagrams and charts only)

Semantic colours for good/bad/caution in figures. Never used in the UI chrome, and always paired with a text label or symbol (`✓`, `✕`).

| Meaning | Hex | Text on it |
|---|---|---|
| Failure, blocked, lost | `#d92d20` | `#ffffff` |
| Needs approval, caution | `#f5b83d` | `#0f1115` |
| Failure, soft (dark scenes) | `#ff8a80` | `#0f1115` |
| Success | `#30ba78` (Linux green) | `#0f1115` |

Defined in `tools/lfscene.py` (`RED`) and the scene scripts; change them there and here together.

### Family resolution

A post's family comes from its `categories`, first match in this order:

1. `ai` ← AI
2. `net` ← Networking
3. `virt` ← Harvester, Virtualization, Disaster Recovery
4. `sto` ← Storage, Dell
5. `os` ← Linux, SUSE
6. `tool` ← Tools, Development, DevOps, Ansible, Announcements
7. `k8s` ← everything else (default)

An explicit `family: <key>` in front matter overrides the mapping. Known imbalance: about half of the archive resolves to Storage (Dell era). Accept it as history unless the author re-tags.

## 4. Typography

Self-host the fonts (woff2, latin + latin-ext subsets). Source: the `geist` npm package or `@fontsource-variable/geist` and `@fontsource-variable/geist-mono`. No Google Fonts request at runtime.

| Role | Face | Size | Weight | Tracking | Line height |
|---|---|---|---|---|---|
| Display (post title in band) | Geist | `clamp(38px, 5.6vw, 76px)` | 500 | `-0.045em` | 1.0 |
| Home headline | Geist | `clamp(34px, 5vw, 64px)` | 500 | `-0.045em` | 1.02 |
| H2 | Geist | `clamp(28px, 2.6vw, 36px)` | 500 | `-0.035em` | 1.08 |
| H3 | Geist | 21px | 500 | `-0.02em` | 1.2 |
| Card title | Geist | 20–22px (big card `clamp(30px, 3.4vw, 46px)`) | 500 | `-0.025em` | 1.1 |
| Body | Geist | 17px (16px under 640px) | 400 | `-0.003em` | 1.62 |
| Lede | Geist | `clamp(17px, 1.5vw, 20px)` | 400 | 0 | 1.45 |
| Marking strip, labels, captions, dates, numbers | Geist Mono | 12px | 400 | `0.01em` | 1.35 |
| Code block | Geist Mono | 13.5px (12.5px under 640px) | 400 | 0 | 1.62 |
| Inline code | Geist Mono | 0.84em | 400 | 0 | — |
| Key figure (callout) | Geist | `clamp(48px, 5vw, 72px)` | 500 | `-0.06em` | 0.95 |

Rules:

- Two weights only: 400 and 500.
- Hierarchy comes from size and tracking, not weight or colour.
- Sentence case everywhere. Outcome labels in diagrams are the only uppercase (Geist Mono, `0.06em` tracking).
- Body column: 68ch max.
- **Ligatures off in code** (`font-variant-ligatures: none`). Readers copy commands; `!=` must look like `!=`.
- `<strong>` renders as a family-tint highlight, not a heavier weight. Use bold sparingly in posts.
- Titles: strip emoji at render time (keep them in front matter if present; the slug ignores them).

## 5. Layout

- Content max width 1320px, side padding `max(4vw, 16px)`.
- 12-column grid, 16px gap. Everything ranged left; no centred headlines.
- Rules: `1.5px solid var(--ink)` above sections and under the masthead; `1px` hairlines between rows.
- Corners: 3px on cards and bands, 2px on small blocks. Nothing rounder.
- No box shadows. One motion only: cards lift 4px on hover; disabled under `prefers-reduced-motion`.
- Must not overflow horizontally at 360px. Wide tables and diagrams scroll inside their own container.

## 6. Components

### Masthead
Logo left, navigation (Latest, Topics, Index, then the `main` menu entries from `hugo.toml`, which open in a new tab), Find field right (`/` focuses it). 1.5px ink rule below. No hero image, no full-viewport section.

### Marking strip
The identity's backbone. A row of label/value pairs separated by hairlines, Geist Mono 12px, label in `--mute` above value.
Order is fixed everywhere: **No. · Family (EN / FR) · Date · Read · Tags**.

- Number: `No. 038`, three digits, by publication order (oldest post is No. 001). Computed at build time, never stored.
- Date: `DD.MM.YYYY`.
- Read: Hugo `.ReadingTime` + ` min`.

The Tag is the sub-topic when a post sets `subtopic:` (for example Kube-OVN), otherwise the first category that is not the family. `data/subtopics.yaml` can also file a sub-topic under a second family, so the post is listed and counted under both topics.

### Package (post card)
Solid family field, family text colour. Top row: number left, family EN/FR right (Geist Mono). Pictogram in the middle. Title at the bottom, then the marking strip on a `currentColor` rule (Date, Read, Tag). Min height 360px; the featured card spans 6 columns × 2 rows.

### Shelf (homepage)
Headline, stats strip (Posts, Since, Families, Reading time, Latest), then the 9 latest posts: 1 big + 8 small (4 per row). The grid must be filled, no holes.

### Topics
Seven families (homepage anchor `#topics`) in one row on wide screens: 6px family-colour top rule, pictogram, count (two digits), English label, French label. Clicking filters the index.

### Index
Every post, newest first. Columns: No., colour swatch, title, family, date + reading time. On mobile: swatch + title + date.

### Post page
1. **Band**: full-width family field with number, family EN/FR, pictogram, title, lede (front matter `description`), marking strip.
2. Optional **hero media** directly under the band (first video or image, if the post has one).
3. **Rail** (3 columns, sticky): numbered contents with a family-colour marker on the active section; a spec card (optional front matter `spec:` list). Under 1000px the rail moves above the text; collapse it into a toggle on mobile.
4. **Article** (columns 4–12).
5. **Next in the range**: two package cards.

### Callouts (key figures)
Optional front matter `callouts:` (list of `{value, label}`, max 3). Big Geist number, Geist Mono label under a 1px ink rule. Inserted before the first H2. Only figures that appear in the post text.

### Links
Family-colour underline, 2px, offset 3px. External links get a small `↗` in `--mute` and open in a new tab (render hook; no `{target}` attributes in Markdown).

### Lists
Unordered: 8px square bullet in the family colour. Ordered: `01`, `02` in Geist Mono 12px, `--mute`.

### Code blocks
`--card` background, 3px corners. Caption strip on top: language, line count, Copy button (right). Syntax colouring is restrained: comments `--mute`, strings and numbers petrol (`#0b5f7a` light / `#7cc4dd` dark), keys and keywords ink 500, punctuation `--mute`. Diff: added lines on the Linux tint, removed lines on the AI tint. No rainbow themes.

### Notes (admonitions)
Family tint background, 3px family-colour top rule, label (`Note`, `Warning`) in Geist Mono `--mute`, title in Geist 19px. Generated from GitHub-style alerts `> [!NOTE] Title`.

### Tables
No vertical rules, no zebra. Header in Geist Mono 12px over a 1px ink rule; rows on hairlines. First column in `--mute`.

### Figures and video
Full article width, 3px corners. Caption below on a hairline: `Fig. N` / `Film N` (Geist Mono) then the caption text in `--mute`. Video uses a poster frame; `controls` unless it is a short looping intro. Numbers are CSS counters over the page (`Fig.` for images and diagrams, `Film` for videos), so figures count in reading order. Images and inlined diagrams open in a lightbox (native `<dialog>`: click or Enter to open, Esc to close); an image wrapped in a link is left alone.

### Search (Find)
Pagefind index (built by `task build`); results styled as index rows. `/` shortcut. `reference/terminal-homepage.html` is a discarded idea, out of scope.

## 7. Pictograms

72×72 viewBox, built from squares, circles and 4–6px strokes only. `fill="currentColor"`.

| Family | SVG |
|---|---|
| ai | `<circle cx="12" cy="12" r="5"/><circle cx="36" cy="12" r="5"/><circle cx="60" cy="12" r="5"/><circle cx="12" cy="36" r="5"/><circle cx="36" cy="36" r="9" fill="none" stroke="currentColor" stroke-width="4"/><circle cx="60" cy="36" r="5"/><circle cx="12" cy="60" r="5"/><circle cx="36" cy="60" r="5"/><circle cx="60" cy="60" r="5"/>` |
| net | `<circle cx="14" cy="36" r="10"/><circle cx="58" cy="14" r="8"/><circle cx="58" cy="58" r="8"/><path d="M14 36L58 14M14 36L58 58" stroke="currentColor" stroke-width="4"/>` |
| virt | `<rect x="6" y="6" width="60" height="60" fill="none" stroke="currentColor" stroke-width="4"/><rect x="20" y="20" width="32" height="32"/>` |
| sto | `<rect x="8" y="10" width="56" height="14" rx="7"/><rect x="8" y="29" width="56" height="14" rx="7"/><rect x="8" y="48" width="56" height="14" rx="7" fill="none" stroke="currentColor" stroke-width="4"/>` |
| os | `<path d="M10 16l20 20-20 20" fill="none" stroke="currentColor" stroke-width="6"/><rect x="36" y="50" width="28" height="6"/>` |
| tool | `<path d="M8 8h12v44h44v12H8z"/><path d="M28 8l36 36H28z" opacity=".45"/>` |
| k8s | `<rect x="8" y="8" width="24" height="24"/><rect x="40" y="8" width="24" height="24"/><rect x="8" y="40" width="24" height="24"/><rect x="40" y="40" width="24" height="24" fill="none" stroke="currentColor" stroke-width="4"/>` |

Known weakness: repeated identical pictograms on the shelf look flat. Allowed variation: rotate by 90° steps based on post number. Do not invent new shapes per post. Pictograms that look the same when rotated vary differently: the AI ring moves to another cell of its grid (post number mod 9), and the virtualization square alternates between its base (outline, white centre, even numbers) and its inverse (solid, hollow centre, odd numbers). See `layouts/partials/pictogram.html`.

## 8. Diagrams

Authoring: sketch in Excalidraw if useful (`tools/excalidraw2svg.py` renders a scene in the house style); the published figure is generated or hand-laid.

Files: specs sit next to the post in `content/blog/` (`*.diagram.yaml`, `*.ns.yaml`, `*.chart.yaml`). Generated SVGs go to `assets/diagrams/generated/`, hand-made scenes to `assets/diagrams/drawn/`. The `diagram` shortcode finds a file by name in either folder, so names must be unique across both.

### Style A — blocks (default for flows and decision trees)
Generated by `tools/lfdiagram.py` from a `*.diagram.yaml` spec. Colour keys `eg`, `ovn`, `nat` map to the families `net` (`#0b5f7a`), `os` (`#30ba78`) and `virt` (`#2c46d1`). Optional `animate:` list for reveal order.

- No borders anywhere.
- Questions / steps: `--card` blocks, Geist 15px, every line centred horizontally and vertically.
- Outcomes / end states: solid family-colour blocks, Geist Mono 13px uppercase, `0.06em` tracking, optional sub-label.
- Blocks of one kind share one size, computed from the longest text.
- Lines: 1.5px ink, orthogonal, small solid arrowheads. Edge labels (`yes`, `no`) in Geist Mono 12px `--mute`, knocking out the line behind them.
- The SVG is inlined (not `<img>`) so CSS variables follow dark mode; every colour has a hex fallback.
- The diagram's title goes in the figure caption, never inside the drawing.

### Style B — transit lines (signature, for networking explanations)
Hand-laid on a 45° grid: questions or hops are stations (11px circles, 3px ink stroke, `--bg` fill), connections are 5px lines coloured by where they end, termini are family-colour blocks. Labels sit beside stations; edge labels knock out the line. Use for at most one hero diagram per post.

### Style C — identification key (decisions readers act on)
Numbered rows (`01`…), question, two answer buttons; an answer either points to another row (`go to 03`) or is an outcome block in its family colour. Clicking walks the key; it stays complete without JavaScript. Generated from YAML by a shortcode.

### Flows (`lfns.py`)
North/south flow figures from `*.ns.yaml`, same block grammar as Style A.

### Charts (`lfchart.py`)
From `*.chart.yaml`. Kinds: bars, climb, grid, dots, timeline, waffle. Family colours for series, `--mute` for axes and labels, Geist Mono 12px for numbers, no gridlines beyond hairlines, no legend boxes (label the marks directly). Highlight at most one series.

### Animated scenes
Hand-laid scenes in `drawn/`, built by the `tools/lf*.py` scene scripts on top of `lfscene.py`. Same palette, no gradients. Animation is a one-shot reveal when the figure scrolls into view (`svg.lf-play` gets `armed` then `play`; numbers with `[data-count]` count up). Everything must be readable in its end state, and animation is off under `prefers-reduced-motion`. Motion never carries meaning on its own.

See `reference/diagram-studies.html` for styles A to C plus the outcome-cards variant (D).

## 9. Voice and writing (unchanged from the current blog)

- American English. No em dashes.
- French punctuation everywhere, English posts included (space before `: ; ! ?`), but never inside code, URLs or YAML.
- Active voice, short sentences, titles that state what the post does.
- External link icons in Markdown are no longer needed; the render hook adds `↗`.

## 10. Do not

- Full-screen hero, AI-generated banners, random colour per reload.
- Any warm neutral (cream, beige, sand) as a background.
- Gradients, shadows, glow, rounded pills, more than two font weights.
- Brand icons or icon fonts inline in text.
- Colour used to carry meaning without a text label.

## 11. Accessibility

- Body text contrast ≥ 7:1; labels ≥ 4.5:1; text on family fields uses the "Text on field" column above.
- Focus visible on every interactive element (2px ink outline, 2px offset).
- 44px minimum touch targets for buttons.
- Videos muted by default; autoplay only for short decorative loops, with `playsinline`.
