# lafabrique.ai: design

Branding guidelines reference. This folder sits outside Hugo's content tree and is never published.

- `VISUAL_IDENTITY.md`: the spec (logo, colour, type, layout, components, diagrams, voice, accessibility). Source of truth; `assets/css/main.css` and `data/families.yaml` point here. Update it in the same change as any visual change.
- `reference/`: approved HTML prototypes; open them in a browser. Where a prototype and the spec disagree, the spec wins.
  - `range.html` homepage, `post.html` full post, `diagram-studies.html` diagram styles, `type-specimen.html` type choice (uses the alternate fonts in `fonts/`; only Geist and Geist Mono ship), `terminal-homepage.html` a discarded idea.
  - `post.html` expects the SL Micro videos in `reference/assets/`; they are not in the repo anymore.
- `diagram-sources/`: editable sources and superseded diagrams, not published. `gateway-tree-make.py` is legacy (hard-coded path).

Tooling lives in `../tools/` (`lfdiagram.py`, `lfchart.py`, `lfns.py`, scene scripts, `excalidraw2svg.py`). Raw lab output for the Kube-OVN posts is in `../notes/lab-notes/`.
