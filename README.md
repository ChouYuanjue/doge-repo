# Doge-SAGE

**A slow tool call should not hold up the whole group.**

Doge-SAGE is a self-hosted, open-source agent for QQ groups. It runs scientific tools, looks up sources, and takes part in group activities without turning everyone’s requests into a single queue. On AstrBot 4.27, messages that wake Doge start independent runs in the same conversation; the runtime serializes the history write, not the whole model-and-tool loop.

[Quick start](#quick-start) · [Commands](doge-v5/HELP.md) · [Source](doge-v5/plugins/doge_shared/parallel_agent.py) · [Research notes](docs/research.md) · [简体中文](README.zh-CN.md)

## What changes in a group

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

## Architecture

**Event-local execution; shared history.** [Doge Core](doge-v5/plugins/doge_core/main.py) installs the [parallel runtime adaptation](doge-v5/plugins/doge_shared/parallel_agent.py) for AstrBot 4.27. A stop callback belongs to the event that started the run. At save time, the adapter reuses AstrBot’s proposed update, then takes a per-conversation lock, reloads the newest history, and merges the run’s additions. The merge path handles both an appended suffix and an upstream history rewrite.

**One capability contract.** The [registry](doge-v5/plugins/doge_shared/resources/capability_registry.json) records canonical commands, aliases, input structure, and availability. It drives the generated help, normalized usage statistics, and the agent’s command bridge. Disabling a capability for a group governs both direct and agent-mediated calls.

**Bounded context and intentional output.** The optional [group-context adaptation](doge-v5/patches/astrbot_plugin_group_chat_plus/manifest.json) keeps stable prompt material separate from turn-local context, and uses different windows for reply decisions and reply generation. The [tool bridge](doge-v5/PLUGIN_ARCHITECTURE.md) can hold rendered images as event-local assets until the agent chooses what to send.

## Research direction

An independent run can still pick the wrong object: “use the first plot’s geometry and the latest wavelength” may refer to two different turns and two different outputs. The current runtime makes this a useful design problem rather than assuming that the last message defines the task. Our [research notes](docs/research.md) separate task reference from scheduling and spell out a comparison between chat history, flat result references, and structured provenance. The same problem appears in collaborative science and in everyday creative play.

[Runtime architecture](doge-v5/ARCHITECTURE.md) · [Result contracts](doge-v5/TRUTHFULNESS.md) · [Research poster](https://www.runnelzhang.com/posters/doge-sage) · [Archived vector redraw](assets/doge-sage-overview.svg)

## Explore the repository

- [Contribute to Doge](CONTRIBUTING.md) · [Capability registry](doge-v5/plugins/doge_shared/resources/capability_registry.json) · [Plugin manifest](doge-v5/plugin_manifest.json)
- [v5 runtime](doge-v5/RUNTIME.md) · [Architecture and platform adapters](doge-v5/ARCHITECTURE.md) · [Third-party components](doge-v5/THIRD_PARTY.md)
- [Project history](doge-v5/LEGACY.md): earlier CQP, Mirai, and AstrBot generations remain in `doge-v2`–`doge-v4`.

Doge is released under the [GPL-3.0 license](LICENSE).
