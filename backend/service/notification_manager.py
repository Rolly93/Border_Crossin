import asyncio
import json
from collections.abc import AsyncGenerator


class NotificationManager:

    def __init__(self):
        self.subscribers: list[asyncio.Queue] = []

    async def connect(self) -> AsyncGenerator[str, None]:
        queue = asyncio.Queue()
        self.subscribers.append(queue)

        try:
            while True:
                notification = await queue.get()
                # Formato SSE: el navegador (EventSource) espera texto.
                yield f"data: {json.dumps(notification)}\n\n"
        finally:
            self.subscribers.remove(queue)

    async def broadcast(self, data: dict):
        for queue in self.subscribers:
            await queue.put(data)


manager = NotificationManager()
