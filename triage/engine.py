"""Runs every rule and works out the overall rating."""

from __future__ import annotations

from .models import Finding, Rating, Result, UseCase
from .rules import MINIMAL, RULES, TIER_RANK

STANDARD_CONTROLS = [
    "Add the use case to the AI register",
    "Follow the acceptable use policy",
    "Complete AI literacy training (EU AI Act, Article 4)",
]


def _tier(findings: list[Finding]) -> str:
    tiers = [f.tier for f in findings if f.tier]
    return max(tiers, key=lambda t: TIER_RANK[t]) if tiers else MINIMAL


def _decision_and_steps(rating: Rating, findings: list[Finding]) -> tuple[str, list[str]]:
    if any(f.prohibited for f in findings):
        return (
            "Do not proceed. Stop and escalate to Legal.",
            ["Stop all work, procurement and testing", "Escalate to Legal straight away"],
        )
    if rating == Rating.RED:
        return (
            "Not approved yet: AI governance board and Legal sign-off required.",
            [
                "Name an accountable owner for the use case",
                "Prepare a full compliance plan covering every finding below",
                "Get AI governance board and Legal sign-off before anything is built or bought",
            ],
        )
    if rating == Rating.AMBER:
        controls = []
        for f in findings:
            for o in f.obligations:
                if o not in controls:
                    controls.append(o)
        return (
            "Governance team review. Approved once the listed controls are in place.",
            ["Send to the governance team for review"]
            + [f"Put in place before launch: {c}" for c in controls]
            + STANDARD_CONTROLS,
        )
    return "Approved with standard controls.", STANDARD_CONTROLS


def assess(use_case: UseCase) -> Result:
    findings: list[Finding] = []
    for rule in RULES:
        findings.extend(rule(use_case))
    findings.sort(key=lambda f: f.rating, reverse=True)
    rating = max((f.rating for f in findings), default=Rating.GREEN)
    decision, steps = _decision_and_steps(rating, findings)
    return Result(use_case, rating, _tier(findings), decision, findings, steps)
