"""Runs follow-up work after a request has answered. Only for work that logs its own
failures and is fine to lose if the server stops before it finishes."""

import asyncio

_pending_tasks = set()
_ordered_queues = {}


def run_in_background(coroutine):
    task = asyncio.create_task(coroutine)
    _pending_tasks.add(task)
    task.add_done_callback(_pending_tasks.discard)

    return task


async def _run_in_order(key, make_coroutine):
    queue = _ordered_queues.setdefault(key, {"lock": asyncio.Lock(), "waiting": 0})
    queue["waiting"] += 1

    try:
        async with queue["lock"]:
            await make_coroutine()
    finally:
        queue["waiting"] -= 1

        if queue["waiting"] == 0:
            _ordered_queues.pop(key, None)


def run_in_background_in_order(key, make_coroutine):
    """Like run_in_background, but work sharing a key runs one at a time in the order
    it was queued. `make_coroutine` is called only when this work's turn comes, so
    it reads the latest saved data."""
    return run_in_background(_run_in_order(key, make_coroutine))
