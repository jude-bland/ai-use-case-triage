"""The screening questions, defined once and shared by the web app, CLI and CSV import.

Every question is a yes/no. "Yes" always means the risky thing applies, so a use case
with no ticks at all is minimal risk.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Question:
    key: str
    text: str
    help: str = ""


# Annex III areas. Value is (label, short explanation shown under the drop-down).
HIGH_RISK_DOMAINS: dict[str, tuple[str, str]] = {
    "none": ("None of the areas below", ""),
    "biometrics": (
        "Biometrics",
        "Remote biometric identification, biometric categorisation, emotion recognition.",
    ),
    "critical_infrastructure": (
        "Critical infrastructure",
        "Safety components in digital infrastructure, road traffic, water, gas, heating or electricity.",
    ),
    "education": (
        "Education and training",
        "Admissions, grading, assessing learning levels, monitoring cheating in exams.",
    ),
    "employment": (
        "Employment and HR",
        "Recruitment, screening or ranking candidates, promotion, termination, task allocation, monitoring staff.",
    ),
    "essential_services": (
        "Essential services",
        "Credit scoring, loan decisions, insurance pricing, access to public benefits, emergency dispatch.",
    ),
    "law_enforcement": (
        "Law enforcement",
        "Risk assessment of individuals, evidence reliability, profiling during investigations.",
    ),
    "migration": (
        "Migration, asylum and border control",
        "Risk assessment of travellers, examining visa or asylum applications.",
    ),
    "justice": (
        "Justice and democratic processes",
        "Assisting a court to research or apply the law, influencing elections.",
    ),
}

# Article 6(3): a use case in an Annex III area is not high-risk if it only does one of
# these narrow tasks AND does not profile individuals.
EXCEPTION_QUESTIONS: list[Question] = [
    Question(
        "ex_narrow_procedural",
        "It performs a narrow procedural task (for example spotting duplicates or sorting files).",
    ),
    Question(
        "ex_improves_human",
        "It only improves the result of work a person has already completed.",
    ),
    Question(
        "ex_detects_patterns",
        "It detects patterns in earlier decisions without replacing or influencing the human assessment.",
    ),
    Question(
        "ex_preparatory",
        "It only does a preparatory task for an assessment a person will carry out.",
    ),
    Question(
        "ex_profiles_people",
        "It profiles individuals (evaluates personal aspects such as performance, behaviour or reliability).",
        "Profiling always keeps an Annex III use case high-risk, whatever else is ticked.",
    ),
]

SECTIONS: list[tuple[str, list[Question]]] = [
    (
        "Banned practices (EU AI Act, Article 5)",
        [
            Question(
                "manipulative_techniques",
                "It uses subliminal or deliberately manipulative techniques that distort people's decisions.",
            ),
            Question(
                "exploits_vulnerabilities",
                "It exploits people's age, disability or social or economic situation.",
            ),
            Question(
                "social_scoring",
                "It scores people on social behaviour or personality, leading to unfair treatment.",
            ),
            Question(
                "emotion_recognition_work",
                "It infers emotions of people at work or in education.",
                "Medical and safety uses are exempt, but need Legal to confirm.",
            ),
            Question(
                "face_scraping",
                "It builds face databases by scraping images from the internet or CCTV.",
            ),
            Question(
                "biometric_categorisation",
                "It uses biometric data to infer race, politics, religion, sexual orientation or similar.",
            ),
            Question(
                "predictive_policing",
                "It predicts that an individual will commit a crime based only on profiling.",
            ),
        ],
    ),
    (
        "Regulated products (EU AI Act, Article 6(1))",
        [
            Question(
                "regulated_product",
                "It is, or is a safety component of, a product covered by EU product safety law "
                "(medical devices, machinery, vehicles, toys, lifts and so on).",
            ),
        ],
    ),
    (
        "Transparency (EU AI Act, Article 50)",
        [
            Question(
                "interacts_with_people",
                "People interact directly with it (for example a chatbot or voice assistant).",
            ),
            Question(
                "generates_public_content",
                "It generates images, audio, video or text that will be shared outside the organisation.",
            ),
        ],
    ),
    (
        "General-purpose AI (EU AI Act, Article 53)",
        [
            Question(
                "trains_model_for_others",
                "We train or fine-tune a general-purpose model that other people or companies will use.",
            ),
        ],
    ),
    (
        "Personal data (GDPR / UK GDPR)",
        [
            Question(
                "personal_data",
                "It processes personal data (customers, staff, candidates, anyone identifiable).",
            ),
            Question(
                "special_category_data",
                "It processes special category data (health, biometrics, ethnicity, religion, "
                "union membership, sexual orientation) or criminal records.",
            ),
            Question(
                "large_scale_or_profiling",
                "It processes personal data at large scale, monitors people systematically, or profiles them.",
            ),
        ],
    ),
    (
        "Automated decisions (GDPR / UK GDPR, Article 22)",
        [
            Question(
                "solely_automated",
                "Decisions about people are made with no meaningful human review.",
            ),
            Question(
                "significant_effect",
                "Those decisions have legal or similarly significant effects (credit, jobs, benefits, services).",
            ),
        ],
    ),
    (
        "Vendors (internal policy)",
        [
            Question(
                "unapproved_vendor",
                "It sends company or client data to an AI service that IT has not approved.",
            ),
        ],
    ),
]

ALL_QUESTIONS: list[Question] = EXCEPTION_QUESTIONS + [q for _, qs in SECTIONS for q in qs]
QUESTION_KEYS: list[str] = [q.key for q in ALL_QUESTIONS]
