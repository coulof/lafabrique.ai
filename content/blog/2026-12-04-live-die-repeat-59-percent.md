---
date: 2026-12-04
title: "Live, Die, Repeat #1: 59.7%, and Then I Woke Up"
slug: "live-die-repeat-59-percent-and-then-i-woke-up"
description: "A humbling journey through model fine-tuning, part 1: a small model that learns to operate Kubernetes, a score that climbs run after run, and the day it all reset."
family: "ai"
subtopic: "Fine-tuning"
categories:
  - "AI"
  - "Kubernetes"
authors:
  - "coulof"
callouts:
  - {value: "59.7%", label: "on 67 tasks the model had already seen solved"}
  - {value: "17.0%", label: "first score on 27 tasks it had never seen"}
  - {value: "0", label: "tasks that changed outcome after the first reinforcement learning run"}
draft: true
---

*Live. Die. Repeat. A humbling journey through model fine-tuning, in five loops.*

The plan fit on one line : take a 1.5B parameter model, teach it to operate Kubernetes, and run it on my own hardware.

<!--more-->

Why this project:

- I was testing [Liz](https://documentation.suse.com/cloudnative/rancher-ai/1.1.0/en/introduction.html).
- I was taking the [Data Architect course](https://executive-education.telecom-paris.fr/fr/data-architect) at Télécom Paris.
- I work with customers who run dark sites with limited GPU resources.

So why not make a lightweight model specialized in Kubernetes?

## Live : a model, a cluster and a score

The student is [Qwen2.5-Coder-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct), trained on an Apple Silicon Mac. I picked it because, at the time, it was the most popular lightweight open-weight model for terminal and coding work. The tasks are things you and I do all week : scale a Deployment, write a NetworkPolicy, create a custom resource, find out why a pod does not start.

> TODO(author): check the popularity claim. The llm-k8s decision record 0004 names Qwen3-1.7B as the primary student and this model as the secondary baseline : say why you switched.

Everything SUSE does is fully open source (RKE2, K3s, Harvester), and so are the projects underneath (Kubernetes, Gateway API and friends). I assume the base model has already seen their code and APIs during its training. The game is not to teach it Kubernetes, but to specialize it.

### The harness : judge the cluster, not the answer

A convincing answer fixes nothing if the cluster is still broken. So every task runs against a real API server in a [kind](https://kind.sigs.k8s.io/) cluster. The harness sets the scene, lets the model call `kubectl` through a sandbox, then reads the cluster state. The model's own summary does not count.

{{< diagram "ldr-harness-loop" "One attempt: clean the namespaces, set up the task, let the model act, then let the verifier read the cluster. The network is a sketch, not the real weights" >}}

### The two agents that keep tasks honest

A task can be broken in two ways : impossible to solve, or already solved before the model does anything. Two fake agents catch both. The **oracle** replays the reference fix and must pass. The **noop** agent does nothing and must fail.

{{< diagram "ldr-oracle-noop" "A task is only trusted when the oracle passes it and the noop agent fails it" >}}

### Two ways to teach

**SFT** (supervised fine-tuning) shows the model recorded conversations and asks it to imitate them. **GRPO** (group relative policy optimization) lets the model try a task several times, then pushes it toward the attempts that scored better than the rest of the group.

> TODO(author): link references from the course for SFT and GRPO.

{{< diagram "ldr-sft-grpo" "SFT copies examples, GRPO compares the model's own attempts. A sketch : weights, commands and results are made up" >}}

### The climb

The untouched model passed 6 of 67 tasks. Then I iterated : more examples, better formatting, a lower learning rate, custom resources in the training data. Almost every run beat the one before.

{{< diagram "ldr-contaminated-runs" "Pass rate on the 67 tasks, by evaluation time. After the base model, the training had seen these tasks, so the scores measure recall" >}}

Seven SFT runs, from 4.5% to 59.7%. It felt great.

It was thrilling to come up with new ideas and see major bumps, even if... it is wrong almost half the time.

> TODO(author): what you were about to do next with 59.7%.

> TODO(author): the leak fix was committed at 08:23, on a branch, before the 59.7% commit at 09:33. Check that "Then I woke up" tells it the way it happened.

## Die : the exam was in the textbook

The code that built the training examples loaded the evaluation tasks. For each one it wrote a trace from the reference solution, plus three rephrasings of the question. The model was sitting an exam whose answers it had studied.

{{< diagram "ldr-leak" "The leak: the 67 tasks used for scoring also produced the training data. The thick path pictures memorization, it was not measured, and the new task is an illustration" >}}

> TODO(author): how you found it, and how it felt.

### And the reinforcement learning did nothing

My first GRPO run finished, and kept all the gains of the SFT run it started from. No regression! In fact it matched that run on every single one of the 67 tasks : **same pass, same fail**.

The training loader had **silently dropped two fields** from each scenario : the manifests that inject the fault, and the namespaces the model may touch. The sandbox denies by default, so **every command was rejected**. Every attempt got the same reward, nothing was better than anything else, and the model was **saved unchanged**.

A training run that does nothing looks a lot like a training run that works. Only a **task by task comparison** told them apart.

## Repeat : wake up, and keep what you learned

On the same day I rebuilt the evaluation :

- The 67 old tasks became **training** tasks. A new **dev** set of 27 tasks got its own namespaces, workloads and resource names.
- A leak check compares training data against hashed words of the held out prompts, so the training code never reads them.
- A test fails the build if the data or training code loads a held out split.
- Every report now carries a confidence interval, and two runs can be compared task by task.

The first honest score of my trained model was 17.0%.

{{< diagram "ldr-wake-up" "One square per task, filled squares count passes. Left and right use different tasks : compare the two held-out grids, not across the line" >}}

Under the next version of the harness, with greedy decoding, the same adapter passed 10 of 27 tasks, against 2 of 27 for the untouched model. So the training had taught it something. Just far less than I thought, and the number also depends on how you measure.

### How long it took

Not long : the recorded training runs took between one minute and 30 minutes each.

{{< diagram "ldr-timeline" "Training time on an Apple Silicon Mac, run by run. Evaluation and data preparation are not counted" >}}

> TODO(author): the mood after the reset, and what made you start again.

## What I take into the next loop

1. Hold out evaluation tasks **before** writing the first training example.
2. Automate the leak check. Good intentions do not scale.
3. Compare checkpoints task by task, not by their total.
4. Check that your tasks can be passed, and cannot be passed by doing nothing.

Next loop : five weeks later, a much bigger GPU, and the long grind to make 1.5B parameters smarter. It starts with a model that could not say `<tool_call>`.
