from dataclasses import asdict
from .compare import summarize
from rich.console import Console
from rich.table import Table
import json

def build_report(results, metadata=None):
    rows=[]
    for r in results:
        row=summarize(r.references[0],r.samples)
        row.update(prompt=r.prompt, concurrency=r.concurrency, reference_stable=len({c.text for c in r.references})==1,
                   background_completed=r.background_completed, raw=asdict(r))
        rows.append(row)
    return {'schema_version':1,'metadata':metadata or {},'results':rows}

def render(report, fmt='table'):
    if fmt=='json': print(json.dumps(report,ensure_ascii=False,indent=2)); return
    keys=['prompt','concurrency','runs','unique','flip_rate','first_token_median','min_margin','reference_stable']
    rows=[[str(r[k]) if r[k] is not None else '—' for k in keys] for r in report['results']]
    if fmt=='md':
        print('| '+' | '.join(keys)+' |'); print('| '+' | '.join(['---']*len(keys))+' |')
        for row in rows: print('| '+' | '.join(x.replace('|','\\|').replace('\n',' ') for x in row)+' |')
    else:
        t=Table(*keys)
        from rich.text import Text
        for row in rows: t.add_row(*(Text(x) for x in row))
        Console().print(t)
    print('Observed differences do not establish batch causality. Zero observed flips is not proof of invariance.')
