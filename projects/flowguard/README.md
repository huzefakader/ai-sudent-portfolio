# FlowGuard — Spreadsheet Workflow Automation Agent

FlowGuard is a Streamlit prototype for the fourth portfolio exercise: an agent that reads a spreadsheet, flags exceptions, and writes a status note.

## What it does

- Reads CSV and Excel workbooks
- Previews uploaded data and reports row/column/missing-cell counts
- Provides a polished dashboard with KPI cards, exception charts, quick-start rule presets, progress status, searchable/filterable records, and single-record inspection
- Lets the user configure exception rules: blank/not blank, equals/not equals, contains, greater than, less than, and duplicate values
- Flags rows matching one or more rules and explains why each row was flagged
- Exports the full checked dataset and exceptions-only CSV
- Produces a deterministic draft status note
- Optionally uses Google Gemini to turn flagged rows into a concise operational narrative
- Keeps a human review step; it does not send emails, edit external systems, or publish results

## Run locally (Windows PowerShell)

Open PowerShell in the `Workflow_Automation_Agent` project folder.

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## Configure Gemini (optional)

1. Copy `.env.example` to `.env`:

```powershell
Copy-Item .env.example .env
```

2. Open `.env`:

```powershell
notepad .env
```

3. Add your own key:

```text
GEMINI_API_KEY=your_actual_gemini_key_here
GEMINI_MODEL=gemini-2.5-flash
```

4. Save and restart Streamlit. Never share or commit `.env`. The `.gitignore` excludes it.

Gemini only receives the flagged rows (up to 60) and the configured rule descriptions. Review its note before using it. The deterministic rule engine, not Gemini, decides which rows are flagged.

## Sample data

`data/sample_operations.csv` is fictional sample data for demonstrating the workflow. Do not describe it as real operational data.

## Suggested demo

1. Load the sample spreadsheet.
2. Add a rule: `amount` → `Greater than` → `50000`.
3. Add a rule: `owner` → `Is blank`.
4. Add a rule: `record_id` → `Duplicate value`.
5. Run checks.
6. Inspect the flagged rows and reasons.
7. Download the exceptions CSV and status note.
8. Optionally generate the Gemini-enhanced note.

## Evaluation and limitations

The deterministic rules are explicit and repeatable. The tool does not automatically infer what counts as an exception; the user must configure appropriate rules for the dataset. It does not validate business policy, update the source file, notify owners, or take external actions. Check the rules and results before acting.
