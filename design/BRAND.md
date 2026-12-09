# la fabrique: brand guidelines

Branding reference for lafabrique.ai. Self-contained: it needs no other file to be applied. Machine-readable values are in `tokens.json`; if this file and `tokens.json` disagree on a value, `tokens.json` wins. How the Hugo site implements all this is in `IMPLEMENTATION.md`.

Status: shipped, refreshed 2026-12-09 (direction approved 2026-11-30).

## For agents (read this first)

- **Idea**: the blog is a product range. One colour field, one pictogram, one number per post. Restraint: no hero art, no gradients, no shadows.
- **Ground**: plain white (`#ffffff`), ink `#101214`. Dark mode (`#101214` ground, `#eef0f3` ink) follows the system setting. No warm off-whites.
- **Families** (solid fields, with their text colour): AI `#f2581d` / `#0f1115`, Networking `#0b5f7a` / `#ffffff`, Virtualization `#2c46d1` / `#ffffff`, Storage `#d4f04c` / `#0f1115`, Linux `#30ba78` / `#0f1115`, Tools `#c7b9f7` / `#1f1446`, Kubernetes `#1c1f24` / `#eef0f3`. Never as body text colour on white.
- **Type**: Geist (reading) and Geist Mono (labels, numbers, code). Weights 400 and 500 only. Sentence case.
- **Shape**: corners 3px or 2px, rules 1.5px ink, hairlines 1px. Left-aligned, no centred headlines.
- **Logo**: `la fabrique` in lowercase Geist 500, then `.ai` in Geist Mono, grey, smaller. Symbol: set square.
- **Voice**: American English, no em dashes, French punctuation everywhere (space before `: ; ! ?`, not inside code, URLs or YAML). Active voice, short sentences.
- **Never**: gradients, shadows, glow, pills, a third font weight, colour as the only carrier of meaning, AI-generated banners.
- Applying this to the Hugo site? Read `IMPLEMENTATION.md`. Drawing a figure? Read section 7. Need exact values? Read `tokens.json`.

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

- Favicon: the symbol alone, ink on white, light ink in dark mode.
- Never: the old `LAFABRIQUE.AI` Goldman wordmark, `.ai` in colour or in a tag block, theme names in the title ("Warm week"), emoji in the title.

## 3. Colour

Values below are mirrored in `tokens.json`.

### Neutrals

Plain white ground. No warm off-whites, beiges or browns (too close to Anthropic and Mistral).

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg` | `#ffffff` | `#101214` | Page |
| `--ink` | `#101214` | `#eef0f3` | Text, rules, arrows (structural rules use the same colour) |
| `--mute` | `#5f646c` | `#8d939b` | Secondary text, labels |
| `--hair` | `#dfe1e5` | `#2a2e33` | Hairline dividers |
| `--card` | `#f2f3f5` | `#1a1d21` | Code blocks, inline code, diagram question blocks, search field |
| `--petrol` | `#0b5f7a` | `#7cc4dd` | Syntax strings and numbers, small accents |

Dark mode follows the system setting; no theme toggle.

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
- A family colour is used as a **solid field** (cards, bands, diagram outcomes) or as an **accent** (link underline, list bullets, contents marker, note rule). Never as body text colour on white.
- Tint for highlights and notes: the family colour at about 14% over the background (`color-mix(in srgb, <field> 14%, var(--bg))`).
- Never place two families of similar lightness side by side without a gap (16px is enough).

### Status colours (diagrams and charts only)

Semantic colours for good/bad/caution in figures. Never used in UI chrome, and always paired with a text label or symbol (`✓`, `✕`).

| Meaning | Hex | Text on it |
|---|---|---|
| Failure, blocked, lost | `#d92d20` | `#ffffff` |
| Needs approval, caution | `#f5b83d` | `#0f1115` |
| Failure, soft (dark scenes) | `#ff8a80` | `#0f1115` |
| Success | `#30ba78` (Linux green) | `#0f1115` |

## 4. Typography

Self-host the fonts (woff2). Source: the `geist` npm package or `@fontsource-variable/geist` and `@fontsource-variable/geist-mono`. No third-party font request at runtime.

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
| Inline code | Geist Mono | 0.84em | 400 | 0 | n/a |
| Key figure (callout) | Geist | `clamp(48px, 5vw, 72px)` | 500 | `-0.06em` | 0.95 |

Rules:

- Two weights only: 400 and 500.
- Hierarchy comes from size and tracking, not weight or colour.
- Sentence case everywhere. Outcome labels in diagrams are the only uppercase (Geist Mono, `0.06em` tracking).
- Body column: 68ch max.
- **Ligatures off in code** (`font-variant-ligatures: none`). Readers copy commands; `!=` must look like `!=`.
- Bold is rendered as a family-tint highlight, not a heavier weight. Use it sparingly.

## 5. Layout principles

- Content max width 1320px. 12-column grid, 16px gap. Everything ranged left; no centred headlines.
- Rules: `1.5px` ink above sections and under the masthead; `1px` hairlines between rows.
- Corners: 3px on cards and bands, 2px on small blocks. Nothing rounder.
- No box shadows. One motion only: cards lift 4px on hover, disabled under `prefers-reduced-motion`.
- Nothing may overflow horizontally at 360px. Wide tables and diagrams scroll inside their own container.
- Tables: no vertical rules, no zebra. Header in Geist Mono 12px over a 1px ink rule; rows on hairlines.
- Links: family-colour underline, 2px, offset 3px. External links get a small `↗` in `--mute`.
- Lists: unordered use an 8px square bullet in the family colour; ordered use `01`, `02` in Geist Mono 12px, `--mute`.
- Marking strip (the identity's backbone): label/value pairs separated by hairlines, Geist Mono 12px, label in `--mute` above value. Fixed order: **No. · Family (EN / FR) · Date · Read · Tags**. Number `No. 038` (three digits, oldest is 001), date `DD.MM.YYYY`.

## 6. Pictograms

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

Known weakness: repeated identical pictograms look flat. Allowed variation: rotate by 90° steps based on post number. Do not invent new shapes per post.

## 7. Figures

Sketch in Excalidraw if useful; the published figure is clean vector. Inline SVG with a hex fallback on every colour, so CSS variables follow dark mode. The figure's title goes in the caption (`Fig. N`), never inside the drawing.

### Style A: blocks (default for flows and decision trees)
- No borders anywhere.
- Questions / steps: `--card` blocks, Geist 15px, text centred horizontally and vertically.
- Outcomes / end states: solid family-colour blocks, Geist Mono 13px uppercase, `0.06em` tracking, optional sub-label.
- Blocks of one kind share one size, computed from the longest text.
- Lines: 1.5px ink, orthogonal, small solid arrowheads. Edge labels (`yes`, `no`) in Geist Mono 12px `--mute`, knocking out the line behind them.

### Style B: transit lines (signature, for networking explanations)
Hand-laid on a 45° grid: questions or hops are stations (11px circles, 3px ink stroke, `--bg` fill), connections are 5px lines coloured by where they end, termini are family-colour blocks. Labels sit beside stations. At most one hero diagram per post.

### Style C: identification key (decisions readers act on)
Numbered rows (`01`…), question, two answer buttons; an answer points to another row (`go to 03`) or is an outcome block in its family colour. Must stay complete without JavaScript.

### Flows
North/south flow figures use the Style A grammar.

### Charts
Kinds: bars, climb, grid, dots, timeline, waffle. Family colours for series, `--mute` for axes and labels, Geist Mono 12px for numbers, no gridlines beyond hairlines, no legend boxes (label the marks directly). Highlight at most one series.

### Animated scenes
Same palette, no gradients. One-shot reveal when the figure scrolls into view; numbers may count up. Everything must be readable in its end state, animation is off under `prefers-reduced-motion`, and motion never carries meaning on its own.

Reference studies: `reference/diagram-studies.html`.

## 8. Voice and writing

- American English. No em dashes.
- French punctuation everywhere, English posts included (space before `: ; ! ?`), but never inside code, URLs or YAML.
- Active voice, short sentences, titles that state what the post does.
- Titles: no emoji.

## 9. Do not

- Full-screen hero, AI-generated banners, random colour per reload.
- Any warm neutral (cream, beige, sand) as a background.
- Gradients, shadows, glow, rounded pills, more than two font weights.
- Brand icons or icon fonts inline in text.
- Colour used to carry meaning without a text label.

## 10. Accessibility

- Body text contrast ≥ 7:1; labels ≥ 4.5:1; text on family fields uses the "Text on field" column.
- Focus visible on every interactive element (2px ink outline, 2px offset).
- 44px minimum touch targets for buttons.
- Videos muted by default; autoplay only for short decorative loops, with `playsinline`.
