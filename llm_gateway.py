import asyncio
import time
import httpx

class LLMUnavailable(Exception):
    pass

# Process-local breaker, keyed by endpoint and model, not credentials.
_breakers = {}
async def complete(client, url, headers, payload, attempts=2):
    key=(url,payload.get('model'))
    if _breakers.get(key,0)>time.monotonic():
        raise LLMUnavailable('LLM circuit open; retry later')
    for attempt in range(attempts):
        try:
            response=await asyncio.wait_for(client.post(url,headers=headers,json=payload),timeout=8)
            response.raise_for_status()
            message=response.json()['choices'][0]['message']
            _breakers.pop(key,None)
            return message
        except (httpx.HTTPStatusError,httpx.TransportError,asyncio.TimeoutError) as exc:
            status=exc.response.status_code if isinstance(exc,httpx.HTTPStatusError) else None
            if status is not None and status not in (429,500,502,503,504):
                raise LLMUnavailable(f'LLM HTTP {status}') from exc
            delay=1
            if status==429:
                try: delay=max(delay,float(exc.response.headers.get('Retry-After',0)))
                except ValueError: pass
            if attempt==attempts-1 or delay>2:
                _breakers[key]=time.monotonic()+max(30,delay)
                raise LLMUnavailable(f'LLM unavailable ({status or "transport error"})') from exc
            await asyncio.sleep(delay)
