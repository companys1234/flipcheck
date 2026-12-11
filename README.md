# flipcheck
Does temperature=0 really give you the same output? Test your inference server under controlled client concurrency.

## Install
```sh
pip install -e .
```
## Run
```sh
flipcheck run --base-url http://localhost:8000/v1 --model your-model --prompts examples/prompts.jsonl --concurrency 1 --concurrency 8 --concurrency 32 --runs 50 --out report.json
flipcheck report report.json --format md
```
Concurrency includes one target and up to C-1 background requests. Use only servers you own or are authorized to load-test. For hosted APIs use `--concurrency 1` and respect rate limits. Set FLIPCHECK_API_KEY if needed. `--endpoint completion` selects legacy completions. `--prefix-cache enabled` records a user-supplied label, not a server configuration change. `--fail-on-flip` exits 1 for observed differences including unstable references.

## Python API
```python
import asyncio
from flipcheck import Client, run, build_report
async def main():
    async with Client('http://localhost:8000/v1', 'your-model') as client:
        results = await run(client, ['Explain gravity'], concurrency=[1, 8], runs=10)
        print(build_report(results))
asyncio.run(main())
```
## Methodology
Three sequential reference calls precede each prompt experiment. The first is the comparison reference. Each level maintains independent background workers and sends target requests sequentially. Actual GPU batch membership is not observable through the API. Compare cache settings in separate runs. Token indices are zero-based; character offsets are separate. Text equality is exact. Margins are top-two returned logprob gaps, not causal evidence. Wilson intervals assume independent trials; correlated server behavior can invalidate that assumption. A zero flip rate is not proof of invariance. Retries may alter load. Reports include raw prompts and responses; treat them as potentially sensitive. No real GPU results are claimed.

## Tests
```sh
pip install -e '.[dev]'
pytest -q
```
## Further reading
- [Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/)
- [vLLM documentation](https://docs.vllm.ai/)
- [SGLang documentation](https://docs.sglang.ai/)
