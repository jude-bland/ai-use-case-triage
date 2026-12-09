"""Tests for every route to a rating, plus the register and CSV import."""

from pathlib import Path

import pytest

from triage import Rating, UseCase, assess, register
from triage.batch import load_csv
from triage.cli import main
from triage.rules import EXCEPTION, HIGH_RISK, LIMITED, MINIMAL, PROHIBITED

EXAMPLES = Path(__file__).parent.parent / "examples" / "use_cases.csv"


def case(domain="none", **yes):
    return UseCase("Test", domain=domain, answers={k: True for k in yes})


# --- Green -----------------------------------------------------------------


def test_nothing_triggered_is_green():
    r = assess(case())
    assert r.rating == Rating.GREEN
    assert r.findings == []
    assert r.ai_act_tier == MINIMAL
    assert any("Article 4" in s for s in r.next_steps)


# --- Amber -----------------------------------------------------------------


@pytest.mark.parametrize(
    "key",
    [
        "interacts_with_people",
        "generates_public_content",
        "trains_model_for_others",
        "personal_data",
        "special_category_data",
        "large_scale_or_profiling",
        "unapproved_vendor",
    ],
)
def test_single_trigger_is_amber(key):
    assert assess(case(**{key: True})).rating == Rating.AMBER


def test_transparency_sets_limited_tier():
    assert assess(case(interacts_with_people=True)).ai_act_tier == LIMITED


def test_special_category_data_also_asks_for_a_dpia():
    titles = [f.title for f in assess(case(special_category_data=True)).findings]
    assert any("impact assessment" in t for t in titles)


def test_narrow_task_exception_is_amber_not_red():
    r = assess(case("employment", ex_narrow_procedural=True))
    assert r.rating == Rating.AMBER
    assert r.ai_act_tier == EXCEPTION


# --- Red -------------------------------------------------------------------


def test_high_risk_area_is_red():
    r = assess(case("employment"))
    assert r.rating == Rating.RED
    assert r.ai_act_tier == HIGH_RISK


def test_profiling_defeats_the_exception():
    r = assess(case("employment", ex_narrow_procedural=True, ex_profiles_people=True))
    assert r.rating == Rating.RED


def test_exception_answers_are_ignored_outside_annex_iii():
    assert assess(case("none", ex_narrow_procedural=True)).rating == Rating.GREEN


def test_regulated_product_is_red():
    r = assess(case(regulated_product=True))
    assert r.rating == Rating.RED
    assert r.ai_act_tier == HIGH_RISK


def test_solely_automated_significant_decisions_are_red():
    assert assess(case(solely_automated=True, significant_effect=True)).rating == Rating.RED


def test_automated_without_significant_effect_is_not_red():
    assert assess(case(solely_automated=True)).rating == Rating.GREEN
    assert assess(case(significant_effect=True)).rating == Rating.GREEN


# --- Red: do not proceed ---------------------------------------------------


@pytest.mark.parametrize(
    "key",
    [
        "manipulative_techniques",
        "exploits_vulnerabilities",
        "social_scoring",
        "emotion_recognition_work",
        "face_scraping",
        "biometric_categorisation",
        "predictive_policing",
    ],
)
def test_banned_practice_means_do_not_proceed(key):
    r = assess(case(**{key: True}))
    assert r.rating == Rating.RED
    assert r.prohibited
    assert r.ai_act_tier == PROHIBITED
    assert r.decision.startswith("Do not proceed")


# --- Overall rating --------------------------------------------------------


def test_overall_rating_is_the_most_serious_finding():
    r = assess(case("employment", personal_data=True, interacts_with_people=True))
    assert r.rating == Rating.RED
    assert [f.rating for f in r.findings] == sorted((f.rating for f in r.findings), reverse=True)


# --- CSV import ------------------------------------------------------------


def test_examples_rate_as_documented():
    results = [assess(uc) for uc in load_csv(EXAMPLES)]
    ratings = [r.rating for r in results]
    assert len(results) == 10
    assert ratings.count(Rating.RED) == 3
    assert ratings.count(Rating.AMBER) == 4
    assert ratings.count(Rating.GREEN) == 3
    by_title = {r.use_case.title: r.rating for r in results}
    assert by_title["CV screening and ranking"] == Rating.RED
    assert by_title["Duplicate application checker"] == Rating.AMBER


def test_csv_rejects_bad_answer(tmp_path):
    f = tmp_path / "bad.csv"
    f.write_text("title,personal_data\nThing,maybe\n")
    with pytest.raises(ValueError, match="not yes or no"):
        load_csv(f)


def test_csv_rejects_unknown_domain(tmp_path):
    f = tmp_path / "bad.csv"
    f.write_text("title,domain\nThing,space\n")
    with pytest.raises(ValueError, match="unknown domain"):
        load_csv(f)


# --- Register --------------------------------------------------------------


def test_register_round_trip(tmp_path):
    db = tmp_path / "register.db"
    with register.connect(db) as conn:
        for uc in load_csv(EXAMPLES):
            register.save(conn, assess(uc))
    with register.connect(db) as conn:
        rows = register.list_use_cases(conn)
        data = register.summary(conn)
    assert len(rows) == 10
    counts = {r["rating"]: r["total"] for r in data["by_rating"]}
    assert counts == {"RED": 3, "AMBER": 4, "GREEN": 3}
    hr = next(r for r in data["by_team"] if r["team"] == "HR")
    assert (hr["red"], hr["amber"], hr["green"]) == (1, 1, 0)
    assert data["top_findings"][0]["use_cases"] >= 1


# --- CLI -------------------------------------------------------------------


def test_cli_batch_save_report_list(tmp_path, capsys):
    db = str(tmp_path / "r.db")
    assert main(["--db", db, "batch", str(EXAMPLES), "--save"]) == 0
    assert "10 use cases: 3 red, 4 amber, 3 green" in capsys.readouterr().out
    assert main(["--db", db, "report"]) == 0
    assert "10 use cases" in capsys.readouterr().out
    assert main(["--db", db, "list"]) == 0
    assert "Meeting mood tracker" in capsys.readouterr().out
