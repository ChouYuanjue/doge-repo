<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/wordmark-dark.svg">
    <img src="assets/wordmark.svg" width="362" alt="Doge-SAGE">
  </picture>
</p>

<p align="center"><strong>Stateful Agent Governance and Execution for Scientific Communities</strong></p>

<p align="center">
  <a href="docs/research.md"><strong>Research</strong></a> &nbsp;·&nbsp; <a href="https://www.runnelzhang.com/posters/doge-sage">Poster</a> &nbsp;·&nbsp; <a href="#system-architecture">Architecture</a> &nbsp;·&nbsp; <a href="doge-v5/HELP.md">Commands</a> &nbsp;·&nbsp; <a href="#quick-start">Self-host</a> &nbsp;·&nbsp; <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="doge-v5/README.md"><img alt="Doge v5" src="https://img.shields.io/badge/Doge-v5-107461?style=flat-square&amp;labelColor=263a54"></a>
  <a href="doge-v5/RUNTIME.md"><img alt="AstrBot 4.27.x" src="https://img.shields.io/badge/AstrBot-4.27.x-107461?style=flat-square&amp;labelColor=263a54"></a>
  <a href="doge-v5/RUNTIME.md"><img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-107461?style=flat-square&amp;labelColor=263a54"></a>
  <a href="doge-v5/ARCHITECTURE.md"><img alt="QQ Official | OneBot" src="https://img.shields.io/badge/QQ-Official%20%7C%20OneBot-107461?style=flat-square&amp;labelColor=263a54"></a>
  <a href="LICENSE"><img alt="License GPL-3.0" src="https://img.shields.io/badge/License-GPL--3.0-107461?style=flat-square&amp;labelColor=263a54"></a>
</p>

**How does a group chat agent tell “mine” from “ours”?** When two people say “draw mine,” they mean different images. When one says “keep going,” they may mean the simulation someone else started.

Doge-SAGE is a self-hosted **multi-user agent for QQ groups**. It runs overlapping requests independently, selects inputs by speaker or session, and merges completed turns into one conversation history.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/architecture-dark.svg">
  <img src="assets/architecture.svg" width="100%" alt="Two speakers request Fourier drawings. Each runner uses its own speaker’s image. Bob finishes first, and Alice appends to the updated history.">
</picture>

*Figure 1. Two speakers, one conversation.* Both speakers ask for a Fourier drawing of their own upload. Run B finishes first; run A adds its turn to the history that already contains B.

## System architecture

Messages arrive in one stream, but the tasks they describe can belong to different people and finish out of order. Doge separates three decisions: which object a request acts on, which work can overlap, and when the result becomes part of the conversation.

### Whose image does the agent use?

Alice uploads a drawing. Bob posts another. Both send `/fourier image 64 160`. A lookup for the newest image in the room would give Bob’s drawing to both runs.

Doge’s [material resolver](doge-v5/plugins/doge_shared/materials.py) checks the current attachment first, then a quoted attachment, then recent material from **the same sender in the same session**. The default cache window is five minutes. Quoting another member’s image lets the sender deliberately switch subjects. The [Fourier renderer](doge-v5/plugins/doge_playground/fourier.py) then traces the chosen contours with rotating vectors.

### Which request finishes first?

A conversation-wide queue makes a short request wait for a long render. Giving each run permission to replace the entire transcript risks losing the earlier reply. Doge lets the runs overlap and serializes the history writes for each conversation.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/shared-runs-dark.svg">
  <img src="assets/shared-runs.svg" width="760" alt="A starts first. B starts later and commits first. A appends its turn to the history containing B.">
</picture>

**Read.** In [AstrBot’s native runner](doge-v5/ARCHITECTURE.md), each wake event has a starting history, a current message and its own stop callback. Alice and Bob can both read `H₀`. Even with the same starting history, each run receives a different image.

**Execute.** Model calls and tool work can overlap. The optional [group context adapter](doge-v5/patches/astrbot_plugin_group_chat_plus/manifest.json) separates deciding when to speak from composing the answer. That lets the reply use the current speaker’s context while keeping the [persona](doge-v5/PERSONA.md) stable across turns.

**Commit.** The [history writer](doge-v5/plugins/doge_shared/parallel_agent.py) takes a short in-process lock for that conversation and reads the latest saved history. On a normal append it strips the starting prefix from the proposed transcript and adds only the new entries. If Bob commits first, Alice proposes `H₀ + A` but the writer saves `H₀ + B + A`. The [merge rules](docs/research.md#history-at-commit-time) also cover repeated tails and context compression.

### What survives a turn?

| State | Scope | What the next person can do |
| --- | --- | --- |
| [Recent uploads](doge-v5/plugins/doge_shared/materials.py) | Sender × session × media type | Refer to their own upload after another person posts theirs. |
| [Conversation history](doge-v5/plugins/doge_shared/parallel_agent.py) | Conversation | Discuss the two drawings once both replies arrive. |
| [Life board](doge-v5/plugins/doge_shared/life_state.py) | Platform session | Load the grid, generation, rule and boundary, then advance that exact configuration. |
| [Media assets](doge-v5/plugins/doge_shared/agent_bridge.py) | Current event | See the GIF that Doge selects for the group. Its temporary tool handle expires with the event. |
| [Module policy](doge-v5/plugins/doge_shared/module_control.py) | Group | Use the same enabled modules through chat and direct commands. |

The distinction becomes visible when the speaker changes. Switching from Alice to Bob changes the default image. Switching speakers in a shared game preserves the board. The tool determines the scope of the lookup.

### One implementation for chat and commands

Doge v5 ships with **[29 default plugins](doge-v5/plugin_manifest.json)**. The [command guide](doge-v5/HELP.md) covers **283 commands** across eight categories, from academic search and computation to music and games.

Use natural language to ask for a comparison. Use a slash command to share the exact inputs. Doge exposes frequent operations as dedicated tools. For other registered commands, `doge_capability` resolves a canonical command, checks the group’s module policy and invokes the plugin handler. The [registry](doge-v5/plugins/doge_shared/resources/capability_registry.json) also supplies help, aliases and usage accounting.

The agent can collect images from several calls and choose which ones to post with `doge_present`. A direct command returns the plugin output. The [presentation layer](doge-v5/plugins/doge_shared/presentation.py) delivers it as Markdown and native uploads on QQ Official, or as messages, mentions and merged forwards on NapCat/OneBot.

## Shared state in practice: the glider relay

**Can two players bring a glider home?** In Conway’s Game of Life, a glider shifts one square diagonally every four generations. On a 41 × 41 board with wraparound edges, it takes 164 generations to make a full circuit.

| Who | Ask Doge in the group | Direct command |
| --- | --- | --- |
| Alice | Run a glider for 76 generations on a 41 × 41 torus. Show the GIF. | `/lab life glider 76 B3/S23 wrap 41` |
| Bob | It moves one cell every four generations. How many more after 76 to go all the way around a 41 × 41 board? | `/math simplify 4*41-76` |
| Carol | Continue this group’s Life board for another 88 generations. | `/lab life continue 88` |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/relay-dark.svg">
  <img src="assets/relay.svg" width="100%" alt="Alice and Bob start from one conversation. Bob’s calculation commits first. Alice’s turn merges into that history and the simulator saves board 76. Carol continues it for 88 steps.">
</picture>

For overlapping agent runs, mention Doge in the first two messages before either reply arrives. Each gives enough information to work independently. Wait for the board to be saved before sending Carol’s message. For a repeatable game, send the commands in the last column in order in a dedicated group session. Starting a new board replaces that session’s previous one.

Send `/lab life status` after each leg and compare the GIFs. At generation **76**, the glider reaches the lower-right corner. At **164**, it returns to the center. Both boards have five live cells. Only the grid tells you whether the glider made it home.

**Split the last leg.** Start again and reach generation 76. Have two people send `/lab life continue 40` and `/lab life continue 48` at the same time. Doge advances the same board twice, reaching generation 164. Other groups can run their own simulations in parallel. [Local replay of the original relay](doge-v5/examples/glider_relay.py)

## In the group chat

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/plates-dark.png">
  <img src="assets/plates.png" width="100%" alt="Nodal lines of a square plate, a Lorenz attractor and a golden-angle spiral rendered by Doge.">
</picture>

*Figure 2. Three studies from the [scientific playground](doge-v5/PLAYGROUND.md).* From left: `/lab chladni 7 3`, `/lab attractor lorenz` and `/lab phyllotaxis 137.507764 1000`. Change the last angle to 135° and a thousand seeds line up along just eight spokes.

**From a name to a drawing.** Send `/fourier text 豆` to trace the first character of Doge’s Chinese name with rotating circles. Try `/fourier mode separate` to see the contours drawn independently.

**Settle a prediction.** Run `/lab ising 1.5 240` and `/lab ising 3.5 240`. Ask the group which image came from the hotter lattice before sharing the inputs. Then try `/lab ising 2.269 240` and look at the sizes of the domains. [Scientific playground](doge-v5/PLAYGROUND.md)

**Read together.** Start with `/paper search cellular automata`, choose a record, then ask Doge to explain one result using the source. Put a formula from the discussion into a card for the next reader. [Academic search](doge-v5/ACADEMIC.md) · [Typesetting](doge-v5/TYPESET.md)

**Pick a soundtrack.** Search with `/music Clair de lune`, then choose a result with `/music play 1`.

**Open a table.** Send `/game 24 new`. People can submit expressions with `/game 24 <expression>` and compare approaches before anyone calls `/game 24 reveal`. The group owner or an administrator can pause games with `/admin modules off games` and bring them back with `/admin modules on games`.

## Quick start

For self-hosting, use **Python 3.12** and a dedicated [AstrBot 4.27.x installation](https://docs.astrbot.app/). Start AstrBot once to initialize its configuration and database. Connect QQ Official or NapCat/OneBot and configure a tool-capable model for chat. Stop AstrBot before applying the profile.

Clone the project, initialize its pinned dependencies and preview the default plugins:

```bash
git clone https://github.com/ChouYuanjue/doge-repo.git
cd doge-repo
git submodule update --init --recursive
ASTRBOT_ROOT=/path/to/AstrBot
python3.12 doge-v5/tools/materialize_plugins.py \
  --dest "$ASTRBOT_ROOT/data/plugins" --profile default --dry-run
```

Install the [plugin dependencies](doge-v5/README.md) in AstrBot’s environment. The glider relay uses NumPy, Pillow and SymPy. The profile installer links the plugins to your checkout, installs the external adaptations and updates the persona, configuration and database. Keep the checkout in place.

```bash
python3.12 doge-v5/tools/install_runtime_profile.py --runtime "$ASTRBOT_ROOT"
```

Restart AstrBot, send `/help`, then `/help lab life`. Use `/help style text` for plain text. If a command is missing, check `/admin modules list` and the [plugin manifest](doge-v5/plugin_manifest.json). See [runtime setup](doge-v5/RUNTIME.md) and [third-party components](doge-v5/THIRD_PARTY.md) for platform details.

## Research questions

**Can one figure inherit parameters from two people?** Alice plots a double-slit pattern. Bob changes the slits and the wavelength. Carol asks, “What would happen if we changed only the wavelength?”

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/diffraction-dark.svg">
  <img src="assets/diffraction.svg" width="100%" alt="Normalized intensity profiles. Carol keeps Alice’s slit geometry and uses Bob’s wavelength.">
</picture>

*Figure 3. Double-slit diffraction.* All three plots span −0.7 to 0.7 radians. Green marks the inherited parameters. Compare D1 with D3: increasing the wavelength moves the bright fringes farther apart near the center.

| Speaker | Command | Result |
| --- | --- | --- |
| Alice | `/lab diffraction 4 1 0.5` | D1: separation 4, width 1 |
| Bob | `/lab diffraction 6 2 0.7` | D2: wavelength 0.7 |
| Carol | `/lab diffraction mix D1 D2` | D3: separation 4, width 1, wavelength 0.7 |

Use `/lab diffraction list` for the actual IDs of the last 20 plots in this session. The new plot names both sources and includes a numerical command that works in another group. [How the parameters are traced](docs/research.md#from-one-board-to-two-sources)

Doge began in 2019 in Chinese mathematics groups. The [project archive](doge-v5/LEGACY.md) traces its evolution through CQP, Mirai and AstrBot. The current system lives in [Doge v5](doge-v5/README.md).

## Contributing

To add a capability, start with the [plugin design](doge-v5/PLUGIN_ARCHITECTURE.md) and [result contracts](doge-v5/TRUTHFULNESS.md). Register its inputs, define which state survives a turn, and include a command another group can reproduce. See [Contributing](CONTRIBUTING.md) and [GPL-3.0](LICENSE).
