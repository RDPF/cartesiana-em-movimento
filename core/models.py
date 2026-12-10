from dataclasses import dataclass, field
from typing import Any, Optional
import time

@dataclass
class Challenge:
    prompt: str
    target: Any
    meta: dict = field(default_factory=dict)

@dataclass
class Attempt:
    value: Any
    correct: bool
    source: str
    ts: float = field(default_factory=time.time)

@dataclass
class RoundState:
    index: int = 0
    challenge: Optional[Challenge] = None
    attempts: list[Attempt] = field(default_factory=list)
    finished: bool = False
