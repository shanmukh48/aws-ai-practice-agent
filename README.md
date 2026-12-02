# AWS AIF-C01 Mock Test — Practice App

Practise for the **AWS Certified AI Practitioner** exam
(AIF-C01) with **300 original scenario-based practice questions**.

> These questions are written fresh for this app, in the style of the real
> exam and from the official exam guide topics. They are **not real exam
> questions** and not exam dumps.

## The real exam, at a glance

| | |
| --- | --- |
| Exam code | AIF-C01 |
| Questions | 65 (50 scored + 15 unscored) |
| Time | 90 minutes |
| Question types | Multiple choice (1 of 4) and multiple response (2 of 5) |
| Passing score | 700 out of 1000 (scaled) |
| Fee | $100 USD |
| Valid for | 3 years |

| Domain | Weight | Questions in this app |
| --- | --- | --- |
| 1. Fundamentals of AI and ML | 20% | 60 |
| 2. Fundamentals of Generative AI | 24% | 72 |
| 3. Applications of Foundation Models | 28% | 84 |
| 4. Guidelines for Responsible AI | 14% | 42 |
| 5. Security, Compliance, and Governance for AI Solutions | 14% | 42 |
| **Total** | | **300** |

## How to run it on your Mac

```bash
cd aws-ai-practitioner-mock-test
pip install -r requirements.txt
python3 -m streamlit run app.py
```

Then open http://localhost:8501 in your browser.

## What the app does

1. **Home** — the exam facts and your progress summary.
2. **Full Mock Exam** — 65 questions drawn at the real exam weights
   (13 fundamentals of AI/ML, 16 generative AI, 18 foundation-model
   applications, 9 responsible AI, 9 security and governance), a
   90-minute countdown timer, one question at a time with Next / Previous
   and flag-for-review. At the end you get your score, an estimated scaled
   score against the 700 pass mark, a per-domain breakdown, and a review
   of every question with its explanation.
3. **Domain Quiz** — pick one domain, 10 or 20 questions, untimed, with
   the explanation shown right after each answer.
4. **Practice by Topic** — pick one topic or service (Bedrock, SageMaker,
   RAG, prompt engineering, responsible AI, ...) and practise 10 or 20
   questions on just that topic. The home screen lists the main topics,
   with their question counts.
5. **Review Mistakes** — re-attempt every question you have answered
   wrong before.
6. **Progress** — a table of all past attempts plus accuracy by domain,
   so you can see your weak areas improve.

Your attempts are saved in `attempts.db` (SQLite, created automatically)
on your own computer. Nothing is uploaded anywhere, and no API key is
needed.

**About the scaled score:** the app estimates a scaled score from your
percentage correct on a simple linear scale. AWS does not publish its
exact scoring formula, so this is only an estimate — use it to track
progress, not as a guarantee of the real result.

## Files

| File | What it is |
| --- | --- |
| `app.py` | The whole Streamlit app |
| `questions/domain1-fundamentals-ai-ml.json` | 60 questions — Fundamentals of AI and ML |
| `questions/domain2-generative-ai.json` | 72 questions — Fundamentals of Generative AI |
| `questions/domain3-foundation-model-applications.json` | 84 questions — Applications of Foundation Models |
| `questions/domain4-responsible-ai.json` | 42 questions — Guidelines for Responsible AI |
| `questions/domain5-security-governance.json` | 42 questions — Security, Compliance, and Governance |
| `requirements.txt` | Python packages (Streamlit only) |
| `validate_questions.py` | Checks the question bank: counts, fields, answers |
| `attempts.db` | Your saved attempts (created on first run) |

## How a question looks (JSON)

```json
{
  "id": "D1-001",
  "domain": 1,
  "topic": "Supervised learning",
  "service": "SageMaker",
  "difficulty": "medium",
  "question": "A company wants to predict which customers are likely to cancel...",
  "options": ["...", "...", "...", "..."],
  "correct": [0],
  "explanation": "Why the correct answer is right...",
  "why_wrong": {
    "1": "Why option B is wrong...",
    "2": "Why option C is wrong...",
    "3": "Why option D is wrong..."
  }
}
```

- `correct` is a list of option numbers (starting at 0). One number for a
  single-answer question, two numbers for a "Select TWO" question.
- `why_wrong` has one entry per **incorrect** option, keyed by its number.
- `service` is the one main AWS service or topic the question tests
  (e.g. "Bedrock", "SageMaker", "RAG"). It powers the
  **Practice by Topic** mode.

To add a question, copy one entry, give it the next free id, and run the
checker below.

## Check the question bank

```bash
python3 validate_questions.py
```

It loads all 300 questions and checks: the per-domain counts (60 / 72 /
84 / 42 / 42), every question has text, unique options, valid correct
answers and a non-empty explanation, no duplicated questions, and it
simulates a full 65-question mock draw at exam weights.
