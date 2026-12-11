from dataclasses import dataclass, field

@dataclass
class Completion:
    text: str
    tokens: list[str] = field(default_factory=list)
    logprobs: list[float | None] = field(default_factory=list)
    alternatives: list[list[float]] = field(default_factory=list)
    latency: float = 0.0
    retries: int = 0

@dataclass
class RunResult:
    prompt: str
    concurrency: int
    references: list[Completion]
    samples: list[Completion]
    background_completed: int = 0
