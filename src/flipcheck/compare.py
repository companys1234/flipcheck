from statistics import median
from math import sqrt
from .models import Completion

def first_divergence(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return min(len(a), len(b)) if len(a) != len(b) else None

def margin_at(idx, completion):
    if idx is None or idx >= len(completion.alternatives):
        return None
    values = sorted(completion.alternatives[idx], reverse=True)
    return values[0] - values[1] if len(values) >= 2 else None

def wilson(k, n):
    if not n: return None
    z = 1.95996398454
    p = k/n
    d = 1+z*z/n
    c = (p+z*z/(2*n))/d
    r = z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [max(0,c-r), min(1,c+r)]

def summarize(reference, samples):
    flips = [s for s in samples if s.text != reference.text]
    indices, chars, margins = [], [], []
    for s in flips:
        chars.append(first_divergence(reference.text, s.text))
        if reference.tokens and s.tokens:
            i = first_divergence(reference.tokens, s.tokens)
            if i is not None:
                indices.append(i)
                for c in (reference, s):
                    m = margin_at(i,c)
                    if m is not None: margins.append(m)
    n = len(samples)
    return dict(runs=n, unique=len({s.text for s in samples}), flips=len(flips),
                flip_rate=len(flips)/n if n else None, wilson_95=wilson(len(flips),n),
                first_token_median=median(indices) if indices else None,
                first_token_min=min(indices) if indices else None,
                first_char_median=median(chars) if chars else None,
                min_margin=min(margins) if margins else None,
                token_flip_coverage=len(indices), smallest_margins=sorted(margins)[:10],
                retried_samples=sum(s.retries>0 for s in samples))
