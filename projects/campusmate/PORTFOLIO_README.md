# Campus FAQ Agent

A document-grounded student help assistant. It retrieves relevant department FAQ passages and refuses to guess when evidence is insufficient.

## Run locally

From this folder:

```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

If this project uses Gemini, copy `.env.example` to `.env` and add your own API key locally. **Never commit `.env` or share the key.**

## What this project demonstrates

Grounding · Retrieval · Refusal behaviour

## Responsible-use note

Review outputs before relying on or publishing them. Use non-personal test data and verify important claims against approved source material.
