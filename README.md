<p align="center"><img src="assets/doge-mark.svg" width="96" height="96" alt="Doge logo"></p>

<h1 align="center">Doge</h1>

<p align="center"><strong>Group chat as an environment for tool-using agents.</strong></p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="doge-v5/HELP.md">Command reference</a> ·
  <a href="docs/research.md">Research</a> ·
  <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-29453c?style=flat-square" alt="GPL-3.0 license"></a>
  <a href="doge-v5/RUNTIME.md"><img src="https://img.shields.io/badge/Python-3.12-29453c?style=flat-square" alt="Python 3.12"></a>
  <a href="doge-v5/RUNTIME.md"><img src="https://img.shields.io/badge/AstrBot-4.27.x-29453c?style=flat-square" alt="AstrBot 4.27.x"></a>
  <a href="doge-v5/ARCHITECTURE.md"><img src="https://img.shields.io/badge/QQ-Official%20%7C%20OneBot-29453c?style=flat-square" alt="QQ Official and OneBot"></a>
  <a href="https://github.com/ChouYuanjue/doge-repo/stargazers"><img src="https://img.shields.io/github/stars/ChouYuanjue/doge-repo?style=flat-square&color=29453c" alt="GitHub stars"></a>
</p>

**When several people share one agent, who decides what it is working on?** In a dedicated session, a person usually chooses the workspace and task before the agent acts. In an ordinary group chat, questions, experiments, and jokes arrive interleaved. The conversation is the interface, but the work is happening across tools.

Doge is an open-source QQ bot built around that setting. A slash command gives you a tool's direct output; a natural-language request lets the agent select and combine tools. The two paths share implementations. A single capability registry also drives help, usage accounting, and the agent's tool inventory.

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

```mermaid
flowchart LR
    Q["QQ group chat"] --> C["Direct command"]
    Q --> A["Agent · tool selection and composition"]
    C --> D["Domain plugins"]
    A --> D
    R["Capability registry"] --> C
    R --> A
    R --> H["Help and usage accounting"]
    D --> P["Text, plots, diagrams and other media"]
```

- **One capability layer, two interfaces.** Domain tools and the registry-backed bridge reuse the command implementations. A group-level module switch applies to both commands and agent tools.
- **Tool output is not model output.** Doge delegates computation, retrieval, and rendering to concrete implementations. It surfaces tool failures rather than substituting invented data.
- **Presentation is a separate decision.** The agent can inspect several results and choose which captured images to show, while a direct command returns the underlying output.
- **A playground and a research platform.** A scientific visual, a linguistic query, and a game run through the same architecture. Real interactions motivate our research on how an agent binds a request to the right object when several people share one conversation.

[Architecture](doge-v5/PLUGIN_ARCHITECTURE.md) · [Result policy](doge-v5/TRUTHFULNESS.md) · [Research questions and evaluation design](docs/research.md)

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
