# 🍀 ResumeFit

ResumeFit helps you tailor an existing resume to a job description. It shows where your experience meets the listed requirements, highlights gaps, and applies Claude-assisted bullet rewrites to an editable copy of your full resume.

**[Open the hosted app](https://fiona-resume-fit.streamlit.app/)** (private). The owner and invited viewers can open it after signing in. Anyone else who follows the link will see a Streamlit access page. To try the project without a hosting invitation, use the [local setup](#run-locally) if you have a copy of the source code.

## Try the sample

1. Paste the [sample resume](examples/sample_resume.txt) and [sample job description](examples/sample_job_description.txt) into ResumeFit.
2. Click **Analyze match** to see 77% keyword coverage, with 5 of 6 required and 1 of 2 preferred requirements matched.
3. With a Claude API key configured, select bullets and click **Rewrite selected bullets with Claude**. Suggestions with warnings start unchecked. Open **Compare rewrites with the originals** to change which suggestions go into the draft.
4. Review and edit the full CV in the app, then click **Prepare Word download** and **Download tailored CV (.docx)**.

For DOCX uploads, review the paginated **Document preview**, select a paragraph, and click **Apply edit** to update the preview. **Download tailored CV (.docx)** saves the current draft using the uploaded template.

## Why this project exists

Tailoring a resume is useful, but common keyword tools have two problems: their scores are opaque, and generative tools may turn a job requirement into a skill the candidate never had. ResumeFit separates the workflow into three reviewable steps:

1. extract required and preferred skills from the job description;
2. show matched and missing evidence with a transparent score;
3. rewrite only user-selected source bullets and flag obvious new claims.

ResumeFit does **not** claim to reproduce an employer's applicant tracking system or predict whether a candidate will be interviewed.

## Features

- responsive iOS-inspired glass interface with an accessible light palette
- PDF, DOCX, and plain-text resume parsing
- editable, alias-aware skill taxonomy
- separate required and preferred skill coverage
- simple alternative requirements such as `Power BI or Tableau` count as one unit
- explainable weighted match score
- ranking of the most relevant existing resume bullets
- optional Claude-assisted bullet rewriting
- checks for newly introduced numbers and known skills
- paginated DOCX preview, paragraph editing, and template-preserving export
- unit tests for matching and truthfulness checks

## Run locally

Python 3.9 or newer is required.

Install [LibreOffice](https://www.libreoffice.org/download/download-libreoffice/) and Poppler (`brew install poppler` on macOS) for the local Word-page preview. ResumeFit looks for `soffice` on your path or in the standard macOS application folder.

On macOS, double-click `run_resume_fit.command`. The first launch creates a private environment and installs the dependencies. If macOS blocks it, right-click the file, choose **Open**, and confirm once.

Or run it manually:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address=localhost
```

Keyword matching works locally without an API key. For Claude rewriting, paste an Anthropic API key into the sidebar. Click **Save key on this device** to reuse it when you reopen the app. The key is stored as plain text in a user-only file outside the repository. On macOS, the file is `~/Library/Application Support/ResumeFit/anthropic_api_key`. Use **Forget saved key** to remove it. Saving and automatic loading are available when the app is bound to localhost. The `ANTHROPIC_API_KEY` environment variable takes precedence when set.

The default rewrite model is `claude-sonnet-5` and can be changed in `resumefit/ai.py`.

## Deploy to Streamlit Community Cloud

Deploy `app.py` from the repository's `main` branch. Keep the app private for personal use. Add `ANTHROPIC_API_KEY` as a top-level entry in the app's Secrets settings to enable rewriting without entering a key each session. The API key sidebar stays hidden when a key is configured and returns if Claude rejects that key. Update the saved value in Secrets when you replace it. A key saved on your Mac is only available to the local app.

## Run tests

```bash
python -m pip install -e ".[dev]"
pytest -q
```

## Scoring

When both categories exist, required-skill coverage contributes 80% and preferred-skill coverage contributes 20%:

```text
score = 80 × required matches / required skills
      + 20 × preferred matches / preferred skills
```

If the job description has only one category, that category receives the full weight. This score is intentionally simple and inspectable.

## Privacy and limitations

- Uploaded files are processed inside the running Streamlit session.
- Resume and job-description text are sent to Anthropic only after the user explicitly clicks the Claude rewrite button.
- Word edits keep the uploaded template. The preview uses LibreOffice, and pagination can change with text length or font availability. PDF and text drafts use a standard Word layout.
- Skill extraction is taxonomy-based and can miss unfamiliar terminology.
- The rewrite validator catches obvious new numbers and known technical skills, not every possible factual change.
- Every generated sentence must be reviewed by the candidate.

## Project structure

```text
app.py                  Streamlit interface
resumefit/analyzer.py   skill extraction, classification, and scoring
resumefit/parser.py     PDF, DOCX, and TXT parsing
resumefit/ai.py         Claude integration and rewrite validation
resumefit/exporter.py   full-resume draft and Word export
tests/                  unit tests
examples/               safe sample inputs
```

## Next steps

- evaluate extraction against a labeled set of job descriptions;
- allow users to edit the skill taxonomy in the interface;
- add semantic matching for related skills while keeping explanations visible;
- compare original and tailored versions with a structured diff.

