<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/doge-mark-dark.svg">
    <img src="assets/doge-mark.svg" width="74" height="74" alt="Doge-SAGE">
  </picture>
</p>

<h1 align="center">Doge-SAGE</h1>

<p align="center"><strong>Stateful Agent Governance and Execution for Scientific Communities</strong></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-GPL--3.0-53635e?style=flat-square" alt="GPL-3.0"></a>
  <a href="doge-v5/RUNTIME.md"><img src="https://img.shields.io/badge/Python-3.12-53635e?style=flat-square" alt="Python 3.12"></a>
  <a href="doge-v5/RUNTIME.md"><img src="https://img.shields.io/badge/AstrBot-4.27.x-53635e?style=flat-square" alt="AstrBot 4.27.x"></a>
  <a href="doge-v5/ARCHITECTURE.md"><img src="https://img.shields.io/badge/QQ-Official%20%7C%20OneBot-53635e?style=flat-square" alt="QQ Official and OneBot"></a>
</p>

<p align="center">
  <a href="#system-architecture">Architecture</a> · <a href="#quick-start">Deploy</a> · <a href="doge-v5/HELP.md">Commands</a> · <a href="docs/research.md">Research</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

**A slow tool call should not hold up the whole group.**

Doge-SAGE is a self-hosted, open-source agent for QQ groups. It runs scientific tools, looks up sources, and takes part in group activities without turning everyone’s requests into a single queue. On AstrBot 4.27, messages that wake Doge start independent runs in the same conversation; the runtime serializes the history write, not the whole model-and-tool loop.

## System architecture

The system separates **who is asking**, **what may run**, and **what gets written back**. That distinction matters in a group: two messages can share a conversation without sharing one execution lifecycle.

```mermaid
flowchart TB
    G["QQ Official / OneBot"] --> M["Messages in one group"]
    subgraph Runtime["Doge-SAGE runtime"]
      direction LR
      C["Direct command"] --> T["Shared domain handlers"]
      E["Agent event"] --> X["Event context"] --> A["Independent run"]
      A <-->|"tool / result"| T
      A --> D["New history tail"] --> K["Merge into latest history"]
    end
    M --> C
    M --> E
    subgraph Shared["State and capabilities"]
      direction LR
      H[("Shared conversation")]
      R["Per-group capability policy"]
    end
    H --> X
    K --> H
    R --> T
    T --> P["Presentation"]
    A --> P
    T --- W["Compute · retrieve · render · play"]
```

**Execution.** An admitted message gets its own runner and stop callback. Model calls and tool work may overlap for two events in one conversation. When a run completes, Doge reloads the latest history under a short, per-conversation lock and merges the new material. A short request does not have to sit behind a longer one simply because both arrived in the same room. [Read the runtime implementation](doge-v5/plugins/doge_shared/parallel_agent.py).

**Capabilities.** A slash command bypasses the model. A natural-language request can select and combine tools. Both use the same domain handlers, and the group’s module policy applies to both. The [capability registry](doge-v5/plugins/doge_shared/resources/capability_registry.json) also drives public help and canonical usage accounting, so aliases and tool entry points do not become independent inventories.

**State and presentation.** The optional [group-context adaptation](doge-v5/patches/astrbot_plugin_group_chat_plus/manifest.json) separates stable prompt material from turn-local context and distinguishes the decision to reply from the construction of that reply. A tool can produce a chart without posting it immediately: the agent can inspect event-local media and choose what to publish, while the direct command still offers the tool’s output. [Plugin architecture](doge-v5/PLUGIN_ARCHITECTURE.md) · [Result contracts](doge-v5/TRUTHFULNESS.md).

### Execution example: two requests, one conversation

Someone starts a time-consuming visualization. While it is running, another person asks a short question. The short run can finish first. When the first run eventually completes, Doge reads the latest history and merges the new material rather than replacing the other person’s completed turn with an older snapshot.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/shared-runs-dark.svg">
  <img src="assets/shared-runs.svg" width="760" alt="A starts first; B starts later and finishes first; A writes back to history that already contains B.">
</picture>

The figure shows an example execution order, not a latency measurement. Separate runs can start from the same saved history: an active run need not see another run’s unfinished work. The lock covers merges of conversation history in the runtime process; it does not serialize all tool effects.

## A workbench, not just a chat interface

A group can run a calculation, look up a reference, and start a game without switching bots or asking the model to invent an answer. These are representative things Doge can do today:

| Try | What the group gets |
| --- | --- |
| `/math solve x^2-5*x+6=0 --var x` | A direct symbolic calculation; an input and result that can be checked independently of a model’s explanation. |
| `/lab ising 2.269 240` | A parameterized scientific visualization. Change the temperature and compare the resulting patterns. |
| `/paper search <query>` | Literature results from the configured retrieval tools, with the records needed to follow up. |
| `/lang tangut lookup <query>` | Dictionary-grounded lexical results. The language tools distinguish lookup from translation and rendering. |
| `/lab life continue` | Another step in the group’s current cellular-automaton run, using the saved board instead of starting over. |

Use a command when you know the operation and want its direct output. Use natural language when you want the agent to pick tools or combine multiple results. The two paths reach the same domain implementations, so a computation available to the agent is not a separate, hidden implementation.

### Three ways to use the workbench

**From a question to evidence.** Start with a paper search, follow a record into its source, and use a diagram or typeset response to bring the result back to the group. The [academic tools](doge-v5/ACADEMIC.md) and [typesetting tools](doge-v5/TYPESET.md) use the same interfaces as other Doge capabilities.

**From an idea to a manipulable example.** In the [scientific playground](doge-v5/PLAYGROUND.md) the parameters are visible: change a boundary condition, a temperature, or a frequency and compare the response. Tools do the computation; the agent can help decide which comparison is worth looking at.

**From a one-shot reply to a shared activity.** Conway’s Life keeps a board for the group and accepts a later continuation. Language tools expose dictionary lookup and surface forms, and games have explicit commands. That range of uses makes the group a real operating environment, not just a chat skin for one benchmark.

## Quick start

Doge v5 targets **AstrBot 4.27.x** with **Python 3.12**. Start with a working [AstrBot deployment](https://docs.astrbot.app/) configured for QQ Official or NapCat/OneBot. Point `ASTRBOT_ROOT` to that installation:

```bash
git clone https://github.com/ChouYuanjue/doge-repo.git
cd doge-repo

ASTRBOT_ROOT=/path/to/AstrBot
python3.12 doge-v5/tools/materialize_plugins.py \
  --dest "$ASTRBOT_ROOT/data/plugins" --profile default --dry-run
```

<details>
<summary>Install plugins, apply the runtime profile, and verify the first reply</summary>

The dry run previews the plugins for the default profile. Install them and apply Doge's runtime profile:

```bash
python3.12 doge-v5/tools/materialize_plugins.py \
  --dest "$ASTRBOT_ROOT/data/plugins" --profile default --mode symlink --force
python3.12 doge-v5/tools/install_runtime_profile.py --runtime "$ASTRBOT_ROOT"
```

Reload AstrBot and send **`/help`** in the connected QQ group. A Doge help card (or its text fallback) is the first check. For provider setup, plugin dependencies, and platform details, see the [v5 deployment guide](doge-v5/README.md).

</details>

## Research direction

An independent run can still pick the wrong object: “use the first plot’s geometry and the latest wavelength” may refer to two different turns and two different outputs. The current runtime makes this a useful design problem rather than assuming that the last message defines the task. Our [research notes](docs/research.md) separate task reference from scheduling and spell out a comparison between chat history, flat result references, and structured provenance. The same problem appears in collaborative science and in everyday creative play.

[Runtime architecture](doge-v5/ARCHITECTURE.md) · [Result contracts](doge-v5/TRUTHFULNESS.md) · [Research poster](https://www.runnelzhang.com/posters/doge-sage) · [Archived vector redraw](assets/doge-sage-overview.svg)

## Explore the repository

- [Contribute to Doge](CONTRIBUTING.md) · [Capability registry](doge-v5/plugins/doge_shared/resources/capability_registry.json) · [Plugin manifest](doge-v5/plugin_manifest.json)
- [v5 runtime](doge-v5/RUNTIME.md) · [Architecture and platform adapters](doge-v5/ARCHITECTURE.md) · [Third-party components](doge-v5/THIRD_PARTY.md)
- [Project history](doge-v5/LEGACY.md): earlier CQP, Mirai, and AstrBot generations remain in `doge-v2`–`doge-v4`.

Doge is released under the [GPL-3.0 license](LICENSE).
