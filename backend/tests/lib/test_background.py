import asyncio

from app.lib.background import _ordered_queues, run_in_background, run_in_background_in_order


def test_background_work_finishes_after_the_caller_returns():
    finished = []

    async def follow_up():
        await asyncio.sleep(0)
        finished.append("done")

    async def handler():
        run_in_background(follow_up())

        return "answered"

    async def scenario():
        answer = await handler()
        assert finished == []
        await asyncio.sleep(0.01)

        return answer

    assert asyncio.run(scenario()) == "answered"
    assert finished == ["done"]


def test_work_with_the_same_key_runs_one_at_a_time_in_order():
    events = []

    def step(name):
        async def work():
            events.append(f"{name} start")
            await asyncio.sleep(0.01)
            events.append(f"{name} end")

        return work

    async def scenario():
        tasks = [
            run_in_background_in_order(("pdf", 7), step("first")),
            run_in_background_in_order(("pdf", 7), step("second")),
        ]
        await asyncio.gather(*tasks)

    asyncio.run(scenario())

    assert events == ["first start", "first end", "second start", "second end"]
    assert _ordered_queues == {}


def test_a_failed_turn_does_not_block_the_next_one():
    events = []

    async def fails():
        raise RuntimeError("boom")

    async def works():
        events.append("ran")

    async def scenario():
        first = run_in_background_in_order(("pdf", 7), fails)
        second = run_in_background_in_order(("pdf", 7), works)
        await asyncio.gather(first, second, return_exceptions=True)

    asyncio.run(scenario())

    assert events == ["ran"]
    assert _ordered_queues == {}
