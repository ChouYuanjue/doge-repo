<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/doge-mark-dark.svg">
    <img src="assets/doge-mark.svg" width="66" height="66" alt="Doge">
  </picture>
</p>

<h1 align="center">Doge-SAGE</h1>

<p align="center"><strong>Stateful Agent Governance and Execution for Scientific Communities</strong></p>

<p align="center">
  <a href="#quick-start">Deploy</a> · <a href="doge-v5/HELP.md">Commands</a> · <a href="docs/research.md">Research</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-GPL--3.0-575d56?style=flat-square" alt="GPL-3.0"></a>
  <a href="doge-v5/RUNTIME.md"><img src="https://img.shields.io/badge/Python-3.12-575d56?style=flat-square" alt="Python 3.12"></a>
  <a href="doge-v5/RUNTIME.md"><img src="https://img.shields.io/badge/AstrBot-4.27.x-575d56?style=flat-square" alt="AstrBot 4.27.x"></a>
</p>

Most agent workflows begin in a dedicated session: someone has already chosen the task and its context. A group does not grant the agent that luxury. Several people share a single conversation, pursue different threads of work, and refer to things they or the agent made earlier. **What should an agent do when the conversation is shared, but the work is not a single thread?**

Doge is an open-source agent system that runs in QQ groups, with tools for computation, scientific discovery, language, and play. The operating principle is simple: **one capability layer, two ways to use it.** Invoke a tool directly to get its output, or let the agent choose and combine tools in natural language. Either way, the work runs through the same underlying implementations.

<p align="center"><a href="assets/doge-sage-overview.svg"><img src="assets/doge-sage-overview.svg" width="900" alt="Doge-SAGE architecture: concurrent group requests, event-local execution, and a shared scientific workbench"></a></p>
<p align="center"><sub>Doge-SAGE system overview · <a href="assets/doge-sage-overview.svg">Vector figure</a> · <a href="https://www.runnelzhang.com/posters/doge-sage">Original research poster</a></sub></p>

## What people do with Doge

| Use it to | Start here |
| --- | --- |
| **Compute and see.** Solve a symbolic equation, explore an Ising model, or draw a Fourier reconstruction from an image. | [Math and scientific playground](doge-v5/PLAYGROUND.md) · [Commands](doge-v5/HELP.md) |
| **Ask questions backed by sources.** Look up papers, inspect a protein record, or render a diagram for the group. | [Academic tools](doge-v5/ACADEMIC.md) · [Typesetting](doge-v5/TYPESET.md) |
| **Play and explore together.** Continue the group's cellular automaton, look up a Tangut word, or start a game. | [Commands and examples](doge-v5/HELP.md) |

Try these in a group with Doge installed:

```text
/math solve x^2-5*x+6=0 --var x
/lab ising 2.269 240
/lang tangut lookup 中國
```

## How it works

- **One capability layer, two interfaces.** Domain tools and the registry-backed bridge reuse the command implementations. A group-level module switch applies to both commands and agent tools.
- **Tool output is not model output.** Doge delegates computation, retrieval, and rendering to concrete implementations. It surfaces tool failures rather than substituting invented data.
- **State with different lifetimes.** The optional [group-context patch](doge-v5/patches/astrbot_plugin_group_chat_plus/manifest.json) separates stable prompt material from turn-local state and uses different context windows for deciding whether to reply and composing the reply. The prompt stays bounded without deleting conversation history.
- **Presentation is a separate decision.** The agent can inspect several results and choose which captured images to show, while a direct command returns the underlying output.

[Capability-layer detail](assets/capability-system.svg) · [Architecture](doge-v5/PLUGIN_ARCHITECTURE.md) · [Result policy](doge-v5/TRUTHFULNESS.md) · [Research questions and evaluation design](docs/research.md)

## Research: the state of shared work

Three people are revising two outputs in the same conversation. A fourth says: “Keep the shape from the first one, but use the settings from the version we just changed.” The tool is easy to invoke. The hard part is working out which object to change and where each input came from.

Doge uses ordinary group interactions as a setting for studying that problem. We want to understand what a shared agent should remember about **objects, versions, and participants** so that a person can join, revise, or resume an ongoing activity in conversation. The same question arises when people reconstruct a scientific plot or build on a joke.

[Read the research agenda and evaluation design](docs/research.md) · [Inspect the current implementation](doge-v5/PLUGIN_ARCHITECTURE.md)

## Quick start

Doge v5 targets **AstrBot 4.27.x** with **Python 3.12**. Start with a working [AstrBot deployment](https://docs.astrbot.app/) configured for QQ Official or NapCat/OneBot. Point `ASTRBOT_ROOT` to that installation:

```bash
git clone https://github.com/ChouYuanjue/doge-repo.git
cd doge-repo

ASTRBOT_ROOT=/path/to/AstrBot
python3.12 doge-v5/tools/materialize_plugins.py \
  --dest "$ASTRBOT_ROOT/data/plugins" --profile default --dry-run
```

The dry run previews the plugins for the default profile. Install them and apply Doge's runtime profile:

```bash
python3.12 doge-v5/tools/materialize_plugins.py \
  --dest "$ASTRBOT_ROOT/data/plugins" --profile default --mode symlink --force
python3.12 doge-v5/tools/install_runtime_profile.py --runtime "$ASTRBOT_ROOT"
```

Reload AstrBot and send **`/help`** in the connected QQ group. A Doge help card (or its text fallback) is the first check. For provider setup, plugin dependencies, and platform details, see the [v5 deployment guide](doge-v5/README.md).

## Explore the repository

- [Contribute to Doge](CONTRIBUTING.md) · [Capability registry](doge-v5/plugins/doge_shared/resources/capability_registry.json) · [Plugin manifest](doge-v5/plugin_manifest.json)
- [v5 runtime](doge-v5/RUNTIME.md) · [Architecture and platform adapters](doge-v5/ARCHITECTURE.md) · [Third-party components](doge-v5/THIRD_PARTY.md)
- [Project history](doge-v5/LEGACY.md): earlier CQP, Mirai, and AstrBot generations remain in `doge-v2`–`doge-v4`.

Doge is released under the [GPL-3.0 license](LICENSE).
