# Project Synapse v2.0

Project Synapse combines an adaptive learning management system (LMS) with a separate environment for studying how learning analytics behave under controlled assumptions. Both applications use the same curriculum and run locally. You can run either application on its own.

| Application | What you can do | Local address |
| --- | --- | --- |
| Research Studio (Streamlit) | Generate synthetic cohorts, compare groups, inspect predictions and export results | [Open Research Studio](http://127.0.0.1:8501) |
| LMS (FastAPI) | Enrol in a course, complete quizzes, receive recommendations and review teaching materials | [Open the LMS](http://127.0.0.1:8000) |

**Research scope.** The simulator assigns the adaptive group an expected eight-percentage-point advantage in learning gain. The resulting differences illustrate how the analysis handles a known effect. They cannot establish whether learners benefit from the intervention in practice.

## Quick start

Use Python 3.11 or 3.12. Clone the repository or extract the release archive, then open a terminal in the directory containing `requirements.txt` and `app.py`. Use fictional accounts and keep both services on the local machine.

### 1. Install dependencies

**Windows PowerShell**

```powershell
py -3.11 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
```

For Python 3.12, replace `-3.11` with `-3.12`. If PowerShell blocks activation, skip that step and replace `python` in subsequent commands with `.\\.venv\\Scripts\\python.exe`.

**Linux or macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Start Research Studio

```sh
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Open [Research Studio](http://127.0.0.1:8501). You can explore the synthetic benchmark without creating an LMS account or installing Ollama.

### 3. Start the LMS

To run both applications together, open a second terminal in the project directory and activate the same virtual environment. Create the first administrator interactively on initial setup only.

```sh
python scripts/create_admin.py
```

Start the LMS and sign in at [the LMS home page](http://127.0.0.1:8000).

```sh
python -m uvicorn lms.main:app --host 127.0.0.1 --port 8000
```

Press Ctrl+C in the relevant terminal to stop a service.

**Windows shortcut.** If included in your release, `run_windows.bat` offers a menu for Research Studio (1), the LMS (2) and administrator setup (3).

## Explore the LMS

The demonstration covers two 12-week courses, Python and Business Information Systems. Each contains 12 modules, 600 multiple-choice questions and 108 practical exercises. The 1,200 questions have undergone structural checks. Educators should review their content and difficulty before using them for assessment.

1. **Administrator.** Sign in and assign the educator role to a demonstration account.
2. **Educator.** Review lessons and quiz items in the Educator Centre, add resources and review pending drafts. To restrict quizzes to approved items, approve at least ten questions per module before starting the LMS with `SYNAPSE_REQUIRE_APPROVAL=1`.
3. **Learner.** Register a separate account, enrol in a course, select an explanation format and take a ten-question quiz. Review the feedback and the suggested next module. A local completion record is available once all 12 module scores reach at least 70%.

### How recommendations work

The LMS uses the highest completed quiz score for each module as a proficiency estimate. It identifies the first module below the proficiency threshold and uses declared preferences to guide how supplementary material is presented. Learners retain access to the shared curriculum. A module score alone cannot identify which individual concepts a learner has mastered.

### Optional local generation

The LMS can use templates without a language model. For local generation, install [Ollama](https://ollama.com/), start its local service and download the model configured for your LMS. For example, if the configured model is Gemma 3 1B, run the following command.

```sh
ollama pull gemma3:1b
```

The model drafts explanations and exercises from supplied course notes without fine-tuning. Prompts use module context and proficiency information and exclude direct learner identifiers and raw marks. The pipeline checks citations and asks the same model to review the draft. That review can repeat errors from the first response. An educator must check the sources and approve the draft before learners can see it.

## Reproduce the synthetic benchmark

1. Open the experiment designer and select the baseline cohort of 480 synthetic learners. Each course has 120 adaptive and 120 conventional records.
2. Record the software version, random seed, cohort size and generator settings. Keep these fixed when comparing runs.
3. Inspect the group counts and data checks. Compare mean gains by course and group in the KPI dashboard. Calculate contrasts from unrounded means to avoid rounding discrepancies.
4. Inspect the Random Forest results on the synthetic holdout set. The predictor runs separately from the LMS recommendation rules.
5. Examine the internal Consistency Factor and export the cohort, tables and figures. Label exported results as synthetic.

### Automated checks and exports

Run these commands from the project directory with the virtual environment active. Save any previous exports you want to keep before rebuilding them.

```sh
python -m pytest tests_v2 -q
python scripts/build_outputs.py
python scripts/build_dashboard_html.py
```

The first command runs software checks covering the question bank, cohort balance, KPI calculations, Consistency Factor bounds, account permissions, grading and content approval. These checks cannot establish the factual accuracy of live model responses or the educational value of the recommendations.

The remaining commands generate research outputs and an offline HTML dashboard. Look in `research_outputs/` for exported files. If an import fails, check that `python -m pip --version` points to the project environment and reinstall the dependencies from `requirements.txt`.

### Key performance indicators (KPIs)

| ID | Operational KPI | Unit |
|---|---|---|
| K01 | Mean learning gain (post − pre) | percentage points |
| K02 | Mean post-test achievement | percent |
| K03 | Mean baseline pre-test | percent |
| K04 | Mean delayed knowledge retention | percent |
| K05 | Mean module completion | percent |
| K06 | Mean quiz accuracy | percent |
| K07 | Recorded activity frequency | event count |
| K08 | Recorded study time | minutes |
| K09 | Days with learning activity | days |
| K10 | Learner satisfaction | 1–5 scale |
| K11 | Proportion marked dropout | percent (lower better) |
| K12 | Recommendation clicks / impressions | percent (adaptive only; undefined for controls) |
| K13 | Mean learning gain per study hour | points/hour |
| K14 | Percentage with synthetic risk score ≥60 | percent (lower better) |
| K15 | Sum of 12 weekly event counts | event count |

See `research_core.py` for calculation rules. K12 is undefined for the conventional group because that group receives no recommendation impressions. Activity counts and study time alone cannot establish meaningful participation.

### Consistency Factor (CF)

The CF measures agreement between two datasets on selected statistical properties. Each component is expressed on a scale from 0 to 1.

```text
CF = 100 × (0.40 × marginal similarity
          + 0.35 × pairwise similarity
          + 0.25 × subgroup-pattern similarity)
```

- **Marginal similarity** uses one minus the Kolmogorov–Smirnov distance for numerical variables and one minus the total variation distance for categorical variables.
- **Pairwise similarity** averages `1 − |r₁ − r₂| / 2` across numerical variable pairs, where r₁ and r₂ are the Pearson correlations in the two datasets.
- **Subgroup-pattern similarity** compares the adaptive–conventional difference in mean gain within each course using a 25-percentage-point normaliser.

The weights and normaliser are project-specific choices. Interpret the composite only when all three components are defined. Check for missing values and constant variables before interpreting correlations.

The default comparison uses two simulations from the same generator. A high internal CF can coexist with poor agreement with real learners. External validation requires an independent reference dataset. Predictive utility, subgroup fairness and disclosure risk require separate evaluation.

## Project files

| Path | Purpose |
| --- | --- |
| `app.py` | Research Studio entry point |
| `course_bank.py`, `curriculum.py` | Course materials and question bank |
| `research_core.py` | Simulation, KPIs and CF calculations |
| `engines.py` | Prediction and content utilities |
| `lms/main.py` | FastAPI application |
| `lms/storage.py` | LMS records, grades and approvals |
| `lms/personalisation.py` | Templates and optional Ollama integration |
| `lms/templates/`, `lms/static/` | Web interface and styles |
| `tests_v2/` | Automated tests |
| `scripts/` | Administrator setup and export utilities |
| `docs/WORKFLOW_GUIDE.html` | Offline walkthrough |
| `docs/RESEARCH_METHODS.md` | Research methods and indicator definitions |

## Privacy and deployment

This release is a local research prototype. Keep both applications bound to `127.0.0.1`. Use synthetic records for demonstrations and keep credentials, session secrets, local databases and identifiable records out of public archives.

Before an institutional pilot, review access controls, HTTPS, session management, backups, monitoring, accessibility and educator workload. Arrange appropriate ethical review and consent procedures before collecting learner data. The demonstration quizzes have not been validated for high-stakes assessment.

## Citing the software

When reporting results, cite the exact software version used. For a Zenodo release, use the authors, release date, version and version-specific DOI from the record. For an unarchived GitHub revision, include the repository URL and commit identifier. Report the simulation seed and settings alongside the citation.
