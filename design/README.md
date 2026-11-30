# lafabrique.ai — handoff package

- `MIGRATION.md` — brief for the agent running the MkDocs → Hugo migration.
- `VISUAL_IDENTITY.md` — design spec for the new site (source of truth).
- `DIAGRAM_INVENTORY.md` — which diagrams have sources, which are PNG only, and orphaned images.
- `reference/` — approved prototypes; open the .html files in a browser.
  - `range.html` homepage · `post.html` full post · `diagram-studies.html` diagram styles · `type-specimen.html` type choice · `terminal-homepage.html` later idea, out of scope.
  - `post.html` expects the SL Micro videos in `reference/assets/`; copy them from `docs/assets/images/suc-sle-micro/` to see them play.
- `tools/` — `lfdiagram.py` (diagram generator) + `kubeovn-gateways.yaml` example, `convert_post_prototype.py` (one-post converter used for the prototype), `excalidraw2svg.py` (first converter, superseded by lfdiagram).

Suggested place in the repo: `design/` (outside Hugo's content tree).
