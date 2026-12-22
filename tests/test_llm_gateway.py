import asyncio
import httpx
import pytest
from llm_gateway import complete, LLMUnavailable

def test_recovery(monkeypatch):
    async def no_sleep(_): pass
    monkeypatch.setattr(asyncio,'sleep',no_sleep)
    statuses=iter([503,200])
    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(lambda r:httpx.Response(next(statuses),json={'choices':[{'message':{'content':'ok'}}]}))) as c:
            assert await complete(c,'https://example.com',{}, {}) == {'content':'ok'}
    asyncio.run(run())

def test_exhaustion(monkeypatch):
    async def no_sleep(_): pass
    monkeypatch.setattr(asyncio,'sleep',no_sleep)
    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(lambda r:httpx.Response(503))) as c:
            with pytest.raises(LLMUnavailable): await complete(c,'https://example.com',{}, {})
    asyncio.run(run())
