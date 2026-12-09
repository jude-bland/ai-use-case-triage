"""Command line interface. Needs nothing beyond the Python standard library.

    python -m triage assess
    python -m triage batch examples/use_cases.csv [--save] [--details] [--out results.csv]
    python -m triage report
    python -m triage list
"""

from __future__ import annotations

import argparse
import csv
import sys

from . import register
from .batch import load_csv
from .engine import assess
from .models import Rating, Result, UseCase
from .questions import ALL_QUESTIONS, EXCEPTION_QUESTIONS, HIGH_RISK_DOMAINS

DEFAULT_DB = "register.db"
WIDTH = 78


def _ask(prompt: str) -> str:
    return input(prompt).strip()


def _ask_yes_no(text: str) -> bool:
    while True:
        answer = _ask(f"  {text} [y/N] ").lower()
        if answer in ("", "n", "no"):
            return False
        if answer in ("y", "yes"):
            return True
        print("  Please answer y or n.")


def print_details(result: Result) -> None:
    print(f"\n{result.use_case.title}: {result.rating.label.upper()}")
    print(f"  EU AI Act tier: {result.ai_act_tier}")
    print(f"  Decision: {result.decision}")
    for f in result.findings:
        print(f"\n  [{f.rating.name}] {f.title} ({f.source})")
        print(f"    {f.reason}")
        for o in f.obligations:
            print(f"      - {o}")
    print("\n  Next steps:")
    for i, step in enumerate(result.next_steps, 1):
        print(f"    {i}. {step}")


def cmd_assess(args: argparse.Namespace) -> int:
    title = _ask("Title: ")
    if not title:
        print("A title is required.", file=sys.stderr)
        return 1
    team = _ask("Team: ")
    submitter = _ask("Submitted by: ")
    description = _ask("Short description: ")

    print("\nWhich area does it work in?")
    keys = list(HIGH_RISK_DOMAINS)
    for i, k in enumerate(keys):
        print(f"  {i}. {HIGH_RISK_DOMAINS[k][0]}")
    domain = "none"
    choice = _ask("Choose a number [0]: ")
    if choice.isdigit() and int(choice) < len(keys):
        domain = keys[int(choice)]

    print("\nAnswer yes only for what applies.")
    answers = {}
    exception_keys = {q.key for q in EXCEPTION_QUESTIONS}
    for q in ALL_QUESTIONS:
        if q.key in exception_keys and domain == "none":
            answers[q.key] = False
            continue
        answers[q.key] = _ask_yes_no(q.text)

    result = assess(UseCase(title, description, team, submitter, domain, answers))
    print_details(result)
    if _ask("\nSave to the register? [y/N] ").lower() in ("y", "yes"):
        with register.connect(args.db) as conn:
            register.save(conn, result)
        print("Saved.")
    return 0


def cmd_batch(args: argparse.Namespace) -> int:
    try:
        use_cases = load_csv(args.csv)
    except (OSError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    results = [assess(uc) for uc in use_cases]

    print(f"{'Use case':<34}{'Team':<24}Rating")
    print("-" * WIDTH)
    for r in results:
        print(f"{r.use_case.title[:32]:<34}{r.use_case.team[:22]:<24}[{r.rating.name}]")
    print("-" * WIDTH)
    counts = {rt: sum(1 for r in results if r.rating == rt) for rt in Rating}
    print(
        f"{len(results)} use cases: {counts[Rating.RED]} red, "
        f"{counts[Rating.AMBER]} amber, {counts[Rating.GREEN]} green"
    )

    if args.details:
        for r in results:
            print_details(r)

    if args.save:
        with register.connect(args.db) as conn:
            for r in results:
                register.save(conn, r)
        print(f"\nSaved {len(results)} use cases to {args.db}")

    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["title", "team", "rating", "ai_act_tier", "decision", "findings"])
            for r in results:
                w.writerow(
                    [
                        r.use_case.title,
                        r.use_case.team,
                        r.rating.name,
                        r.ai_act_tier,
                        r.decision,
                        "; ".join(f.title for f in r.findings),
                    ]
                )
        print(f"Wrote {args.out}")
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    with register.connect(args.db) as conn:
        data = register.summary(conn)
    if not data["by_rating"]:
        print("The register is empty. Try: python -m triage batch examples/use_cases.csv --save")
        return 0
    counts = {r["rating"]: r["total"] for r in data["by_rating"]}
    print(
        f"{sum(counts.values())} use cases: {counts.get('RED', 0)} red, "
        f"{counts.get('AMBER', 0)} amber, {counts.get('GREEN', 0)} green"
    )
    print(f"\n{'Team':<24}{'Total':>6}{'Red':>6}{'Amber':>7}{'Green':>7}")
    print("-" * 50)
    for r in data["by_team"]:
        print(f"{r['team'][:22]:<24}{r['total']:>6}{r['red']:>6}{r['amber']:>7}{r['green']:>7}")
    print("\nMost common triggers")
    print("-" * WIDTH)
    for r in data["top_findings"]:
        print(f"{r['use_cases']:>3}  {r['title']} ({r['source']})")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    with register.connect(args.db) as conn:
        rows = register.list_use_cases(conn)
    if not rows:
        print("The register is empty.")
        return 0
    print(f"{'#':<4}{'Date':<12}{'Use case':<34}{'Team':<20}Rating")
    print("-" * WIDTH)
    for r in reversed(rows):
        print(f"{r['id']:<4}{r['date']:<12}{r['title'][:32]:<34}{r['team'][:18]:<20}[{r['rating']}]")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="triage", description="Rate AI use cases Green, Amber or Red.")
    p.add_argument("--db", default=DEFAULT_DB, help=f"register file (default {DEFAULT_DB})")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("assess", help="answer the questions for one use case").set_defaults(func=cmd_assess)

    b = sub.add_parser("batch", help="rate a CSV of use cases")
    b.add_argument("csv")
    b.add_argument("--save", action="store_true", help="save the results to the register")
    b.add_argument("--details", action="store_true", help="show the full reasoning")
    b.add_argument("--out", help="write the results to a CSV file")
    b.set_defaults(func=cmd_batch)

    sub.add_parser("report", help="summary of the register").set_defaults(func=cmd_report)
    sub.add_parser("list", help="everything in the register").set_defaults(func=cmd_list)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)
