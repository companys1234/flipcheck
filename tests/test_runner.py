import asyncio,httpx
from flipcheck import Client,run,build_report
from mock_server import app

def test_load(monkeypatch):
    async def main():
        async with Client('http://mock/v1','mock',transport=httpx.ASGITransport(app=app)) as c:
            return build_report(await run(c,['target'],[1,4],5))['results']
    monkeypatch.setenv('FLIP_PROBABILITY','1')
    a,b=asyncio.run(main()); assert a['flip_rate']==0 and b['flip_rate']>0
    monkeypatch.setenv('FLIP_PROBABILITY','0')
    a,b=asyncio.run(main()); assert a['flip_rate']==b['flip_rate']==0
