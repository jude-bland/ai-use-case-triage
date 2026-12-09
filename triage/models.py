"""Plain data types shared by the rules, engine, register and interfaces."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum


class Rating(IntEnum):
    """Ordered so that the overall rating is simply the maximum of the findings."""

    GREEN = 0
    AMBER = 1
    RED = 2

    @property
    def label(self) -> str:
        return self.name.capitalize()


@dataclass
class UseCase:
    title: str
    description: str = ""
    team: str = ""
    submitter: str = ""
    domain: str = "none"
    answers: dict[str, bool] = field(default_factory=dict)

    def yes(self, key: str) -> bool:
        return bool(self.answers.get(key, False))


@dataclass
class Finding:
    """One rule firing: what was triggered, why, and what has to happen as a result."""

    rating: Rating
    title: str
    source: str
    reason: str
    obligations: list[str] = field(default_factory=list)
    tier: str | None = None  # EU AI Act tier this finding implies, if any
    prohibited: bool = False  # a banned practice: stop, do not proceed


@dataclass
class Result:
    use_case: UseCase
    rating: Rating
    ai_act_tier: str
    decision: str
    findings: list[Finding]
    next_steps: list[str]

    @property
    def prohibited(self) -> bool:
        return any(f.prohibited for f in self.findings)
