# lafabrique.ai: design

Branding guidelines reference. This folder sits outside Hugo's content tree and is never published.

- `BRAND.md`: the brand rules (logo, colour, type, layout, pictograms, figures, voice, accessibility). Self-contained, starts with a short "For agents" block. Hand this one to any agent or designer.
- `tokens.json`: the same colours, type scale and shapes as data. `python3 ../tools/check-tokens.py` checks that `assets/css/main.css` and `data/families.yaml` match it.
- `IMPLEMENTATION.md`: how the Hugo site applies the brand (files, components, generators, how to update the identity).
- `reference/`: approved HTML prototypes; open them in a browser. Where a prototype and the brand files disagree, the brand files win.
  - `range.html` homepage, `post.html` full post, `diagram-studies.html` diagram styles, `type-specimen.html` type choice (uses the alternate fonts in `fonts/`; only Geist and Geist Mono ship), `terminal-homepage.html` a discarded idea.
  - `post.html` expects the SL Micro videos in `reference/assets/`; they are not in the repo anymore.
- `diagram-sources/`: editable sources and superseded diagrams, not published. `gateway-tree-make.py` is legacy (hard-coded path).

Tooling lives in `../tools/`. Raw lab output for the Kube-OVN posts is in `../notes/lab-notes/`.
