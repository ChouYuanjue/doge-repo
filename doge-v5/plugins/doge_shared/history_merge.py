"""Conversation merge rules shared by the AstrBot writer and local replays."""


def _common_prefix_len(a: list, b: list) -> int:
    n = min(len(a), len(b))
    i = 0
    while i < n and a[i] == b[i]:
        i += 1
    return i


def merge_parallel_history(base: list, current: list, proposed: list) -> tuple[list, str]:
    """Merge one completed run into the latest persisted conversation.

    `base` is the history snapshot visible when the run started, `proposed` is
    what AstrBot's original saver wanted to write, and `current` is the newest
    DB history at commit time.
    """
    base = list(base or [])
    current = list(current or [])
    proposed = list(proposed or [])

    # Normal path: the original saver preserved the run's starting snapshot.
    if len(proposed) >= len(base) and proposed[: len(base)] == base:
        tail = proposed[len(base) :]
        if not tail:
            return current, "no-tail"
        # Idempotence: do not append the exact same run twice.
        if len(current) >= len(tail) and current[-len(tail) :] == tail:
            return current, "already-present"
        return current + tail, "append-tail"

    # Context compaction/checkpoint rewriting may make proposed not start with
    # the original serialized base. If no concurrent writer changed the DB,
    # retain AstrBot's exact overwrite semantics.
    if current == base:
        return proposed, "original-overwrite"

    # Concurrent writer + rewritten history: preserve both sides rather than
    # dropping the completed turn. Append only the portion that diverges from
    # the latest current prefix. This is deliberately conservative and logged.
    lcp = _common_prefix_len(current, proposed)
    tail = proposed[lcp:]
    if not tail:
        return current, "rewritten-already-present"
    if len(current) >= len(tail) and current[-len(tail) :] == tail:
        return current, "rewritten-duplicate"
    return current + tail, "rewritten-merge"
