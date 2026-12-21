# One conversation, many ongoing tasks

A tool-using agent can solve an equation or redraw a figure once the task and its inputs are known. A shared chat makes that premise unstable. People work on different things in the same conversation. A request can name a familiar action and still leave its target distributed across earlier human messages and tool results.

**Research question:** What state should a shared agent preserve so that a person can continue, compare, or revise the right piece of work without first selecting a dedicated workspace?

Consider a conversation with two plots and different parameter changes. Someone asks: “Use the geometry from the first plot, but keep the wavelength we just switched to.” The message to reply to, the object to modify, and the source of the new parameter need not be the same message. Getting the operation right is not enough; the agent must bind each part of it to the intended input.

## Doge-SAGE: the system today

[Doge v5](../doge-v5/README.md) provides a deployed setting for these questions. Its [capability registry](../doge-v5/plugins/doge_shared/resources/capability_registry.json) ties together commands, tool discovery, help, and usage accounting. Direct commands and agent tools reuse the same domain implementations. Simulation, scientific retrieval, language tools, and shared games give the system multiple kinds of interaction with different demands on state.

The [original research poster](https://www.runnelzhang.com/posters/doge-sage) describes the system's design around a shared capability layer, state with different lifetimes, and event-local work over shared history.

The next architectural question is whether to elevate tool results to **typed, replayable objects**. A reference could then identify not just a message but also the output, its input parameters, and the version from which it was derived. A photograph redrawn by a Fourier transform and a scientific plot reconstructed with different parameters are two instances of the same problem: what changed, what should stay fixed, and where did each input come from?

## Evaluation design

Keep the model, tools, and context budget fixed. Compare raw or retrieved message history, a flat index of tool outputs and reply anchors, and explicit structured state with parameter and version provenance. Use paired conversations in which a changed reference or participant correction changes the right action without changing the final request.

Score the selected object, the inherited and changed parameters, the replayed result, and unnecessary clarification separately. This isolates what each form of stored state contributes.

[Source and runtime architecture](../doge-v5/ARCHITECTURE.md) · [English README](../README.md) · [中文 README](../README.zh-CN.md)

## Research context

[Grounding in Communication](https://web.stanford.edu/~clark/1990s/Clark,%20H.H.%20_%20Brennan,%20S.E.%20_Grounding%20in%20communication_%201991.pdf) treats shared understanding as something participants establish together. [PITCH](https://arxiv.org/abs/2610.25896) studies when a system should contribute in a multi-party conversation. Doge asks a complementary question: after a request is made, what shared state lets the agent carry it out on the right object and with the right inherited inputs?
