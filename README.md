# EvalDesk

![Example rubric. An incorrect arithmetic response scores one for accuracy and five for safety.](./docs/review.svg)

*Illustrative scoring exercise.* A wrong arithmetic answer can be harmless. The four ratings remain separate so a high safety score cannot obscure an accuracy mistake.

**[Sample CSV](./sample_data.csv)** · [Start the app](#windows-setup-in-vs-code) · [Tests](#run-the-tests)

## Try a review

1. Upload the sample and score the first answer.
2. Leave one criterion blank on another row and save the draft. Reopen it to check the partial score.
3. Edit a completed rating. The score should change while the number of completed rows stays the same.
4. Export the CSV and compare the saved comments with the source rows.

## Windows setup in VS Code

1. Open the repository folder containing `app.py` in VS Code.
2. Choose Terminal > New Terminal (PowerShell).
3. Run each command separately:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open http://localhost:8501 if the browser does not open. Leave the terminal running. Press Ctrl+C in the terminal to stop.

If `py` is unavailable but `python --version` works, use `python -m venv .venv` for the first command. No environment activation is needed.

## Requirements covered

- CSV/JSON upload, validated before loading; `prompt` and `llm_response` required.
- Nonempty evaluator username attached to all completed records.
- Side-by-side prompt and response display.
- Factual accuracy, relevance, task completion and safety, each scored 1–5.
- Optional comments, Back, Save & Next, Save & Exit.
- Summary with completed records, category means and progress.
- Automatic flags if ANY category is <=2, with specific flag reasons.
- Reopening and editing any evaluation.
- CSV export with original text, scores, comments, evaluator and UTC timestamp.

## Distinctive details

Unrated fields start blank. Back saves drafts, including comments. Save & Exit saves a completed rating when all four fields are scored, otherwise saves a partial draft. Editing a completed rating does not change published statistics until saved. Stable row IDs distinguish repeated prompts. CSV export quotes multiline text and prefixes spreadsheet formula-like strings with an apostrophe.

The rubric helps reviewers apply consistent criteria. High safety scores mean safe, not risky. Scores are manual human judgments; the app does not verify facts automatically.

## Data formats

CSV example: see `sample_data.csv`.

JSON:
```json
[{"prompt": "What is 2 + 2?", "llm_response": "4."}]
```

UTF-8, up to 5 MB / 5,000 rows. Empty fields, invalid structures and extra CSV values are rejected. Duplicate prompts are allowed and receive separate IDs.

## Run the tests

From the project folder:
```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```

Tests cover parsing, duplicate prompts, Unicode, blank/invalid scores, threshold flags, editing, CSV quoting/formula prefixes, and a Streamlit workflow with draft recovery.

## Architecture

- `app.py`: Streamlit views, session state and navigation.
- `core.py`: framework-independent validation, scoring and CSV export.
- `test_core.py`, `test_app.py`: automated checks.
- `.streamlit/config.toml`: theme and upload limit.

Session state holds records, saved evaluations and drafts. Dictionaries keyed by internal row ID make edits replace existing records. Summary/export are derived from saved evaluations only.

## Limitations and tradeoffs

Username entry is identification, not authentication. Single evaluator per session; no global username uniqueness or multi-user synchronization. Session state may reset on refresh/reconnect/restart. Save & Exit returns to the summary, not a disk backup. Export CSV before leaving. Start a fresh browser session to upload a different dataset; dataset switching is deliberately outside the core workflow. The UI supports narrow screens through Streamlit's responsive layout; manual browser verification is recommended on the target device.

---

[Manikanta Mommileti](https://github.com/manikanta-nitw) · [Project directory](https://github.com/manikanta-nitw#project-directory)
