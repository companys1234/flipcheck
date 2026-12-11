import asyncio
from .load import background_requests
from .models import RunResult

async def run_level(client, target, level, n, max_tokens=512, seed=42):
    if level<1 or n<1: raise ValueError('level and runs must be positive')
    stop=asyncio.Event(); completed=0; errors=[]
    async def worker(i):
        nonlocal completed
        gen=background_requests(seed+i)
        while not stop.is_set():
            p,m=next(gen)
            try: await client.complete(p,m)
            except Exception as exc:
                errors.append(exc); stop.set(); return
            completed+=1
    workers=[asyncio.create_task(worker(i)) for i in range(level-1)]
    samples=[]
    try:
        await asyncio.sleep(0)
        for _ in range(n):
            if errors: raise RuntimeError('Background request failed') from errors[0]
            samples.append(await client.complete(target,max_tokens))
    finally:
        stop.set()
        await asyncio.gather(*workers)
    if errors: raise RuntimeError('Background request failed') from errors[0]
    return samples,completed

async def run(client, prompts, concurrency=(1,8,32), runs=50, max_tokens=512, seed=42):
    results=[]
    for prompt in prompts:
        refs=[await client.complete(prompt,max_tokens) for _ in range(3)]
        for level in concurrency:
            samples,count=await run_level(client,prompt,level,runs,max_tokens,seed)
            results.append(RunResult(prompt,level,refs,samples,count))
    return results
