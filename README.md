# 🛡️ AI Use Case Triage

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-register-003B57?logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/tests-30%20passing-2ea44f)
![License](https://img.shields.io/badge/license-MIT-blue)

A tool that rates proposed AI use cases **🟢 Green, 🟠 Amber or 🔴 Red** depending on how much governance they need under the **EU AI Act**, **GDPR / UK GDPR** and internal policy, and tells the person who submitted it exactly what has to happen next.

![Rating a use case: the result, why it was rated that way and what happens next](docs/assess.png)

![The register dashboard](docs/register.png)

## Why I built this

When employees start using AI, a governance team quickly gets a queue of ideas: chatbots, CV screeners, meeting summarisers, image generators. Most are low risk, a few need careful controls, and some aren't allowed at all. Reviewing every one by hand from scratch is slow and inconsistent.

This project is my own independent version of an idea that I worked on previously, built from scratch to show how the triage logic works. It doesn't contain any code, data or content from Version 1 or Credo AI.

## How it works

```mermaid
flowchart LR
    A[Employee submits<br/>an AI use case] --> B[Answer screening<br/>questions]
    B --> C{Rules engine}
    C -->|Banned practice| R1[🔴 Red<br/>Do not proceed]
    C -->|High risk or<br/>automated decisions| R2[🔴 Red<br/>Full governance and legal review]
    C -->|Transparency, personal data<br/>or vendor checks| A1[🟠 Amber<br/>Governance review]
    C -->|Nothing triggered| G1[🟢 Green<br/>Standard controls]
    R1 & R2 & A1 & G1 --> D[(SQLite<br/>register)]
    D --> E[Reports by rating,<br/>team and trigger]
```

1. Someone describes the use case and answers yes or no to a set of screening questions.
2. Each rule checks the answers against one area of law or policy and returns **findings**: which article was triggered, why, and the obligations that come with it.
3. The overall rating is the most serious finding. The EU AI Act risk tier is reported separately.
4. The result can be saved to a **SQLite register**, which gives the governance team a running view of every submission.

## What the ratings mean

| Rating | When | What happens next |
|---|---|---|
| 🟢 **Green** | No rules triggered. Minimal risk. | Approved with standard controls: add to the register, follow the acceptable use policy, AI literacy training (EU AI Act, Article 4). |
| 🟠 **Amber** | Transparency duties, personal data, an unapproved vendor, or a high-risk area where the narrow task exception applies. | Governance team review. The listed controls go in place before launch. |
| 🔴 **Red** | A high-risk AI system, or solely automated decisions with significant effects on people. | AI governance board and Legal sign-off, a named owner and a full compliance plan before anything is built or bought. |
| 🔴 **Red: Do not proceed** | A practice banned under Article 5. | Stop and escalate to Legal. |

## What it checks

| Area | Source | Example triggers |
|---|---|---|
| Banned practices | EU AI Act, Article 5 | Emotion recognition at work, social scoring, manipulative techniques |
| High-risk areas | EU AI Act, Article 6(2) and Annex III | Recruitment and HR, credit scoring, education, biometrics, critical infrastructure |
| Narrow task exception | EU AI Act, Article 6(3) | Spotting duplicate job applications without profiling anyone |
| Regulated products | EU AI Act, Article 6(1) and Annex I | AI in medical devices, machinery or vehicles |
| Transparency | EU AI Act, Article 50 | Chatbots, AI-generated images or text shared externally |
| General-purpose AI | EU AI Act, Article 53 | Training or fine-tuning a model for others to use |
| Personal data | GDPR / UK GDPR, Articles 5, 6, 9 and 35 | Customer data, health data, DPIA screening |
| Automated decisions | GDPR / UK GDPR, Article 22 | Approving loans or rejecting candidates with no human review |
| Vendors | Internal policy | Sending client data to an AI service IT hasn't approved |

## Getting started

You need [Python 3.10 or later](https://www.python.org/downloads/).

```bash
git clone https://github.com/jude-bland/ai-use-case-triage.git
cd ai-use-case-triage
pip install -r requirements.txt
```

### Web app

```bash
streamlit run app.py
```

This opens the app in your browser. Fill in the form on the **Assess a use case** tab, or go to **Register** and select **Load example use cases** to see the dashboard with ten sample submissions.

### Mac app

A native macOS wrapper runs the web app in its own window, with no browser tab or terminal. **[Download the latest release](https://github.com/jude-bland/ai-use-case-triage/releases/latest)** (Apple Silicon Macs), or build it yourself below. It needs Python 3.10 or later installed. On first launch it sets up its own environment (about a minute, needs internet).

```bash
macapp/build.sh    # creates macapp/build/AI Use Case Triage.app
```

Drag the app to `/Applications`. Your register is kept in `~/Library/Application Support/AI Use Case Triage/`. The app is only ad-hoc signed, so on another Mac right-click it and choose **Open** the first time.

### Command line

The command line tool needs nothing beyond Python itself.

```bash
python -m triage assess                                # answer the questions for one use case
python -m triage batch examples/use_cases.csv          # rate a whole CSV of use cases
python -m triage batch examples/use_cases.csv --save   # ...and save them to the register
python -m triage report                                # summary of the register
python -m triage list                                  # everything in the register
```

Example output from the batch command:

```text
Use case                          Team                    Rating
------------------------------------------------------------------------------
Spreadsheet formula helper        Finance                 [GREEN]
Policy document search            IT                      [GREEN]
Code documentation generator      Engineering             [GREEN]
Customer support chatbot          Customer Service        [AMBER]
Social media image generator      Marketing               [AMBER]
Sales call summaries              Sales                   [AMBER]
Duplicate application checker     HR                      [AMBER]
CV screening and ranking          HR                      [RED]
Loan pre-approval engine          Consulting              [RED]
Meeting mood tracker              People Team             [RED]
------------------------------------------------------------------------------
10 use cases: 3 red, 4 amber, 3 green
```

Add `--details` to see the full reasoning for each one, or `--out results.csv` to export the results.

### Rating your own list of use cases

Copy `examples/use_cases.csv` and fill in one row per use case. Answer each question column with `yes` or `no`. The `domain` column takes one of: `none`, `biometrics`, `critical_infrastructure`, `education`, `employment`, `essential_services`, `law_enforcement`, `migration` or `justice`.

## The register and SQL reporting

Every saved assessment goes into two tables: `use_cases` (one row per submission) and `findings` (one row per rule triggered). That makes it easy to answer the questions a governance team actually asks. For example, which teams are submitting the riskiest ideas:

```sql
SELECT team,
       COUNT(*) AS total,
       SUM(rating = 'RED')   AS red,
       SUM(rating = 'AMBER') AS amber,
       SUM(rating = 'GREEN') AS green
FROM use_cases
GROUP BY team
ORDER BY red DESC, amber DESC;
```

The queries behind the report are in [`triage/register.py`](triage/register.py).

## Project structure

```text
ai-use-case-triage/
├── app.py                 Streamlit web app
├── macapp/                Mac app wrapper (Swift) and build script
├── .streamlit/            Light theme settings
├── triage/
│   ├── models.py          Rating, UseCase, Finding and Result types
│   ├── questions.py       The screening questions, defined once and shared everywhere
│   ├── rules.py           One rule per area of law or policy
│   ├── engine.py          Runs the rules and works out the overall rating
│   ├── design.py          GOV.UK Design System styling for the web app
│   ├── register.py        SQLite register and reporting queries
│   ├── batch.py           CSV import
│   └── cli.py             Command line interface
├── examples/
│   └── use_cases.csv      Ten fictional use cases
├── tests/
│   └── test_engine.py     Tests for every rating route
└── docs/
    ├── assess.png         Screenshot: rating a use case
    └── register.png       Screenshot: the register
```

## Adding another law or policy

Each rule is a small function that takes a use case and returns a list of findings. To cover something new, such as a sector regulation or your own company's policy:

1. Add any new questions to `triage/questions.py`.
2. Write a rule function in `triage/rules.py` that returns `Finding`s.
3. Add it to the `RULES` list at the bottom of that file.

The CLI, web app, CSV import and register all pick it up automatically.

## Running the tests

```bash
python -m pytest
```

## Limitations

- **This is a screening aid, not legal advice.** It points a use case to the right level of review. Final decisions belong with the governance team and Legal.
- The questions simplify the law. Edge cases, such as the exact boundaries of Annex III, need a person to look at them.
- EU AI Act obligations are being phased in over several years, and the timeline has been subject to change. Check the current dates before relying on them.
- The tool assumes the organisation is mainly a **deployer** of AI. Companies building AI products for others take on more provider obligations than are listed here.

## About me

I'm Jude, an MSc AI in Business student helping small companies with automation, websites and AI governance.
[LinkedIn](https://www.linkedin.com/in/jude-bland-691a3a210/) · [GitHub](https://github.com/jude-bland)
