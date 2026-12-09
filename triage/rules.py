"""One rule per area of law or policy.

A rule is a small function that takes a UseCase and returns a list of Findings (empty if
nothing is triggered). To cover something new, write a rule and add it to RULES at the
bottom of this file.
"""

from __future__ import annotations

from typing import Callable

from .models import Finding, Rating, UseCase
from .questions import HIGH_RISK_DOMAINS

# Names for the EU AI Act risk tiers. The engine reports the most serious one.
PROHIBITED = "Prohibited"
HIGH_RISK = "High-risk"
EXCEPTION = "Not high-risk (Article 6(3) exception)"
LIMITED = "Limited risk (transparency duties)"
GPAI = "General-purpose AI model"
MINIMAL = "Minimal risk"

TIER_RANK = {PROHIBITED: 5, HIGH_RISK: 4, EXCEPTION: 3, LIMITED: 2, GPAI: 1, MINIMAL: 0}

HIGH_RISK_OBLIGATIONS = [
    "Risk management system maintained across the whole lifecycle (Article 9)",
    "Data governance and quality controls on training and input data (Article 10)",
    "Technical documentation and automatic logging (Articles 11 and 12)",
    "Human oversight designed in (Article 14)",
    "Accuracy, robustness and cybersecurity testing (Article 15)",
    "Conformity assessment and registration before it is put into use",
]


# ---------------------------------------------------------------------------
# EU AI Act
# ---------------------------------------------------------------------------

_BANNED = [
    ("manipulative_techniques", "Subliminal or manipulative techniques", "Article 5(1)(a)"),
    ("exploits_vulnerabilities", "Exploiting vulnerabilities", "Article 5(1)(b)"),
    ("social_scoring", "Social scoring", "Article 5(1)(c)"),
    ("predictive_policing", "Crime prediction based only on profiling", "Article 5(1)(d)"),
    ("face_scraping", "Untargeted scraping of facial images", "Article 5(1)(e)"),
    ("emotion_recognition_work", "Emotion recognition at work or in education", "Article 5(1)(f)"),
    ("biometric_categorisation", "Biometric categorisation of sensitive traits", "Article 5(1)(g)"),
]


def banned_practices(uc: UseCase) -> list[Finding]:
    return [
        Finding(
            rating=Rating.RED,
            title=f"Banned practice: {title}",
            source=f"EU AI Act, {article}",
            reason="This is a practice prohibited under Article 5. It cannot be built, bought or used.",
            obligations=["Stop work immediately and escalate to Legal."],
            tier=PROHIBITED,
            prohibited=True,
        )
        for key, title, article in _BANNED
        if uc.yes(key)
    ]


def _narrow_task_exception(uc: UseCase) -> bool:
    narrow = any(
        uc.yes(k)
        for k in ("ex_narrow_procedural", "ex_improves_human", "ex_detects_patterns", "ex_preparatory")
    )
    return narrow and not uc.yes("ex_profiles_people")


def high_risk_area(uc: UseCase) -> list[Finding]:
    """Article 6(2) and Annex III, with the Article 6(3) narrow task exception."""
    if uc.domain == "none" or uc.domain not in HIGH_RISK_DOMAINS:
        return []
    area = HIGH_RISK_DOMAINS[uc.domain][0]
    if _narrow_task_exception(uc):
        return [
            Finding(
                rating=Rating.AMBER,
                title=f"High-risk area ({area}) with narrow task exception",
                source="EU AI Act, Article 6(3)",
                reason=(
                    f"The use case is in an Annex III area ({area}) but only performs a narrow task "
                    "and does not profile individuals, so it may fall outside the high-risk rules."
                ),
                obligations=[
                    "Document the assessment that it is not high-risk before launch (Article 6(4))",
                    "Register it in the EU database if the provider relies on the exception",
                    "Legal to confirm the exception applies",
                ],
                tier=EXCEPTION,
            )
        ]
    return [
        Finding(
            rating=Rating.RED,
            title=f"High-risk AI system: {area}",
            source="EU AI Act, Article 6(2) and Annex III",
            reason=f"Use in the area of {area} is listed in Annex III and no exception applies.",
            obligations=HIGH_RISK_OBLIGATIONS,
            tier=HIGH_RISK,
        )
    ]


def regulated_product(uc: UseCase) -> list[Finding]:
    if not uc.yes("regulated_product"):
        return []
    return [
        Finding(
            rating=Rating.RED,
            title="High-risk AI system: regulated product",
            source="EU AI Act, Article 6(1) and Annex I",
            reason="AI that is, or is a safety component of, a product under EU product safety law is high-risk.",
            obligations=HIGH_RISK_OBLIGATIONS,
            tier=HIGH_RISK,
        )
    ]


def transparency(uc: UseCase) -> list[Finding]:
    findings = []
    if uc.yes("interacts_with_people"):
        findings.append(
            Finding(
                rating=Rating.AMBER,
                title="People interact directly with the AI",
                source="EU AI Act, Article 50(1)",
                reason="People must be told they are dealing with an AI system.",
                obligations=["Tell users clearly that they are interacting with AI", "Offer a route to a human"],
                tier=LIMITED,
            )
        )
    if uc.yes("generates_public_content"):
        findings.append(
            Finding(
                rating=Rating.AMBER,
                title="AI-generated content shared externally",
                source="EU AI Act, Article 50(2) and 50(4)",
                reason="Synthetic images, audio, video or text published outside the organisation must be disclosed.",
                obligations=[
                    "Label AI-generated content as such, in a machine-readable way where possible",
                    "Human review before publication",
                ],
                tier=LIMITED,
            )
        )
    return findings


def general_purpose_ai(uc: UseCase) -> list[Finding]:
    if not uc.yes("trains_model_for_others"):
        return []
    return [
        Finding(
            rating=Rating.AMBER,
            title="Providing a general-purpose AI model",
            source="EU AI Act, Article 53",
            reason="Training or fine-tuning a model for others to use makes the organisation a provider.",
            obligations=[
                "Technical documentation for the AI Office and downstream users",
                "Copyright compliance policy",
                "Public summary of the training content",
            ],
            tier=GPAI,
        )
    ]


# ---------------------------------------------------------------------------
# GDPR / UK GDPR
# ---------------------------------------------------------------------------


def personal_data(uc: UseCase) -> list[Finding]:
    findings = []
    special = uc.yes("special_category_data")
    if uc.yes("personal_data") or special:
        findings.append(
            Finding(
                rating=Rating.AMBER,
                title="Processes personal data",
                source="GDPR / UK GDPR, Articles 5 and 6",
                reason="Personal data needs a lawful basis, a clear purpose and data minimisation.",
                obligations=[
                    "Record the lawful basis and purpose",
                    "Update the privacy notice",
                    "Check the retention period and access controls",
                ],
            )
        )
    if special:
        findings.append(
            Finding(
                rating=Rating.AMBER,
                title="Processes special category data",
                source="GDPR / UK GDPR, Article 9",
                reason="Special category data is banned by default unless a specific condition applies.",
                obligations=["Identify an Article 9 condition", "Apply extra access restrictions"],
            )
        )
    if special or uc.yes("large_scale_or_profiling"):
        findings.append(
            Finding(
                rating=Rating.AMBER,
                title="Data protection impact assessment needed",
                source="GDPR / UK GDPR, Article 35",
                reason="Large-scale, systematic or sensitive processing is likely to need a DPIA.",
                obligations=["Complete a DPIA with the Data Protection Officer before launch"],
            )
        )
    return findings


def automated_decisions(uc: UseCase) -> list[Finding]:
    if not (uc.yes("solely_automated") and uc.yes("significant_effect")):
        return []
    return [
        Finding(
            rating=Rating.RED,
            title="Solely automated decisions with significant effects",
            source="GDPR / UK GDPR, Article 22",
            reason="People have the right not to be subject to solely automated decisions that significantly affect them.",
            obligations=[
                "Add meaningful human review, or identify an Article 22(2) exception",
                "Explain the logic to the affected person",
                "Give people a way to contest the decision",
            ],
        )
    ]


# ---------------------------------------------------------------------------
# Internal policy
# ---------------------------------------------------------------------------


def vendors(uc: UseCase) -> list[Finding]:
    if not uc.yes("unapproved_vendor"):
        return []
    return [
        Finding(
            rating=Rating.AMBER,
            title="AI service not approved by IT",
            source="Internal policy",
            reason="Company or client data would be sent to an AI service that has not been through vendor review.",
            obligations=[
                "Complete IT security and vendor review before use",
                "Confirm a data processing agreement is in place",
                "Confirm the vendor does not train on our data",
            ],
        )
    ]


Rule = Callable[[UseCase], list[Finding]]

RULES: list[Rule] = [
    banned_practices,
    high_risk_area,
    regulated_product,
    transparency,
    general_purpose_ai,
    personal_data,
    automated_decisions,
    vendors,
]
