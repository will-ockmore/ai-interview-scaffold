"""Runnable concurrency reference card. `python -m scaffold.concurrency_reference`.

================================ DECISION HEADER ================================
  io-bound + async libs    -> asyncio
  io-bound + blocking libs -> ThreadPoolExecutor (or asyncio.to_thread)
  cpu-bound                -> ProcessPoolExecutor (sidesteps the GIL)
  shared mutable state     -> a lock (or don't share — pass messages via a queue)
================================================================================
"""

import asyncio
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed


# ------------------------------- asyncio -------------------------------------------
async def asyncio_demo() -> None:
    async def work(n: int) -> int:
        await asyncio.sleep(0.01)
        return n * 2

    # gather vs TaskGroup — the difference is CANCELLATION on failure:
    #   gather(...) : one task raising does NOT cancel its siblings (they run on);
    #                 use return_exceptions=True to collect instead of raising.
    #   TaskGroup   : one task raising CANCELS all siblings, then raises an
    #                 ExceptionGroup. Prefer it for "all-or-nothing" fan-out.
    results = await asyncio.gather(*(work(i) for i in range(3)))
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(work(i)) for i in range(3)]
    assert results == [t.result() for t in tasks]

    # Lock: protect a critical section. Semaphore: cap concurrency (bounded pool).
    lock, sem = asyncio.Lock(), asyncio.Semaphore(2)

    async def guarded(n: int) -> int:
        async with sem:            # at most 2 of these run at once
            async with lock:       # serialize the critical section
                return await work(n)

    await asyncio.gather(*(guarded(i) for i in range(5)))

    # Queue: bounded-worker-pool over a stream of jobs.
    q: asyncio.Queue = asyncio.Queue()
    for i in range(5):
        q.put_nowait(i)

    async def pool_worker() -> None:
        while not q.empty():
            await work(await q.get())
            q.task_done()

    await asyncio.gather(*(pool_worker() for _ in range(2)))
    await q.join()

    # TRAP: a blocking call inside a coroutine stalls the WHOLE event loop.
    #   bad : time.sleep(1)            # freezes every other task
    #   good: await asyncio.to_thread(time.sleep, 1)   # offload to a thread
    await asyncio.to_thread(lambda: sum(range(1000)))


# ------------------------------- threading -----------------------------------------
def threading_demo() -> None:
    # GIL note: only ONE thread runs Python bytecode at a time, so threads help
    # io-bound work (they release the GIL while waiting on IO) but NOT cpu-bound
    # work — use ProcessPoolExecutor for CPU.

    # Lock vs RLock: a plain Lock deadlocks if the SAME thread acquires it twice
    # (e.g. recursive calls / re-entrant code). RLock is re-entrant by the owner.
    rlock = threading.RLock()
    with rlock:
        with rlock:  # fine with RLock; a Lock would hang here
            pass

    # ThreadPoolExecutor: submit() returns futures; as_completed yields them as
    # they finish (not in submit order).
    with ThreadPoolExecutor(max_workers=4) as ex:
        futures = [ex.submit(lambda n: n * n, i) for i in range(5)]
        _ = sorted(f.result() for f in as_completed(futures))


# --------------------------- race-and-fix counter ----------------------------------
def race_and_fix(n: int = 100_000) -> tuple[int, int]:
    """`counter += 1` is read-modify-write = NOT atomic -> lost updates.

    Returns (racy_total, locked_total). Only the locked one reliably == 2*n.
    """

    racy = 0

    def bump_racy() -> None:
        nonlocal racy
        for _ in range(n):
            racy += 1  # GOTCHA: load, add, store — another thread interleaves -> lost update

    t1, t2 = threading.Thread(target=bump_racy), threading.Thread(target=bump_racy)
    t1.start(); t2.start(); t1.join(); t2.join()

    locked = 0
    lock = threading.Lock()

    def bump_locked() -> None:
        nonlocal locked
        for _ in range(n):
            with lock:           # FIX: make read-modify-write atomic
                locked += 1

    t3, t4 = threading.Thread(target=bump_locked), threading.Thread(target=bump_locked)
    t3.start(); t4.start(); t3.join(); t4.join()
    return racy, locked


if __name__ == "__main__":
    asyncio.run(asyncio_demo())
    threading_demo()
    racy, locked = race_and_fix()
    print(f"racy={racy} (often < {2 * 100_000}, lost updates)  locked={locked} (always {2 * 100_000})")
