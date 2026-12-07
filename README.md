# AI Student Portfolio

Four independent projects, kept in the requested KJSIT session order:

1. Campus FAQ Agent — grounding, retrieval and refusal behaviour.
2. Review Summariser — prompt design, evaluation and human-in-the-loop.
3. Research Brief Generator — source discipline and fact-checking.
4. Workflow Automation — tool use, structured output and error handling.

## View the portfolio
Open `index.html` in a browser, or run the Streamlit portfolio launcher:

```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

## Run an individual project
Open its folder under `projects/`, then follow `PORTFOLIO_README.md`. Each app has its own dependencies and remains independently runnable.

## Four strong-portfolio requirements
- A short write-up per project: problem, approach, failures, measurement.
- Evidence of checking: 20 test cases per project; evaluation CSVs are pending templates, not claimed results.
- Responsible use: no personal data in prompts, sources cited, human approval before publishing.
- Clear communication: two-minute demo outline per project; record actual screen demonstrations.

## Important limitations
The Campus FAQ ZIP included a Windows `.venv` directory; it has been excluded. The source code and project files were retained. The FAQ data is demo content and must be replaced with approved department material before presenting as official KJSIT information. ReviewMate's included sample reviews and SourceBrief's sample evidence should be described accurately; do not claim they are real public datasets unless independently sourced and documented.

## API keys
Copy each project's `.env.example` to `.env` locally where required. Never commit `.env` or share API keys.
