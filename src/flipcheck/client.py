import asyncio
import time
import httpx
from .models import Completion

class Client:
    def __init__(self, base_url, model, api_key=None, *, endpoint='chat', seed=None, timeout=120, retries=3, transport=None):
        self.model, self.endpoint, self.seed = model, endpoint, seed
        self.retries = retries
        self.logprobs = True
        self.http = httpx.AsyncClient(base_url=base_url.rstrip('/')+'/', timeout=timeout,
            headers={'Authorization':f'Bearer {api_key}'} if api_key else {}, transport=transport,
            limits=httpx.Limits(max_connections=None, max_keepalive_connections=32))
    async def __aenter__(self): return self
    async def __aexit__(self,*args): await self.http.aclose()
    async def complete(self, prompt, max_tokens=512):
        chat = self.endpoint == 'chat'
        payload = dict(model=self.model, temperature=0, max_tokens=max_tokens)
        payload.update({'messages':[{'role':'user','content':prompt}]} if chat else {'prompt':prompt})
        if self.seed is not None: payload['seed']=self.seed
        start=time.perf_counter(); attempts=0
        while True:
            body=payload.copy()
            if self.logprobs:
                body.update({'logprobs':True,'top_logprobs':2} if chat else {'logprobs':2})
            response=await self.http.post('chat/completions' if chat else 'completions',json=body)
            if response.status_code in (400,422) and self.logprobs and 'logprob' in response.text.lower():
                self.logprobs=False
                continue
            if (response.status_code==429 or response.status_code>=500) and attempts<self.retries:
                await asyncio.sleep(min(8,0.5*2**attempts)); attempts+=1; continue
            response.raise_for_status(); break
        c=response.json()['choices'][0]
        text=(c['message'].get('content') if chat else c.get('text')) or ''
        lp=c.get('logprobs') or {}; tokens=[]; probs=[]; alts=[]
        if chat:
            for t in lp.get('content') or []:
                tokens.append(t['token']); probs.append(t.get('logprob'))
                alts.append([x['logprob'] for x in t.get('top_logprobs',[])])
        else:
            tokens=lp.get('tokens') or []; probs=lp.get('token_logprobs') or []
            alts=[list((x or {}).values()) for x in lp.get('top_logprobs') or []]
        return Completion(text,tokens,probs,alts,time.perf_counter()-start,attempts)
