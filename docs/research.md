# State ownership in multi-party AI agents

Two people ask an agent to redraw “my picture.” The action is the same; the target changes with the speaker. Now both ask to continue “our simulation.” Here the target should stay fixed when the speaker changes. Both requests appear in one transcript.

**Research question:** How should an agent decide which state follows the speaker, which state follows the task, and which state belongs to the whole conversation?

## A change of speaker as a probe

Hold the group, available inputs and wording fixed. Change just the sender or one quotation. Each row specifies a prediction about the object the agent should select before judging the generated reply.

| Fixed context | Intervention | Expected selection |
| --- | --- | --- |
| Alice and Bob each posted one image in the last minute. | Switch the sender of `/fourier image 64 160` from Alice to Bob. | The selected image switches from Alice’s to Bob’s. |
| Alice explicitly quotes Bob’s image. | Add a new image to Alice’s current request. | The new attachment takes precedence over the quote. |
| Alice saved a Life board at generation 76. | Have Carol issue `/lab life continue 88` instead of Alice, starting from the same saved board in each case. | Both continuations read the same grid and advance it to generation 164. |
| Two runs start from the same history. | Reverse the order of ordinary commits with distinct new tails. | Both turns remain present, in commit order. |

The [material resolver](../doge-v5/plugins/doge_shared/materials.py) uses the session, sender and media type for its fallback lookup. The [board store](../doge-v5/plugins/doge_shared/life_state.py) uses the session alone. The [history writer](../doge-v5/plugins/doge_shared/parallel_agent.py) synchronizes on the conversation ID. A single “most recent” rule cannot satisfy all three cases.

## What a summary loses

At generation 76, a glider has five live cells. At generation 164, it has five live cells. Only one of those boards is back at the start. A summary that faithfully records the population loses the very fact the group wants to know.

The exact board supports continuation. A rendered GIF supports inspection. A sentence about population supports a different question. Which representation should persist depends on the next operation the group wants to perform.

## History at commit time

In the [glider relay](../README.md#shared-state-in-practice-the-glider-relay), Alice asks for the first 76 generations. Bob supplies the board size and period in a separate question. Both requests can begin from the same saved history `H₀`. Bob’s answer can become visible to the group while Alice’s run still holds an earlier snapshot.

The [merge function](../doge-v5/plugins/doge_shared/history_merge.py) compares three sequences: the snapshot at start, the latest stored history, and the history proposed by the completing runner. Here `A` and `B` denote complete turn tails, potentially including several entries.

| Writer | Snapshot | Latest | Proposed | Saved |
| --- | --- | --- | --- | --- |
| Bob | H₀ | H₀ | H₀ B | H₀ B |
| Alice | H₀ | H₀ B | H₀ A | H₀ B A |
| Alice repeats the write | H₀ | H₀ B A | H₀ A | H₀ B A |

The duplicate check compares the exact suffix. If context compression rewrites the starting prefix, the writer accepts the rewrite when the stored history is unchanged. With a competing write, it retains the latest history and appends the proposed entries after their longest common prefix, checking the suffix again. [Runtime tests](../doge-v5/tests/test_parallel_agent.py)

## State at handoff

Carol needs two inputs. The number **88** comes from Bob’s answer. The starting grid comes from Alice’s simulation. The [session store](../doge-v5/plugins/doge_shared/life_state.py) preserves the square array, rule, boundary, label and generation. The [simulator](../doge-v5/plugins/doge_shared/visual_lab_fun.py) can therefore advance every generation even when the GIF samples only some frames.

Repeat the relay with a `dead` boundary instead of `wrap`. The path to the corner stays the same, but the continuation changes when cells at the edge lose their neighbors across the seam.

The conversation lock protects history writes. Life has its own [per-session queue](../doge-v5/plugins/doge_playground/main.py): each operation reads the grid after the preceding change, and the plugin releases the lock before sending the reply. For example, two continuations of 40 and 48 steps from generation 76 reach generation 164 in either order when the rule and boundary stay fixed. Changing a rule between legs makes order matter. The [regression tests](../doge-v5/tests/test_life_handoff.py) check successive grids, clearing during a render and independent sessions.

Run the [local relay](../doge-v5/examples/glider_relay.py) with `uv run --python 3.12 doge-v5/examples/glider_relay.py` from the repository root to inspect a fixed commit order and compare the final grid with its starting state.

## From one board to two sources

“Use the geometry from Alice’s plot, but keep Bob’s wavelength.” A reply anchor can point to one message. The [diffraction handler](../doge-v5/plugins/doge_shared/diffraction_records.py) accepts two explicit references, one for each set of parameters. In a fresh session:

| Plot | Command | Parameter sources |
| --- | --- | --- |
| D1 · Alice | `/lab diffraction 4 1 0.5` | Separation 4, width 1, wavelength 0.5 |
| D2 · Bob | `/lab diffraction 6 2 0.7` | Separation 6, width 2, wavelength 0.7 |
| D3 · Carol | `/lab diffraction mix D1 D2` | Separation and width from D1; wavelength from D2 |

Reverse the references with `/lab diffraction mix D2 D1`. You get `(6, 2, 0.5)` instead of `(4, 1, 0.7)`. This makes a swapped source visible even when the agent chooses the right operation. The [test suite](../doge-v5/tests/test_diffraction_records.py) compares the mixed image against a fresh render with the resolved values.

Doge assigns plot IDs in save order. `/lab diffraction list` shows the last 20 saved parameter records in the current session. The [renderer](../doge-v5/plugins/doge_shared/visual_lab_more.py) can recreate a plot from the three numbers alone. Each mixed record stores those values and the two immediate parent IDs, so it can be reused after the parent records expire. The numeric command travels across groups; the IDs stay local.

A further question is how to infer these references from ordinary language. If two people use the same phrase “the first plot” after out-of-order replies, do they mean the first request or the first visible result?

## Implementation map

[Doge v5](../doge-v5/README.md) provides a deployed setting for these questions. Its [capability registry](../doge-v5/plugins/doge_shared/resources/capability_registry.json) ties together commands, tool discovery, help, and usage accounting. Direct commands and agent tools reuse the same domain implementations. Simulation, scientific retrieval, language tools, and shared games give the system multiple kinds of interaction with different demands on state.

The [original research poster](https://www.runnelzhang.com/posters/doge-sage) describes the system's design around a shared capability layer, state with different lifetimes, and event-local work over shared history.

The [command bridge](../doge-v5/plugins/doge_shared/agent_bridge.py) captures media for the current event. For a Fourier reconstruction, replay also calls for a durable reference to the original image and the number of vectors. Those inputs have different lifetimes from the handle used to publish a preview.

## Evaluation design

Keep the model, tools, and context budget fixed. Compare raw or retrieved message history, a flat index of tool outputs and reply anchors, and explicit structured state with parameter and version provenance. Use paired conversations in which a changed reference or participant correction changes the right action without changing the final request.

Score the selected object, the inherited and changed parameters, the replayed result, and unnecessary clarification separately. This isolates what each form of stored state contributes.

[Source and runtime architecture](../doge-v5/ARCHITECTURE.md) · [English README](../README.md) · [中文 README](../README.zh-CN.md)

## Research context

[Grounding in Communication](https://web.stanford.edu/~clark/1990s/Clark,%20H.H.%20_%20Brennan,%20S.E.%20_Grounding%20in%20communication_%201991.pdf) treats shared understanding as something participants establish together. [PITCH](https://arxiv.org/abs/2610.25896) studies when a system should contribute in a multi-party conversation. Doge asks a complementary question: after a request is made, what shared state lets the agent carry it out on the right object and with the right inherited inputs?
