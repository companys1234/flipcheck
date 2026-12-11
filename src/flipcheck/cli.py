import asyncio,json,os
from pathlib import Path
from typing import Optional,List
import typer
from .client import Client
from .runner import run as experiment
from .prompts import read_prompts
from .report import build_report,render
app=typer.Typer(no_args_is_help=True)
@app.command()
def run(base_url:str=typer.Option(...),model:str=typer.Option(...),prompts:Optional[Path]=None,
        concurrency:List[int]=typer.Option([1,8,32]),runs:int=typer.Option(50,min=1),
        max_tokens:int=typer.Option(512,min=1),api_key:Optional[str]=typer.Option(None,envvar='FLIPCHECK_API_KEY'),
        seed:Optional[int]=None,endpoint:str='chat',prefix_cache:str='unknown',
        out:Path=Path('report.json'),format:str='table',fail_on_flip:bool=False):
    if endpoint not in ('chat','completion') or format not in ('table','json','md') or any(x<1 for x in concurrency):
        raise typer.BadParameter('Invalid endpoint, format or concurrency')
    async def main():
        async with Client(base_url,model,api_key,endpoint=endpoint,seed=seed) as c:
            return await experiment(c,read_prompts(prompts),concurrency,runs,max_tokens)
    result=build_report(asyncio.run(main()),dict(model=model,endpoint=endpoint,seed=seed,max_tokens=max_tokens,prefix_cache=prefix_cache))
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    render(result,format)
    if fail_on_flip and any(r['flips'] or not r['reference_stable'] for r in result['results']): raise typer.Exit(1)
@app.command()
def report(path:Path,format:str='table'):
    render(json.loads(path.read_text(encoding='utf-8')),format)
