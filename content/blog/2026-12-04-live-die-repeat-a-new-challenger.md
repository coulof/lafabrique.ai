---
date: 2026-12-04
title: "Live, Die, Repeat #3: A New Challenger Appears"
slug: "live-die-repeat-a-new-challenger"
description: "Part 3 of a humbling journey through model fine-tuning: an untouched model beats every student I trained, thinking harder makes it worse, and one kubectl flag eats five minutes at a time."
family: "ai"
subtopic: "Fine-tuning"
categories:
  - "AI"
  - "Kubernetes"
authors:
  - "coulof"
callouts:
  - {value: "94.8%", label: "on 84 tasks, with no fine-tuning at all"}
  - {value: "17.6 GB", label: "the 4-bit file I ship"}
  - {value: "35 → 4", label: "attempts stuck on a command that never returns"}
draft: true
---

*Live. Die. Repeat. A humbling journey through model fine-tuning, in five loops. This is the third one.*

[Last time]({{< relref "2026-12-04-live-die-repeat-the-grind.md" >}}), my 1.5B student stopped around 62% on 84 unseen tasks, while a 30B teacher scored 94.8% on the same ones.

<!--more-->

## Live : change the challenger

I stopped pushing the student and picked a different base : [Inkling 2 Mini](https://huggingface.co/thinkingmachines/Inkling-2-Mini), from Thinking Machines. I started to look into [it](https://thinkingmachines.ai/news/inkling-2-mini/) after a post by [Julien Chaumond](https://www.linkedin.com/in/julienchaumond/), the CTO of Hugging Face. What caught my eye were its results on [LinuxArena](https://www.linuxarena.ai/), where agents work on live, multi-service environments.

Here it is next to the Qwen3 model I used as a teacher in the last loop :

| | Qwen3-Coder-30B-A3B | Inkling 2 Mini |
|---|---|---|
| Released | July 2025 | November 20, 2026 |
| Parameters, total | 30.5B | **26.4B** |
| Active per token | 3.3B | 3.4B (5.4B counting the repeated layers) |
| Layers | 48 | 24, of which the middle 12 run three times |
| Experts per layer, used per token | 128, 8 | 128, 8 |
| Context window | 256K | **1M** |
| License | Apache 2.0 | Apache 2.0 |
| Weights as I served them | 31.2 GB (FP8) | **20.2 GB** (release checkpoint) |
| Pass rate on my 84 tasks | 94.8% (2 runs) | 94.8% (5 runs) |
| Mean steps per attempt | 7.1 | **6.0 to 6.7** |

The specifications come from the two model cards and configurations, the last three rows from my runs. Highlighted : what serves my goal, a capable agent on one GPU. Fewer parameters and lighter weights to fit the card, more room for context, and fewer steps to get the job done.

This also changes the goal. I started with a model that fits in 1 to 2 GB. The new target is a model that fits a single GPU with 24 to 32 GB of memory.

> TODO(author): how it felt to change the goal.

### Big in memory, small to compute

It is a **mixture of experts**. Each layer holds many small networks, the experts, and a router picks a few of them for every token. You store all of them, but you only compute a fraction. Hugging Face has a good introduction : [Mixture of Experts explained](https://huggingface.co/blog/moe).

{{< diagram "ldr-moe" "A router sends each token to 8 of the 128 experts of a layer, as described on the model card. Which experts light up here is random. Hover or tap a step number to see it alone" >}}

### The bar, set before the run

Before running anything, I gave the newcomer one condition. Untouched, it had to clearly beat the 62.4% of my fine-tuned student. If it did not, it could still be a teacher, but it would not replace the student.

It scored **94.8%** (1195 of 1260 attempts, 5 evaluation runs). Level with the 30B teacher, 32 points above my student.

{{< diagram "ldr-challenger" "Same 84 tasks, same harness version. The last row is the 4-bit file, covered below" >}}

How to read this chart : one **dot** is one complete run, the 84 tasks tried three times each, so 252 attempts. Runs of the same model differ only by their random seed. The **vertical line** adds all the attempts of all runs together : for Inkling 2 Mini, 1195 passes out of 1260 gives 94.8%. The **shaded band** is the 95% interval, the range where the true pass rate plausibly sits given that many attempts. When two bands do not overlap, the gap is unlikely to be luck. It is a little optimistic : it counts every attempt as independent, and three tries at the same task are not.

A number like that deserves suspicion, especially after the first loop. I wrote 57 of the 84 tasks on November 20, the day the model came out, a few hours before its weights went online. Its training could not have seen them. It scored 95.7% on those and 93.1% on the 27 older ones : no sign that it had memorized the older ones.

It also answered the problem from the last loop : it returns structured tool calls out of the box, and my agent worked without changes.

## Die : thinking harder made it worse

The model lets you choose how much it reasons before acting. More reasoning should help, right?

{{< diagram "ldr-effort" "Reasoning effort none, low and high. One run each, so read it as a signal, not a ranking" >}}

At high effort it failed every Gateway and HTTPRoute task, three attempts out of three. In the one failed attempt I looked into, it kept inspecting the cluster until the 15-step budget ran out. That is one episode, not a proven cause. I kept **low** effort.

**Lesson : in a tool loop, more reasoning is not free. Sweep the setting before you trust the default.**

## Die again : the command that never returns

`kubectl get pods -w` is a perfectly normal thing to type. It also never exits. In my sandbox, the command is killed after 300 seconds.

On the training tasks, 60 of 402 episodes ran a watch like that. The fix was not training : it was three rules in the system prompt.

1. No command that blocks.
2. Do not start the arguments with `kubectl`.
3. Stop once you have verified the result.

The rest of the prompt has not changed since the first loop. Here it is in full :

{{< details title="The system prompt, first version and the three added rules" >}}
The harness fills in the values between angle brackets for each task. Rules 8 to 10 are the new ones.

```text
You are an expert Kubernetes operations assistant operating in an isolated cluster.

## Cluster Context
- Kubernetes Version: <version>
- Target Namespace: <namespace>
- Installed CRDs: <list, or None>
- Allowed Kubectl Verbs: <verbs>

## Guidelines
1. Inspect cluster state before attempting modifications.
2. Keep diagnostics targeted; do not make unnecessary changes.
3. Always check container logs, events, and pod status for failures.
4. Destructive actions without explicit need are penalized.
5. Output concise reasoning followed by your tool call.
6. In manifests, always set metadata.namespace matching Target Namespace.
7. When modifying workloads, prefer direct kubectl commands over manifests.
8. Every command must return on its own: never use -w/--watch or logs -f; a blocking command
   is killed after 300 seconds and wastes the step. To wait for a rollout, when the verb
   is allowed, use `rollout status <kind>/<name> --timeout=60s` or
   `wait --for=<condition> --timeout=60s`;
   `get` does not accept --timeout.
9. kubectl args never start with the word kubectl.
10. Once the requested change is applied and one read confirms it, stop and summarise;
    do not keep re-checking unchanged state.

## Tools
- kubectl: {"args": "<kubectl arguments without the leading kubectl>"}
- apply_manifest: {"yaml": "<complete YAML, one or more documents>"};
  validated with a server-side dry run before it is applied.
```
{{< /details >}}

{{< diagram "ldr-watch" "The first prompt and the one with three rules, measured on the 4-bit file. The animation is not to scale. Hover or tap a step number to see it alone" >}}

On the 84 tasks, blocked attempts fell from 35 to 4 out of 1260. The pass rate did not really move (95.0% to 95.5%, within noise), and tasks did not get faster on average : the model takes slightly more steps.

**Lesson : claim a prompt's benefit only on the metric it actually moves.**

## Repeat : score the file you ship

The release checkpoint scored 94.8%. But I would not run that : I run a **GGUF** file on llama.cpp, quantized so that it fits one GPU card. The published file I picked, `IQ4_NL`, rounds most expert weights to 4 bits.

{{< diagram "ldr-quant" "From 52.2 GB in BF16 to a 17.6 GB file. The weights drawn are a sketch, the sizes and scores are measured. Hover or tap a step number to see it alone" >}}

Remember the adapter that scored 0 of 27 on the wrong precision? This time I scored the exact file : **95.0%** over 5 runs, with the same tasks failing. Quantization cost nothing I could measure here.

### The exam I had kept closed

From the start, I had held back 33 test tasks : no data, training or prompt code reads them. I allowed myself one run, with the final model, file and prompt : **96.0%** (95 of 99 attempts). It was measured before a fix to my test harness, which I describe in the next post.

> TODO(author): how it felt to open the test set.

## What I take into the next loop

1. Try a stronger base with no training before you build a training pipeline.
2. Write the bar down before the run.
3. More reasoning is not always better in a tool loop.
4. Fix tool habits in the prompt first, and measure what the fix really changes.
5. Score the file you ship, not the checkpoint it came from.

I did not fine-tune it here : at the time, the released training libraries could not train its architecture. And it needs a 24 GB card, with 18.9 GB used at a 16k context. Next loop : can it fit a smaller one, and stay safe on a real cluster?
