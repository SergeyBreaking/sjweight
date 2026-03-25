
import json

from redis import asyncio as aioredis


class RedisStorage:
    def __init__(self):
        self.data = aioredis.Redis(host='94.124.78.52', port=6379, db=0)

    async def get(self, val, default=None):
        res = await self.data.get(str(val))
        if res:
            return res.decode('utf-8')

