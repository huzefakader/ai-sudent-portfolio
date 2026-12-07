# SourceBrief — Research Brief Generator

A Streamlit research assistant for assembling a concise, one-page market brief in which every key finding and numerical figure is connected to a named source URL and supporting excerpt.

## Features
- Evidence register with claim, figure (including unit and year), source title, direct URL, supporting excerpt, and source-checked flag.
- Validation checks for missing citations, excerpts, and source review.
- Generates a concise Markdown brief with inline source links and evidence notes.
- Exports the brief and evidence register.
- Includes illustrative sample evidence to demonstrate the workflow.

## Run on Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Workflow
1. Research the topic using credible, relevant sources (official statistics, regulators, company filings, reputable industry reports, and peer-reviewed research).
2. Enter one claim or finding per row.
3. For each numerical figure, include its unit, geography, and year/period.
4. Paste the direct source URL and a short supporting excerpt.
5. Open each source, verify that it supports the claim, and tick "Source checked?".
6. Click "Build one-page brief", review the output, and export.

## Important limitations
This app is an evidence organizer and brief formatter, not an autonomous web research or fact-checking system. It does not fetch or independently validate web pages. A checked box is a user attestation, not proof of accuracy. Sample rows are fictional examples for demonstration and must be replaced with real, properly cited research before submission.

## Good research practice
- Prefer primary sources and recent sources appropriate to the question.
- Record the source publication date and the period covered by each statistic in the excerpt or claim.
- Check definitions, units, geography, sample sizes, and denominators before comparing figures.
- Do not invent or extrapolate numbers. Label estimates and forecasts clearly.
- Separate source-backed findings from your own interpretation.
- Cite every figure and retain a copy of the source details.


## Gemini AI integration

The app includes an optional Gemini-powered analysis tab. It sends the topic, research question, claims, figures, source titles, URLs, and excerpts entered in the evidence register to Gemini. The prompt instructs Gemini to use only supplied evidence and attach evidence-number citations. You must still verify each citation and claim manually.

### Configure your Gemini API key (Windows PowerShell)

1. In the project folder, create a file named `.env` (copy `.env.example` and rename the copy to `.env`).
2. Open `.env` in Notepad and replace the placeholder with your Gemini API key:

```text
GEMINI_API_KEY=your_actual_key_here
GEMINI_MODEL=gemini-2.5-flash
```

3. Save the file. Do not share the key or upload `.env` to GitHub. `.env` is excluded by `.gitignore`.
4. Install updated packages:

```powershell
python -m pip install -r requirements.txt
```

5. Restart Streamlit:

```powershell
python -m streamlit run app.py
```

Open the **Gemini AI analysis** tab and select **Generate AI market analysis**.

If you already committed a `.env` file containing a key, revoke that key in Google AI Studio and create a new one.
