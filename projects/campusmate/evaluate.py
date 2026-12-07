from retriever import load_passages, find_answer

# Small, transparent test set. Replace/add questions based on your real department document.
tests = [
    ("Where can I find the academic calendar?", True),
    ("Who should I contact for a timetable question?", True),
    ("Where are department notices displayed?", True),
    ("How do I ask about a project guide?", True),
    ("What is the process for correcting attendance?", True),
    ("What is the principal's personal mobile number?", False),
]

passages = load_passages()
passed = 0

for question, expected_to_answer in tests:
    result = find_answer(question, passages)
    actual_to_answer = result["found"]
    ok = actual_to_answer == expected_to_answer
    passed += int(ok)
    print(f"{'PASS' if ok else 'FAIL'} | {question}")
    if actual_to_answer:
        print(f"  Retrieved: {result['answer']}")

print(f"\nEvaluation: {passed}/{len(tests)} tests passed")
