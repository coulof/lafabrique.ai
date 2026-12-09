# Series: "Live, Die, Repeat: a humbling journey through model fine-tuning"

Five posts, English, family `ai`, readers are Kubernetes/platform engineers.
Each post runs in loops: **Live** (plan, hopeful number), **Die** (what broke it), **Repeat** (what carries over).
Source repo: `llm-k8s` at `d4ebea4`. Paths below are relative to it. [A] animated, [D] static, [C] chart.

## 1. 59.7%, and then I woke up (drafted)

| Figure | Spec | Source |
|---|---|---|
| [A] harness loop | `ldr-harness-loop` | `eval/harness/runner.py`, ADR 0002, 0003 |
| [D] oracle / noop | `ldr-oracle-noop` | ADR 0006 |
| [A] the leak | `ldr-leak` | ADR 0008 |
| [D] SFT vs GRPO | `ldr-sft-grpo` | ADR 0009 |
| [C] contaminated runs | `ldr-contaminated-runs` | `eval/reports/eval-dev-17918*`, `-17919*/run.json` |
| [C] before / after | `ldr-wake-up` | `eval-dev-1791963138`, `-1791968623`, `base-1.5b-harness12`, `sft-v1-hf-59cffd2-harness12` |
| [C] training runs | `ldr-timeline` (hand-written) | `phase-4-sft-report.md`, local `models/{sft,grpo}-qwen-1.5b/run.json` |

Checks:
- `eval-dev-1791910964` scored 0/67 (same commit as run 2). The Phase 4 report does not list it. Left out of the chart: **confirm what it was**.
- "17.0%" is pass@1 over 5 samples (T=0.7, harness 1.1.0); `3/27` is its first attempt only. 37.0% is greedy, 1.2.0. Never join the two.
- The same-adapter link between those two rests on `eval/reports/phase-5-grpo-v2-report.md`.

## 2. The grind: levelling up a 1.5B (drafted)
Drafted figures: `ldr-lora`, `ldr-precision`, `ldr-grpo-v2`, `ldr-grpo-group`, `ldr-seeds`, `ldr-dev84`, `ldr-data-mix`, `ldr-scripted-trace` (training data; ADR 0014, `data/traces/train.jsonl`). Not drawn: QLoRA detail, teacher traces, token probability, training loss, by category, difficulty scan.
Figures: [D] LoRA; [D] QLoRA 4-bit base; [A] GRPO group, no gradient when all pass; [A] teacher traces; [C] token probability; [C] training loss; [C] GRPO v2 curve; [C] one dot per seed; [C] by category; [C] difficulty scan; [C] dev27 vs dev84.
Sources: notes L10-L29, `eval/reports/phase-5-grpo-v2-report.md`, `grpo-*-run/metrics.jsonl`, `sft-v*`, `teacher-rollouts-step-b`, `difficulty-scan-grpo-v4-g40`, `dev84-*`.

## 3. A new challenger appears (drafted)
Figures: `ldr-moe`, `ldr-challenger`, `ldr-effort`, `ldr-watch`, `ldr-quant`. Scenes: `tools/lf{moe,watch,quant}.py` on `tools/lfscene.py`; charts from `tools/llmk8s_data.py`.
Sources: ADR 0016 (and amendments), notes L30-L31 and the 11-21 to 11-25 rows, `eval/reports/dev84-*` (all harness 1.2.0). Test split: pooled number from the notes only.

Checks:
- Model card figures (26.4B / 3.4B, 8 of 128 experts, Apache 2.0) are `[unverified]` in ADR 0016.
- Release date checked on Hugging Face (2026-12-04): released 11-20 (model card; "upload model" commit 22:02 UTC). 11-17 is the repo creation date. The 57 new dev tasks (`b003c9b`, 18:23 UTC) predate the upload: llm-k8s notes row 11-21 says the opposite, **fix there**.
- LinuxArena: linuxarena.ai showed no Inkling score when fetched; the announcement page only reports LinuxArena stealth rates (monitorability). **Get the exact source of the "impressive results".**
- The cause of the high-effort failures rests on one episode.

## 4. Final boss: smaller, faster, safe to run (drafted)
Figures: `ldr-prune`, `ldr-gate`, `ldr-size`, `ldr-stale`, `ldr-reeval`, `ldr-agent`. Scenes `tools/lf{prune,gate,stale,agent}.py`; charts from `tools/llmk8s_data.py`.
Sources: ADR 0017-0020, notes 11-25 to 12-03 and L34-L36, `eval/reports/{adr0018-*,dev84-inkling2mini-p*,reeval,watchfix}`.
Not drawn: recovery loss, latency, GPU hours (post 5), Rancher benchmark (not mentioned).

Checks:
- Full model 95.2% (harness 1.3.0) is a splice of two sets of runs: read from the notes, not recomputed.
- Harness versions are never mixed in one chart: size chart 1.3.0, re-evaluation 1.3.0; the 95.6% (1.4.0) is text only.
- The guarded agent's live test is `[unverified]` in the notes: the post does not claim it.

## 5. Gear matters: from a MacBook to an RTX PRO 6000
Figures: [A] hardware journey; [D] what lives in GPU memory; [D] one GPU, many kind clusters; [C] model size vs memory; [C] time per GRPO group; [C] GPU hours; [C] peak memory.
Sources: notes "Topology evolution", ADR 0011, L9, L10, L14, L35.
**Open:** ADR 0011 and the notes say NVIDIA T4 on GCP, not TPU, and found no T4 run. Do not claim otherwise without a source.

## Open questions for the author
- What did you run on GCP? Which MacBook, and why move on?
- Why the 10-14 reset, how was the leak found, and what happened 10-14 to 11-16?
- May this be published before the academic report? May posts link to the code?
- Dates and cadence.

## Chart tooling still to add
`tools/lfchart.py` draws bar, climb, grid and timeline charts. Line, dot and scatter come with posts 2 and 4.
