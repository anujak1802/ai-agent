# app/workers/runner.py
import asyncio
import aiohttp
from asyncio_throttle import Throttler  # or implement your own
from app.services.llm_client import call_chat_completion

async def run_case(case, sem, throttler):
    async with sem:
        async with throttler:
            resp = await call_chat_completion(case["prompt"], model=case.get("model","gpt-4o-mini"))
            # persist to DB - omitted here
            return resp

async def run_suite(suite, concurrency=10, qps=5):
    sem = asyncio.Semaphore(concurrency)
    throttler = Throttler(rate_limit=qps)  # qps requests per sec
    tasks = [run_case(case, sem, throttler) for case in suite]
    return await asyncio.gather(*tasks)
