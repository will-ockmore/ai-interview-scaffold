"""In-memory producer/consumer backbone: asyncio.Queue + N consumers + shutdown.

NO persistence — this is the concurrency skeleton, not a job store.
GOTCHA: graceful shutdown is the part people botch. Use sentinels (or
queue.join() + task cancellation) so consumers actually stop.
"""

import asyncio


async def consumer(name: str, queue: asyncio.Queue) -> None:
    while True:
        item = await queue.get()
        try:
            if item is None:  # sentinel -> this consumer exits
                return
            # ... process item ...
            print(f"{name} handled {item}")
        finally:
            # GOTCHA: task_done() must fire even on error, or queue.join() hangs.
            queue.task_done()


async def run(items: list, n_consumers: int = 3) -> None:
    queue: asyncio.Queue = asyncio.Queue(maxsize=100)  # bound it -> backpressure
    consumers = [asyncio.create_task(consumer(f"c{i}", queue)) for i in range(n_consumers)]

    for item in items:  # producer
        await queue.put(item)

    await queue.join()  # wait until every queued item is task_done()
    for _ in consumers:  # one sentinel per consumer
        await queue.put(None)
    # GOTCHA: gather the consumers so exceptions surface and tasks are awaited.
    await asyncio.gather(*consumers)


if __name__ == "__main__":
    asyncio.run(run(list(range(10))))
