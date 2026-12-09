---
date: 2026-12-04
title: "Live, Die, Repeat #2: The Grind"
slug: "live-die-repeat-the-grind"
description: "Part 2 of a humbling journey through model fine-tuning: a bigger GPU, a model that could not call its tools, reinforcement learning that made things worse, and a ceiling around 62%."
family: "ai"
subtopic: "Fine-tuning"
categories:
  - "AI"
  - "Kubernetes"
authors:
  - "coulof"
callouts:
  - {value: "0.0003", label: "probability that the model starts a tool call"}
  - {value: "62%", label: "my 1.5B model on 84 unseen tasks"}
  - {value: "94.8%", label: "a 30B model on the same tasks"}
draft: true
---

*Live. Die. Repeat. A humbling journey through model fine-tuning, in five loops. This is the second one.*

[Last time]({{< relref "2026-12-04-live-die-repeat-59-percent.md" >}}), I ended with an honest score : my model passed 10 of 27 unseen tasks. Five weeks later I started again, on a much bigger GPU.

<!--more-->

## Live : a bigger GPU and a clean restart

This hardware is a blessing : my former Dell colleagues at the Customer Solution Center (CSC) in Limerick were able to provide it.

- The machine : an x86 workstation with an RTX PRO 6000 Blackwell (96 GB).
- The data : 463 recorded conversations, nearly all replayed on a real cluster, none leaking the evaluation tasks.
- The test : 27 held-out tasks, 3 attempts each, so 81 attempts per evaluation.

Two scores come out of it :

- **pass@1** : if the model gets one try, how often does it succeed? It is the share of all attempts that pass.
- **pass@3** : if it gets three tries, how often does at least one succeed? It is the share of tasks solved at least once.

pass@3 is always the higher one. For an agent touching a live cluster, pass@1 is the one that matters : you do not want to need three tries.

### Why LoRA and QLoRA

Training all 1.5 billion weights means keeping, for every one of them, a gradient and the optimizer's memory of past updates. **LoRA** (low-rank adaptation) avoids that : it freezes the base model and trains a small set of extra weights next to it.

- It needs much less memory, so it runs on modest hardware, including the Mac from the first loop.
- The result is a small adapter file. The base model stays untouched, so I can compare with and without it, or throw a bad run away.

**QLoRA** goes one step further and loads the frozen base in 4 bits instead of 16, to save more memory. It is attractive when GPUs are scarce, which is the situation of the dark sites I care about. It was my setting on CUDA GPUs, until the trouble described below.

{{< diagram "ldr-lora" "LoRA : the base stays frozen, only the adapter learns. The weights are a sketch, and two neurons stand for rank 32. Hover or tap a step number to see it alone" >}}

> TODO(author): link references from the course for LoRA, QLoRA and GRPO.

## The model that could not say `<tool_call>`

First, two things broke that had nothing to do with Kubernetes.

- A library upgrade removed a training option, and the training crashed at startup.
- Every QLoRA adapter scored **0 of 27**. I trained on a 4-bit base and evaluated on a bf16 base.

{{< diagram "ldr-precision" "Same adapter, two bases : it only works on the one it was trained on. The number line is one way to picture why, not a measurement. Hover or tap a step number to see it alone" >}}

So I trained directly on the bf16 base, and got something stranger : scores of 12, 1 and 10 out of 27 from one epoch to the next.

To act, the model has to start its reply with a special token, `<tool_call>`.

### Why `<tool_call>` matters

A model only produces text. To act on a cluster, it must say, in a format the software around it recognizes, "run this tool with these arguments". With Qwen models, that looks like this :

```text
<tool_call>
{"name": "kubectl", "arguments": {"command": "get pods -n app"}}
</tool_call>
```

The program reads the block, runs the command and hands the output back to the model. Without it, the model can describe a fix but nothing happens.

This is not optional for what I want to build. [Liz](https://documentation.suse.com/cloudnative/rancher-ai/1.1.0/en/introduction.html) reaches your cluster by calling tools through MCP (Model Context Protocol), and its documentation says that [models supporting tool calls should be compatible](https://documentation.suse.com/cloudnative/rancher-ai/1.1.0/en/explanations/models.html). A small Kubernetes model that cannot call a tool reliably is not usable there, however much it knows.

The probability that my model started with that token was **0.0003**. That token is rarely used, and LoRA alone could not teach the model to pick it. The fix was to train the two rows of the embedding table for that token together with the adapter. The probability went to **0.989**, and the score to **65.4%**.

**Lesson : when tool calls vanish, look at the probability of the first token.**

## Die : reinforcement learning made it worse

With a good starting point, I let GRPO loose on 210 troubleshooting scenarios. It ran for about 10 hours before I stopped it.

{{< diagram "ldr-grpo-v2" "The second GRPO run : the score went down as training went on" >}}

The logs gave five causes :

- Most of the learning came from the least realistic scenarios.
- When all attempts failed, the model still learned, from penalties alone, which can push it to simply do less.
- The safety limit on each update never triggered, because of how it was configured.
- Partial credit rewarded fixes that were wrong.
- Finished workloads stayed on the test clusters and disturbed later attempts.

I fixed all five. The third run stopped doing damage, and also did nothing useful : 64.2% against 65.4% at the start.

{{< diagram "ldr-grpo-group" "GRPO compares attempts : without a difference, there is nothing to learn. The three example groups are a sketch, the bottom strip is the real run. Hover or tap a step number to see it alone" >}}

The model already solved three quarters of the practice tasks. In 35 of 60 groups every attempt had the same outcome, so the run updated the model only 7 times.

**Lesson : reinforcement learning needs tasks the model fails some of the time. Measure that before a long run.**

It was disappointing, and surprising, to see a popular technique like GRPO actually lower the score.

## Die again : the teacher that made the student worse

Next idea : ask a bigger model, Qwen3-Coder-30B, to solve the scenarios, and train mine on what it did. It passed 75% of the attempts, and I kept 149 of its conversations.

The score fell from 65.4% to **50.6%**.

The teacher's conversations were much longer than my scripted ones. By volume of text, they outweighed them about 3 to 1, and the model forgot skills it had only seen in the scripted ones. Limiting the teacher's share, and keeping only the conversations that diagnose before they fix, did not recover the loss.

{{< diagram "ldr-seeds" "Each recipe trained three times, changing only the random seed. Scores cover all task categories together" >}}

Why so much? Here the seed does more than shuffle. It also picks which 10% of the data is held out for validation, so each run learns from a slightly different set. With about 460 conversations and 80 weight updates, that matters. And with 27 tasks, one task is worth almost 4 points.

I have not isolated which of these effects dominates.

**Lesson : balance a training mix by amount of text, not by number of conversations.**

## Repeat : measure before you believe

The figure above shows something else : the same recipe, with a different random seed, moves the score by several points. So I started to measure everything several times.

- The same model, evaluated 5 times, scored between 59.3% and 63.0%.
- The best seed of the scripted recipe became my new reference, at 68.4%.
- A fourth GRPO run, on top of it, reached **71.4%**. My first real gain from reinforcement learning!

Then I grew the evaluation from 27 to 84 tasks.

{{< diagram "ldr-dev84" "On 27 tasks and on 84 : each dot is one evaluation run, the tick pools them, the band is the 95% interval" >}}

The gain was gone. It rested on a handful of tasks. Over 25 evaluation runs of five models, the same 40 tasks were always solved and the same 19 never. Doubling the model to 3B, on the same data, gained a few points and mostly moved the mistakes around.

On those same 84 tasks, the 30B teacher scored **94.8%**. The tasks were solvable. My student lacked data, or size, or both.

That number made me question the quality of my data, and whether this could ever be done.

### What was actually in the data

The training data is 463 recorded conversations, each with a task, the commands and their output.

{{< diagram "ldr-data-mix" "One square per training conversation. More than half are troubleshooting" >}}

The commands were run on a real cluster, but the model did not choose them. A script wrote every conversation from the known solution : a few diagnosis commands, then the fix. Here is one :

{{< diagram "ldr-scripted-trace" "The events name the missing key. The right key is never read from the cluster : the answer and the patch both come from the hidden task definition. Output is trimmed. Hover or tap a step number to see it alone" >}}

Nothing in that conversation reads the ConfigMap. The sentence "ConfigMap has LOG_LEVEL" is the task's internal fault label, copied word for word, and the patch is its stored solution. My model was shown how to announce a fix, not how to find one.

Looking across the whole set :

- `describe` appears in 171 conversations and `get events` in 92, but `logs` in only 22.
- The 265 troubleshooting conversations contain only 33 distinct fixes and 30 diagnosis sequences.
- Each automatic fault generator injected the same value every time, such as a `4Mi` memory limit or port `9999`.

I believe this is a large part of the ceiling. I have not proven it : no experiment here isolates the effect of the data.

**Lesson : read your training data, conversation by conversation, before blaming the model.**

## What I take into the next loop

1. Evaluate the exact thing you ship, on the precision you trained it for.
2. One seed is an anecdote. Compare recipes over several seeds.
3. Check that reinforcement learning has something to learn from.
4. Measure the ceiling with a bigger model before tuning the small one further.
5. Read the training data before blaming the model.

Next loop : a new challenger appears.

> TODO(author): say how AI agents were used on the project and on this post.
