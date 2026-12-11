import asyncio, os, random
from fastapi import FastAPI
app=FastAPI()
active=0
@app.post('/v1/chat/completions')
async def complete(body:dict):
    global active
    active+=1
    try:
        await asyncio.sleep(0.02)
        flip=active>1 and random.random()<float(os.getenv('FLIP_PROBABILITY','1'))
        tokens=['The',' sky',' looks',' green' if flip else ' blue','.']
        return {'choices':[{'message':{'content':''.join(tokens)},'logprobs':{'content':[{'token':t,'logprob':-0.1,'top_logprobs':[{'logprob':-0.1},{'logprob':-0.11}]} for t in tokens]}}]}
    finally: active-=1
