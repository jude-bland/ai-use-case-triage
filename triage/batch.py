"""Import use cases from a CSV file.

Columns: title, team, submitter, description, domain, then one column per screening
question (see triage/questions.py), answered yes or no. Missing columns count as no.
"""

from __future__ import annotations

import csv
from pathlib import Path

from .models import UseCase
from .questions import HIGH_RISK_DOMAINS, QUESTION_KEYS

TRUE_VALUES = {"yes", "y", "true", "1", "x"}
FALSE_VALUES = {"", "no", "n", "false", "0"}


def _yes_no(value: str, column: str, line: int) -> bool:
    v = (value or "").strip().lower()
    if v in TRUE_VALUES:
        return True
    if v in FALSE_VALUES:
        return False
    raise ValueError(f"Line {line}: '{value}' in column '{column}' is not yes or no")


def load_csv(path: str | Path) -> list[UseCase]:
    use_cases = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or "title" not in reader.fieldnames:
            raise ValueError("The CSV needs a 'title' column")
        for line, row in enumerate(reader, start=2):
            title = (row.get("title") or "").strip()
            if not title:
                continue
            domain = (row.get("domain") or "none").strip().lower() or "none"
            if domain not in HIGH_RISK_DOMAINS:
                raise ValueError(
                    f"Line {line}: unknown domain '{domain}'. Use one of: {', '.join(HIGH_RISK_DOMAINS)}"
                )
            answers = {k: _yes_no(row.get(k, ""), k, line) for k in QUESTION_KEYS}
            use_cases.append(
                UseCase(
                    title=title,
                    description=(row.get("description") or "").strip(),
                    team=(row.get("team") or "").strip(),
                    submitter=(row.get("submitter") or "").strip(),
                    domain=domain,
                    answers=answers,
                )
            )
    return use_cases
