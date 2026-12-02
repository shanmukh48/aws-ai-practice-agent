"""Check the AIF-C01 question bank and simulate a mock exam draw.

Run it from this folder:
    python3 validate_questions.py

It checks:
  1. All five JSON files load and the total is exactly 300 questions.
  2. Per-domain counts are 60 / 72 / 84 / 42 / 42.
  3. Every question has non-empty text, unique non-empty options, correct
     answer numbers inside the option range, exactly 1 correct answer for
     single-answer questions and exactly 2 for "Select TWO" questions, a
     non-empty explanation, and a why_wrong entry for every incorrect
     option (and none for a correct option).
  4. No two questions have the same question text (no duplicates).
  5. Every question has a non-empty "service" (topic) tag, and the main
     services meet their minimums: Bedrock at least 30, SageMaker at
     least 10.
  6. A simulated 65-question mock draw at exam weights works
     (13 + 16 + 18 + 9 + 9 = 65, no repeated questions).
"""

import json
import random
from pathlib import Path

BASE_DIR = Path(__file__).parent
QUESTIONS_DIR = BASE_DIR / "questions"

EXPECTED_COUNTS = {1: 60, 2: 72, 3: 84, 4: 42, 5: 42}
EXPECTED_MULTI = {1: 9, 2: 11, 3: 13, 4: 6, 5: 6}   # "Select TWO" questions
MOCK_DRAW = {1: 13, 2: 16, 3: 18, 4: 9, 5: 9}
# Minimum questions per service/topic, so a "Practice by Topic" quiz is
# always possible for the main topics.
SERVICE_MINIMUMS = {"Bedrock": 30, "SageMaker": 10}


def main():
    errors = []
    all_questions = []
    seen_text = set()
    service_counts = {}

    files = sorted(QUESTIONS_DIR.glob("*.json"))
    assert len(files) == 5, f"Expected 5 question files, found {len(files)}"

    for path in files:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        domain = data["domain"]
        questions = data["questions"]
        multi = 0

        for q in questions:
            qid = q.get("id", "?")

            # 1. Text must be present.
            if not q.get("question", "").strip():
                errors.append(f"{qid}: empty question text")
            if not q.get("explanation", "").strip():
                errors.append(f"{qid}: empty explanation")

            # 2. Options must be non-empty and unique.
            options = q.get("options", [])
            if len(options) not in (4, 5):
                errors.append(f"{qid}: {len(options)} options (want 4 or 5)")
            if len(set(options)) != len(options):
                errors.append(f"{qid}: duplicate options")
            if any(not str(o).strip() for o in options):
                errors.append(f"{qid}: empty option")

            # 3. Correct answers must be valid option numbers.
            correct = q.get("correct", [])
            if any(not isinstance(c, int) or c < 0 or c >= len(options)
                   for c in correct):
                errors.append(f"{qid}: correct answer out of range: {correct}")
            if len(options) == 4 and len(correct) != 1:
                errors.append(f"{qid}: 4 options but {len(correct)} correct")
            if len(options) == 5 and len(correct) != 2:
                errors.append(f"{qid}: 5 options but {len(correct)} correct")
            if len(options) == 5:
                multi += 1
                if "Select TWO" not in q.get("question", ""):
                    errors.append(f"{qid}: multi-response but no 'Select TWO'")

            # 4. why_wrong must cover every incorrect option, and no correct one.
            why_wrong = q.get("why_wrong", {})
            wrong_keys = {str(i) for i in range(len(options))} - {str(c) for c in correct}
            if set(why_wrong.keys()) != wrong_keys:
                errors.append(f"{qid}: why_wrong keys {sorted(why_wrong)} "
                              f"do not match wrong options {sorted(wrong_keys)}")
            if any(not str(v).strip() for v in why_wrong.values()):
                errors.append(f"{qid}: empty why_wrong entry")

            # 5. No duplicated question text anywhere in the bank.
            text = q.get("question", "").strip().lower()
            if text in seen_text:
                errors.append(f"{qid}: duplicated question text")
            seen_text.add(text)

            # 6. Every question must name its main service/topic.
            service = q.get("service", "")
            if not str(service).strip():
                errors.append(f"{qid}: missing service tag")
            else:
                service_counts[service] = service_counts.get(service, 0) + 1

            all_questions.append(q)

        # Per-domain counts for this file.
        if len(questions) != EXPECTED_COUNTS[domain]:
            errors.append(f"Domain {domain}: {len(questions)} questions, "
                          f"expected {EXPECTED_COUNTS[domain]}")
        if multi != EXPECTED_MULTI[domain]:
            errors.append(f"Domain {domain}: {multi} multi-response, "
                          f"expected {EXPECTED_MULTI[domain]}")
        print(f"Domain {domain}: {len(questions)} questions, "
              f"{multi} multi-response — file {path.name}")

    total = len(all_questions)
    print(f"Total: {total} questions")
    if total != 300:
        errors.append(f"Total is {total}, expected 300")

    # 7. Per-service minimums for the main topics.
    print("Questions per service/topic:")
    for service, count in sorted(service_counts.items()):
        print(f"  {service}: {count}")
    for service, minimum in SERVICE_MINIMUMS.items():
        have = service_counts.get(service, 0)
        if have < minimum:
            errors.append(f"Service {service}: {have} questions, "
                          f"need at least {minimum}")

    # 8. Simulate a full 65-question mock draw at exam weights.
    grouped = {d: [q for q in all_questions if q["domain"] == d]
               for d in (1, 2, 3, 4, 5)}
    picked = []
    for domain, count in MOCK_DRAW.items():
        picked.extend(random.sample(grouped[domain], count))
    random.shuffle(picked)
    assert len(picked) == 65, f"Mock draw gave {len(picked)} questions"
    assert len({q["id"] for q in picked}) == 65, "Mock draw has repeats"
    print("Mock draw: 65 questions (13 + 16 + 18 + 9 + 9), no repeats — OK")

    if errors:
        print(f"\nFAILED with {len(errors)} problem(s):")
        for e in errors[:50]:
            print("  -", e)
        raise SystemExit(1)

    print("\nAll checks passed: 300 questions, counts 60/72/84/42/42, "
          "all fields valid, service minimums met, no duplicates.")


if __name__ == "__main__":
    main()
