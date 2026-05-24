import asyncio
from collections import defaultdict
from collections.abc import AsyncGenerator


class EventBus:
    def __init__(self) -> None:
        self._queues: dict[str, set[asyncio.Queue[dict]]] = defaultdict(set)

    async def publish(self, channel: str, event: dict) -> None:
        for queue in list(self._queues[channel]):
            await queue.put(event)

    async def subscribe(self, channel: str) -> AsyncGenerator[dict, None]:
        queue: asyncio.Queue[dict] = asyncio.Queue()
        self._queues[channel].add(queue)
        try:
            while True:
                yield await queue.get()
        finally:
            self._queues[channel].discard(queue)


event_bus = EventBus()

