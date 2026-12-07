# Campus FAQ Agent

A small retrieval-based assistant that answers questions using only a supplied department FAQ text file. If the similarity score is below a threshold, it responds: **“I don't know based on the provided department documents.”**

## Important
The included `data/department_faq.txt` contains **demo content only**. It is not official KJSIT policy. Replace it with approved department documents before presenting this as a campus FAQ system.

## Features
- Searches a fixed, defined knowledge base using TF-IDF similarity.
- Returns an answer and source passage.
- Refuses low-confidence questions instead of inventing an answer.
- Includes a small evaluation test set.
- No paid API key required.

## Run locally
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Test
In a second terminal (with the virtual environment activated):
```bash
python evaluate.py
```

## Update the knowledge base
Edit `data/department_faq.txt`. Separate each FAQ entry with a line containing three hyphens (`---`). Keep each answer supported by an official document and update the `Source:` line to the real document name/page/URL.

## Limitations
This is a simple retrieval prototype, not a generative AI chatbot. It returns the closest matching stored answer and uses a similarity threshold for refusal. Test it with real student questions and review false matches before deployment.

## Responsible use
Do not place personal student information in the knowledge base or prompts. Human staff should verify important or time-sensitive information.
