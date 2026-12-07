from pathlib import Path
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

PROJECT_DIR = Path(__file__).parent
# Support both the packaged root-level FAQ and the conventional data/ location.
_candidates = [
    PROJECT_DIR / "data" / "department_faq.txt",
    PROJECT_DIR / "department_faq.txt",
]
DATA_FILE = next((p for p in _candidates if p.exists()), _candidates[0])
REFUSAL_THRESHOLD = 0.20


def load_passages():
    """Load FAQ entries separated by a line containing ---."""
    if not DATA_FILE.exists():
        return []
    raw_text = DATA_FILE.read_text(encoding="utf-8")
    return [part.strip() for part in re.split(r"(?m)^\\s*---\\s*$", raw_text) if part.strip()]


def find_answer(question, passages):
    if not question.strip() or not passages:
        return {"found": False}

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(passages + [question])
    scores = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
    best_index = int(scores.argmax())
    best_score = float(scores[best_index])
    best_passage = passages[best_index]

    if best_score < REFUSAL_THRESHOLD:
        return {"found": False, "score": best_score}

    answer = best_passage
    for line in best_passage.splitlines():
        if line.lower().startswith("answer:"):
            answer = line.split(":", 1)[1].strip()
            break

    source = "Department FAQ demo document"
    for line in best_passage.splitlines():
        if line.lower().startswith("source:"):
            source = line.split(":", 1)[1].strip()
            break

    return {"found": True, "answer": answer, "passage": best_passage,
            "source": source, "score": best_score}
