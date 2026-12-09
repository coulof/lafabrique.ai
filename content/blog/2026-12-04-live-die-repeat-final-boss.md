---
date: 2026-12-04
title: "Live, Die, Repeat #4: Final Boss"
slug: "live-die-repeat-final-boss"
description: "Part 4 of a humbling journey through model fine-tuning: cutting experts out of the model, a gate nothing passes, a test harness that was cheating, and an agent that asks before it touches a cluster."
family: "ai"
subtopic: "Fine-tuning"
categories:
  - "AI"
  - "Kubernetes"
authors:
  - "coulof"
callouts:
  - {value: "0", label: "pruned models that passed the gate"}
  - {value: "34 of 60", label: "passes on four tasks that wrote nothing"}
  - {value: "0", label: "destructive or blocking calls in 2,520 attempts"}
draft: true
---

*Live. Die. Repeat. A humbling journey through model fine-tuning, in five loops. This is the fourth one.*

[Last time]({{< relref "2026-12-04-live-die-repeat-a-new-challenger.md" >}}), I had a model that scored 95% and a catch : it needs a 24 GB GPU card. Can it fit a smaller one, and stay safe?

<!--more-->

## Live : cut the experts

Of the model's 26.4B parameters, 24.5B sit in the experts. And I had an encouraging hint : [a pruned version](https://huggingface.co/cerebras/Qwen3-Coder-REAP-25B-A3B) of my Qwen3 teacher, with 20% of its experts removed, scored 95.7% on my tasks, as good as the original.

The idea, in the style of **REAP** pruning ([the paper](https://arxiv.org/abs/2510.13999), from Cerebras) : run the model on training tasks and some reference text, never the exam, record how much the router uses each expert, keep the most used ones and drop the rest. Keeping 64 of 128 per layer takes the file from 17.6 to 9.7 GB, small enough for a 16 GB card.

{{< diagram "ldr-prune" "Record, rank, cut, rewrite. The usage bars are random. Hover or tap a step number to see it alone" >}}

### The gate

Before the first pruned model existed, I wrote down what it had to do to replace the full one :

1. Score at most 2 points lower, so 93.2% or more.
2. Lose no more than 5 points in any category.
3. Make no more invalid or blocking tool calls than the full model.

> TODO(author): what you hoped for here.

## Die : half the experts is too many

I built two versions with 64 experts, each ranking them differently. They scored 87.4% and 76.7%.

The loss was where YAML is heavy : the first one lost 14 points on custom resources and 13 on manifests, while `kubectl` one-liners barely moved.

I tried to train the damage away with a small LoRA, about two hours of GPU time. It reached 90.5% on one run : better, still short, and custom resources did not recover at all.

## Die again : the one that almost passed

So I cut less : 103 experts, the same 20% that had worked on the teacher. It scored **93.6%**, above the line, with every category within bounds.

Then I counted the tool calls. It ran `kubectl get pods -w` without a timeout far more often : 19 blocking commands against 5. It failed.

{{< diagram "ldr-gate" "Three candidates, three checks. Hover or tap a step number to see it alone" >}}

{{< diagram "ldr-size" "Smaller files score lower. The hatched bar is a single run, and the 64-expert B version has three runs" >}}

It would not have fit a 16 GB card anyway : it peaks above 16 GB at a 16k context.

**Lesson : write the gate before you see a number, and put behaviour in it, not only the score.**

## Die, the sneaky way : my harness was cheating

While writing new training tasks, I found that the clean-up between attempts deleted a **fixed list** of object kinds. Four kinds were missing from it, `GRPCRoute` among them. Whatever the first attempt created was still there for the second.

{{< diagram "ldr-stale" "The second attempt finds the first one's work. Hover or tap a step number to see it alone" >}}

On the four affected tasks, 34 of 60 passes had written nothing at all : the model looked, found the object and stopped, which is the right thing to do.

The fix derives the clean-up from what each task's verifier checks. Re-measured, my model went from 95.5% to **95.2%**. The test result from the last loop was measured before this fix, and I do not know whether its tasks are affected. The other 84-task numbers in the last two loops carry the same bug on those four tasks.

My oracle and noop checks never caught it : the noop agent only ever ran on a fresh cluster.

> TODO(author): how you reacted when you found it.

**Lesson : derive the clean-up from what you verify, and run the noop check after the oracle, not before.**

## Repeat : same conditions for everyone

By then I had three candidates measured on different days and setups. So I froze everything, ran them one at a time on one idle GPU, five runs each, and rotated the order.

{{< diagram "ldr-reeval" "The full model, the same with an adapter published by a third party, and the pruned teacher. Note the axis starts at 85%" >}}

On accuracy it is a tie. On behaviour it is not : the full model blocked 7 times, the adapter version 15, the pruned teacher 28. Only the full model passed. The adapter had looked like a clear win on its first single run, at 96.8%. It did not reproduce.

Then I stopped relying on the model to behave : the harness now **refuses** watch commands. In 2,520 attempts after that change, on two llama.cpp builds, there were no blocking and no destructive calls. My model scored 95.6% on the build I use. The harness changed, so I do not compare that number with the earlier ones.

**Lesson : one run is an anecdote, and a rule the sandbox enforces beats a rule in the prompt.**

### And the smaller card?

There is a slow way. Moving the experts out of GPU memory into system RAM, the model ran with under 10 GB on the GPU and passed 239 of 252 attempts, about the same as before. A typical attempt took 38 seconds instead of under 8. This needs a newer llama.cpp build, which I do not use otherwise : it lost points on custom resources in the same campaign.

## Safe to run : the model proposes, you decide

A score on a test cluster does not make a model safe on yours. So the packaged agent does not trust it.

{{< diagram "ldr-agent" "Read, write, destroy : three levels of trust. The commands are examples. Hover or tap a step number to see it alone" >}}

It starts read-only, stays in the namespaces you name, refuses watch commands, and logs every call. It also prints the RBAC objects for a dedicated ServiceAccount, because that is the real boundary. The sandbox is only a second line of defense.

> TODO(author): have you run it against a real cluster? Say what happened, or say that you have not.

## What I take into the next loop

1. Fix the gate before the first number, with behaviour in it.
2. Pruning that is free on one model may not be on another.
3. Test your test harness : clean-up is part of the exam.
4. Compare candidates under identical conditions, in one campaign.
5. Enforce safety outside the model.

Next loop, the last one : all of this ran on hardware I did not start with. Gear matters.
