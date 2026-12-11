from flipcheck import first_divergence,summarize,margin_at
from flipcheck.models import Completion

def test_divergence():
    assert first_divergence('abc','abc') is None
    assert first_divergence('abc','xbc')==0
    assert first_divergence('abc','ab')==2
    assert first_divergence('abc','abd')==2

def test_summary():
    a=Completion('a',['a'],alternatives=[[-.1,-.2]])
    b=Completion('b',['b'])
    s=summarize(a,[a,b]); assert s['flip_rate']==.5 and s['first_token_min']==0
    assert margin_at(0,b) is None
    assert summarize(a,[Completion('b')])['first_token_min'] is None
