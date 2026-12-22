# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy>=2", "pillow>=10", "sympy>=1.13"]
# ///
"""Replay the README's three turns using Doge's local services."""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import mkdtemp

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugins"))
from doge_shared.history_merge import merge_parallel_history
from doge_shared.life_state import LifeSessionStore
from doge_shared.math_symbolic import simplify
from doge_shared.visual_lab_fun import _life_seed, life_stateful


def main() -> None:
    out = Path(mkdtemp(prefix="doge-relay-"))
    store = LifeSessionStore(out / "boards")
    session = "relay"
    size, steps = 41, 76
    start, label = _life_seed("glider", size, np.random.default_rng(0))
    base = [("start", label)]

    # Both turns read the same snapshot. Consume Bob's result first even if
    # the renderer happens to finish before SymPy loads on this machine.
    with ThreadPoolExecutor(max_workers=2) as pool:
        alice = pool.submit(life_stateful, out, label, steps, "B3/S23", "wrap", size)
        bob = pool.submit(simplify, f"4*{size}-{steps}")
        answer = int(bob.result())
        history, mode = merge_parallel_history(base, base, base + [("Bob", answer)])
        print(f"Bob       {answer} generations left ({mode})")

        first, _, board, rule, boundary = alice.result()
        store.save(session, board, rule=rule, boundary=boundary, label=label, generation=steps)
        history, mode = merge_parallel_history(base, history, base + [("Alice", first)])
        print(f"Alice     {first} ({mode})")

    saved = store.load(session)
    if saved is None:
        raise RuntimeError("Missing handoff board")
    remaining = dict(history)["Bob"]
    second, _, final, rule, boundary = life_stateful(
        out, saved["label"], remaining, saved["rule"], saved["boundary"],
        initial=saved["board"], seed_label=saved["label"], generation_offset=saved["generation"],
    )
    generation = saved["generation"] + remaining
    store.save(session, final, rule=rule, boundary=boundary, label=label, generation=generation)
    history, mode = merge_parallel_history(history, history, history + [("Carol", second)])
    print(f"Carol     {second} ({mode})")
    print("History   " + " → ".join(name for name, _ in history))
    print(f"Board     generation {saved['generation']} → {generation}")
    result = "exact match" if np.array_equal(final, start) else "different board"
    print(f"Return    {final.sum()} live cells · {result}")


if __name__ == "__main__":
    main()
