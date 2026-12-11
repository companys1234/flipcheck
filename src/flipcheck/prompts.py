import json
DEFAULT_PROMPTS=['Explain why the sky is blue in detail.', 'Write a short story about a robot exploring a library.', 'Compare binary search and linear search with examples.']
def read_prompts(path):
    if path is None: return DEFAULT_PROMPTS
    with open(path,encoding='utf-8') as f:
        rows=[json.loads(line) for line in f if line.strip()]
    prompts=[r if isinstance(r,str) else r['prompt'] for r in rows]
    if not prompts or any(not isinstance(p,str) or not p.strip() for p in prompts): raise ValueError('Expected nonempty prompts')
    return prompts
