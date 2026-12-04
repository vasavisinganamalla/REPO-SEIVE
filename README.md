# SBOM Sentinel

**Know what to fix first.**

SBOM Sentinel turns a software bill of materials (SBOM) into an investigation queue. It matches installed npm and PyPI package versions against published security advisories, shows how each affected dependency enters your application, and explains which findings deserve review first. The CLI, dashboard, database, and optional model run locally with free, open-source tools.

[Quick start](#quick-start) · [Dashboard scores](#dashboard-scores) · [How it works](#how-it-works) · [Verified SBOM comparison](#verified-sbom-comparison) · [Check detection quality](#check-detection-quality) · [Model research](#feature-engineering-and-model-research)

## Quick start

Follow these steps to install SBOM Sentinel, start it from VS Code, and run your first scan. The setup applies to macOS, Windows, and Linux.

### Step 1 · Install the tools

Install [Git](https://git-scm.com/downloads), [Python 3.12](https://www.python.org/downloads/), [Node.js 24](https://nodejs.org/), and [Visual Studio Code](https://code.visualstudio.com/). Node.js includes npm. Open VS Code, then choose **Terminal → New Terminal**. Paste one command at a time and press Enter. Wait for the prompt to return before pasting the next command.

Check your installation:

```sh
git --version
python --version
node --version
npm --version
```

If `python` is unavailable, try `python3 --version` on macOS or Linux, or `py -3 --version` on Windows. If Git or Node is missing, install it and fully reopen VS Code so the terminal sees it.

### Step 2 · Download the repository and open its folder

```sh
git clone https://github.com/vasavisinganamalla/REPO-SEIVE.git
cd REPO-SEIVE
```

In VS Code, choose **File → Open Folder** and select the downloaded **REPO-SEIVE** folder. The Explorer should show `README.md`, `requirements.txt`, and the `frontend` folder. Open a new terminal in that workspace. If prompted about Workspace Trust, review the repository before enabling its tasks.

Open **Extensions** in the left sidebar, search for `@recommended`, and install the Microsoft extensions listed below. VS Code provides TypeScript editor support out of the box. The same extension IDs and installation requirements are listed in [requirements.txt](requirements.txt).

| Extension                             | What it does                                      |
| ------------------------------------- | ------------------------------------------------- |
| Python (`ms-python.python`)           | Lets you choose the project's Python environment. |
| Pylance (`ms-python.vscode-pylance`)  | Provides Python autocomplete and type hints.      |
| Python Debugger (`ms-python.debugpy`) | Enables the optional Run and Debug profiles.      |

If the `code` command is available in your terminal, you can install all three with:

```sh
code --install-extension ms-python.python
code --install-extension ms-python.vscode-pylance
code --install-extension ms-python.debugpy
```

### Step 3 · Install the project

A virtual environment keeps this project's Python packages in one folder.

**macOS or Linux**

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, replace `python` with `.\.venv\Scripts\python.exe` for each Python command below.

In VS Code, open the Command Palette with **Cmd+Shift+P** on macOS or **Ctrl+Shift+P** on Windows or Linux. Run **Python: Select Interpreter**, then choose the interpreter inside `.venv`. Open a new terminal if your current terminal still points to another environment.

Install pnpm once, then install the dashboard's dependencies:

```sh
npm install --global pnpm@11
pnpm --version
cd frontend
pnpm install --frozen-lockfile
cd ..
```

### Step 4 · Download vulnerability data

In the project terminal, run:

```sh
python -m sbom_sentinel sync-data
```

You can start the dashboard before syncing. Advisory findings require a local snapshot for the package ecosystem being scanned. Allow several hundred megabytes of downloads on the first run. The data stays in `data/cache/` for future offline scans. If a feed fails, rerun the command when connected. Successfully downloaded feeds remain available.

You can also run **Tasks: Run Task → SBOM: Refresh advisory data** in VS Code.

### Step 5 · Start the complete app from VS Code

1. Open the Command Palette with **Cmd+Shift+P** on macOS or **Ctrl+Shift+P** on Windows or Linux.
2. Type **Tasks: Run Task** and press Enter.
3. Choose **SBOM: Start all services**. VS Code starts **SBOM: API**, **SBOM: Scan worker**, and **SBOM: Dashboard** in separate integrated terminals. Leave them running.
4. Open the [local dashboard](http://127.0.0.1:5173). You can check the [API health endpoint](http://127.0.0.1:8000/api/v1/health) for `{"status":"ok"}`.

If a task reports that a port is already in use, stop the older local server using that port, then start the task again. If VS Code cannot find `pnpm`, fully reopen it after installing pnpm and check `pnpm --version` in a new integrated terminal. If a scan stays queued, check the **SBOM: Scan worker** terminal and use **Tasks: Run Task → SBOM: Scan worker** if the worker stopped.

If Python reports `No module named sbom_sentinel`, select the `.venv` interpreter and repeat Step 3. On macOS, if Vite reports a Rollup code-signature or Team ID error, run `node -p "process.execPath"` in VS Code and check that it points to your standalone Node.js install. Reopen VS Code after correcting your terminal's PATH.

<details>
<summary>Start the services manually in three VS Code terminals</summary>

Activate `.venv` in the API and worker terminals using Step 3. Start each terminal in the SBOM repository root.

Keep all three terminals open. In each new terminal, start in the **REPO-SEIVE** folder. Activate your virtual environment again in the first two terminals using the activation command from Step 3.

**Terminal 1 · API**

```sh
python -m uvicorn sbom_sentinel.api.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 · Scan worker**

```sh
python -m sbom_sentinel worker
```

**Terminal 3 · Dashboard**

```sh
cd frontend
pnpm dev
```

If ports 8000 or 5173 are occupied, start the API with `--port 8012` and use `pnpm dev --port 5175 --strictPort` for the dashboard. On macOS or Linux, run `export SENTINEL_API_URL=http://127.0.0.1:8012` in the dashboard terminal before starting Vite. In PowerShell, use `$env:SENTINEL_API_URL = 'http://127.0.0.1:8012'`. Open [port 5175](http://127.0.0.1:5175) for this example. The worker connects through the shared SQLite database.

</details>

To debug with breakpoints, stop the regular API or worker task first. Open **Run and Debug**, choose **SBOM: Debug API** or **SBOM: Debug scan worker**, and press **F5**. The other services can stay running.

### Step 6 · Choose a project file and scan

1. To try it immediately, use [the included sample](data/samples/cyclonedx-python-sbom.json). For your own project, ZIP its folder with its dependency files and leave out `node_modules`, `.venv`, build output and secrets. For a single project, you can upload its dependency file directly.
2. Click **New scan**. Use the single **Project upload** area beside it. Drop a folder, ZIP, or file there, or click to choose a ZIP or file. If folder drop is unavailable in your browser, ZIP the folder first. Click **Scan project**.
3. In **Investigation queue**, select a finding. Read the ranking explanation, open **Score breakdown**, and check **File locations in your project**.
4. Open **Reports** to download JSON, CSV, HTML, or OpenVEX. Save a **Human review** first if you need reviewed labels.
5. To stop, press **Ctrl+C** in each of the three service terminals. Next time, start again at Step 5. Refresh the data from Step 4 when you want newer advisories.

To remove an old upload, open **Projects**, open the row’s **Actions** menu to reveal **Delete**, then click it and confirm. You can also swipe or drag the row left. With a keyboard, focus the project and press **Left Arrow** to reveal Delete or **Escape** to close it. Deletion permanently removes that project’s saved uploads, scans, findings, and reviews from Sentinel. Your original files remain on your computer.

| Upload                     | What Sentinel reads                                    | Location shown                                        |
| -------------------------- | ------------------------------------------------------ | ----------------------------------------------------- |
| Project ZIP                | Supported dependency files inside the archive          | Full path inside the ZIP plus a line or entry pointer |
| npm `package-lock.json`    | Lockfile version 2 or 3 with resolved package versions | JSON Pointer to the installed package entry           |
| `pnpm-lock.yaml`           | pnpm lockfile version 9 with resolved package versions | File and line number in the lockfile                  |
| Python `requirements.txt`  | Unconditional exact pins such as `urllib3==1.24.1`     | File and line number                                  |
| CycloneDX or SPDX 2.x JSON | Existing SBOM components and relationships             | Location evidence when available                      |

Folders and ZIPs also get a static source scan for Python and JavaScript. It identifies a limited set of patterns, including dynamic evaluation, Python pickle deserialization, and shell-enabled subprocess calls. Each result includes its rule, explanation, and file, line, and column. These are candidates for review. The scanner reads supported files without executing the project and skips installed dependencies and build outputs. Check **Overview** for advisory coverage, source-file counts, and parse errors. Dependency advisory matching still needs resolved package versions.

Project ZIPs can be up to **100 MiB**. Each project archive can contain up to 1,000 supported source files totaling 20 MiB and 32 dependency manifests totaling 5 MiB. Direct folder uploads also have a 20 MiB combined upload limit. If your upload is bigger, leave out media, build output, installed packages, and the `.git` directory, then ZIP the project again.

## Verified SBOM comparison

The regular dashboard scan uses the dependency files you upload. The optional comparison is a separate command in the VS Code terminal. It compares the inventories from Syft and Trivy and uses a lockfile-derived inventory as evidence when you supply one.

1. Install [Syft](https://oss.anchore.com/docs/installation/) and [Trivy](https://www.trivy.dev/docs/latest/getting-started/installation/) using their official instructions. Reopen the VS Code terminal and check `syft version` and `trivy --version`.
2. Open a terminal in the SBOM Sentinel repository and activate its `.venv` as in Step 3 of the quick start.
3. Replace `/path/to/my-project` and the lockfile path with paths to your own project. If your project has a pnpm lockfile, use `pnpm-lock.yaml` instead of `package-lock.json`.

```sh
python -m sbom_sentinel project-inventory --file "/path/to/my-project/package-lock.json" > evidence.json
python -m sbom_sentinel compare-sboms --repository "/path/to/my-project" --evidence evidence.json > comparison.json
```

Open `comparison.json` in VS Code. A **confirmed** package appeared in a generator and in the supplied evidence. **Evidence only** means the supplied inventory lists a package that neither successful generator reported. **Generator agreement** means both tools reported it. **Needs review** means one tool reported it and the supplied evidence did not confirm it. If a tool fails, the report retains the other tool's inventory and marks the comparison partial.

If you already have generator output, use `compare-sboms --syft syft.json --trivy trivy.json --evidence evidence.json`. To rank findings for the lockfile-backed inventory, upload `evidence.json` in the dashboard or run `python -m sbom_sentinel analyze --offline --sbom evidence.json`.

## Check detection quality

After downloading advisory data, run **Tasks: Run Task → SBOM: Run advisory benchmark** in VS Code, or run:

```sh
python -m sbom_sentinel benchmark --manifest data/benchmarks/historical-dependencies.json
```

The sample benchmark checks three advisories on affected Python and npm releases and verifies the corresponding fixed versions. See the advisory records for [Requests](https://github.com/advisories/GHSA-x84v-xcm2-53pg), [urllib3](https://osv.dev/vulnerability/PYSEC-2019-133), and [lodash](https://github.com/advisories/GHSA-35jh-r3h4-6jhm). If a benchmark component has no snapshot coverage, the benchmark stops. An unexpected advisory is listed for review because the benchmark only checks a defined list of findings. A pass measures those cases and snapshot data.

## Run with Docker Compose

With Docker Engine and the Compose plugin installed, run these commands from the repository root. The included backend image installs core dependencies. Use the [local ML setup](#enable-xgboost-scores-locally) to run XGBoost.

```sh
docker compose up --build -d
docker compose exec api python -m sbom_sentinel sync-data
```

Open the [container dashboard](http://127.0.0.1:8080). API, worker, and frontend run as separate processes with one SQLite database and shared advisory storage. To change the host ports, copy `.env.example` to `.env` and set `SENTINEL_API_PORT` and `SENTINEL_WEB_PORT`. `docker compose down` stops the app and preserves its local volumes.

## How it works

```mermaid
flowchart LR
    UI["React dashboard"] -->|"Upload ZIP, folder, lockfile, or SBOM"| API["FastAPI"]
    API -->|"Normalize upload and queue scan"| DB[("SQLite · uploads, jobs, reports, reviews")]
    DB -->|"Claim queued scan"| Worker["Scan worker"]
    Worker --> Engine["Shared analysis · inventory, evidence, features, ranking"]
    Worker -->|"Save completed report"| DB
    API -->|"Read reports and save reviews"| DB
    API -->|"Serve results and exports"| UI
    API -->|"Synchronous scan endpoint"| Engine
    CLI["CLI · SBOM JSON or local Syft inventory"] --> Engine
    Engine -->|"Return scan results or features"| CLI
    CLI --> Output["JSON reports or unlabeled JSONL"]
    Snapshots["Local OSV, KEV, EPSS, and optional NVD snapshots"] --> Engine
    Health["Optional package health and source evidence"] --> Engine
```

- **Inventory.** CycloneDX and SPDX 2.x JSON are supported. A versioned package URL (PURL) identifies an npm or PyPI package for advisory matching.
- **Evidence.** OSV determines affected package versions. CISA KEV supplies known-exploitation evidence, FIRST EPSS supplies exploitation estimates, and optional NVD data fills missing CVSS values.
- **Application context.** Dependency depth and shortest paths come from the SBOM. Local Python and JavaScript imports can support potential reachability. Findings without sufficient code evidence retain an unknown reachability status.
- **Ranking.** Use the weighted baseline for day-to-day review, CVSS for a severity comparison, or maintenance rank sum to compare repository and registry maintenance signals. KEV-listed findings stay at the front of the queue. XGBoost is available for reviewed ranking experiments.
- **Outputs.** The dashboard saves scans and reviews in SQLite. The CLI writes JSON reports or unlabeled feature rows to standard output.

Compare **OSV snapshot coverage** with the component total when the scan has no dependency advisory findings. Packages without resolved versions or snapshots may lack coverage. Supported project uploads can also produce source findings from static checks.

## Tools and requirements

| Use                                    | Tools                                                                                                            |
| -------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Clone and contribute                   | Git and a GitHub account for opening pull requests                                                               |
| Run the CLI or API                     | Python 3.11+, pip, FastAPI, Uvicorn, and Python's built-in SQLite                                                |
| Run the dashboard                      | Node.js 24, pnpm 11, React, TypeScript, Vite, and Cytoscape.js                                                   |
| Parse SBOMs and build features         | NetworkX, Package URL, packaging, semver, cvss, ijson, Python AST, and Tree-sitter                               |
| Generate an SBOM from a local checkout | Optional Syft executable on `PATH`. Git history is used separately for health snapshots.                         |
| Run tests                              | pytest and HTTPX via the Python `dev` extra                                                                      |
| Train or evaluate a model              | Optional Python `ml` extra with XGBoost, NumPy, scikit-learn, and SciPy. XGBoost provides TreeSHAP explanations. |

The default workflow uses your own machine. A paid API, hosted database, and GPU are unnecessary. Internet access is needed to install dependencies and refresh the advisory snapshots. Reserve additional disk space if you import multiple annual NVD feeds.

## CLI commands

Run these from the repository root. Use `python -m sbom_sentinel --help` to list commands or append `--help` to see a command's options. On Windows, use PowerShell 7 for examples that redirect JSON or JSONL with `>` so the files are written as UTF-8.

| Command                                                                                                  | Purpose                                                                                                                                                    |
| -------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `python -m sbom_sentinel sync-data`                                                                      | Refresh OSV, CISA KEV, and FIRST EPSS snapshots.                                                                                                           |
| `python -m sbom_sentinel index-osv`                                                                      | Build an optional local lookup index for faster repeated scans. Rebuild after refreshing OSV.                                                              |
| `python -m sbom_sentinel worker`                                                                         | Process queued dashboard scans. Use `--once` to process at most one job.                                                                                   |
| `python -m sbom_sentinel analyze --offline --sbom my-sbom.json`                                          | Analyze a JSON SBOM and print a report.                                                                                                                    |
| `python -m sbom_sentinel analyze --offline --repository /path/to/checkout`                               | Generate a CycloneDX SBOM with Syft and analyze the local checkout.                                                                                        |
| `python -m sbom_sentinel import-nvd --feed /path/to/feed.json.gz`                                        | Index a downloaded NVD CVE 2.0 payload in the local data directory. Accepts JSON or gzip.                                                                  |
| `python -m sbom_sentinel snapshot-health --repository /path/to/package --purl 'pkg:pypi/urllib3@1.24.1'` | Print maintenance metadata from the selected package checkout. Use the revision that corresponds to the SBOM version.                                      |
| `python -m sbom_sentinel snapshot-registry --purl 'pkg:pypi/urllib3@1.24.1'`                             | Collect public release metadata. Add `--github owner/name` for archived status and OpenSSF Scorecard data, or `--local-repository` to include Git history. |
| `python -m sbom_sentinel extract-features --offline --sbom my-sbom.json --project checkout-api`          | Print one unlabeled JSONL row per matched finding.                                                                                                         |
| `python -m sbom_sentinel split-labels --help`                                                            | Prepare project-separated training and evaluation files and a split manifest.                                                                              |
| `python -m sbom_sentinel train --labels training.jsonl`                                                  | Train an XGBoost ranker from reviewed findings.                                                                                                            |
| `python -m sbom_sentinel evaluate --labels evaluation.jsonl`                                             | Compare a trained model and the baselines on held-out findings.                                                                                            |

For source evidence with an existing SBOM, add `--source /path/to/checkout` to `analyze` or `extract-features`. Save the output of `snapshot-health` to `health.json` and add `--health health.json` to include it. For Python import matching, set `python_import_name` in the package's health entry when the package-to-module mapping is known.

`snapshot-registry` makes explicit requests to public providers. Use package and repository identifiers you intend to share. Save its JSON output and pass it as `--health` or set `SENTINEL_HEALTH` for both the API and worker to reuse it offline. Verify the package-to-repository association before supplying `--github`.

To import NVD data, download a gzip feed from the [NVD CVE data feeds](https://nvd.nist.gov/vuln/data-feeds) and pass its path to `import-nvd`. Use annual feeds for historical coverage. The `sync-data` command refreshes the four OSV, KEV, and EPSS files independently. A failed refresh preserves the previous copy of that feed.

### Local configuration

Set these environment variables before launching the service that uses them. Relative paths are resolved from that service’s working directory. Launch the API and worker from the repository root so their default paths point to the same files.

| Variable              | Default                             | Used for                                                                                                                              |
| --------------------- | ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `SENTINEL_DB`         | `data/sentinel.sqlite`              | Projects, scans, findings, and reviews                                                                                                |
| `SENTINEL_DATA`       | `data/cache`                        | Advisory snapshots and optional NVD index. For CLI commands, use `--data-dir` to select a different directory.                        |
| `SENTINEL_HEALTH`     | `package-health.json` in `SENTINEL_DATA` | Optional package-health JSON                                                                                                          |
| `SENTINEL_SOURCE_MAP` | Unset                               | Optional operator-controlled JSON mapping project IDs to absolute local source directories. Set it on the worker for dashboard scans. |
| `SENTINEL_MODEL`      | `artifacts/models/ranker.json`      | Model used by the dashboard's XGBoost ranker. The CLI accepts `--model`.                                                              |
| `SENTINEL_EVALUATION` | `artifacts/metrics/evaluation.json` | Report shown in **Model evaluation**                                                                                                  |

Vite targets the API on port 8000 by default. Set `SENTINEL_API_URL` before launching Vite if the API uses a different address. Keep the API and worker pointed at the same SQLite database. The app is intended for a trusted local user on loopback.

### Repository map

| Path                     | Contents                                                                                |
| ------------------------ | --------------------------------------------------------------------------------------- |
| `src/sbom_sentinel/`     | CLI, SBOM ingestion, intelligence feeds, source and Git evidence, features, and ranking |
| `src/sbom_sentinel/api/` | FastAPI routes and request limits                                                   |
| `src/sbom_sentinel/database/` and `src/sbom_sentinel/workers/` | SQLite persistence, durable jobs, and the scan worker |
| `frontend/`              | React dashboard and its Vite configuration                                              |
| `data/samples/`          | Tracked sample SBOMs                                                                    |
| `tests/`                 | Backend pipeline, API, and feature tests                                                |
| `docs/`                  | Architecture, roadmap, and feature schema                                               |

## Dashboard scores

Open a completed scan from **Projects**, then select **Vulnerabilities** or **Investigation queue**. Open a finding to inspect its evidence and the score breakdown.

| Score | Inputs and scale |
| --- | --- |
| Weighted baseline | Security evidence, dependency context, and available package-health evidence on a 0–100 scale. |
| CVSS | A published rating on a 0–10 scale. A finding without a recorded rating shows why the score is unavailable. |
| Maintenance rank sum | Relative ranks within the scan on a 0–100 scale. It averages the available repository and release signals, including time since the last release and releases in the past year. Higher scores indicate weaker relative maintenance signals. |
| XGBoost | Raw ranking scores from the loaded model. The dashboard labels scores generated by the synthetic demo. |

Source-only findings use their local rule priority. The other columns apply to dependency findings with the required inputs.

### Load release history for maintenance scores

From the repository root, with your virtual environment active, collect public registry data for a package in the sample SBOM:

```sh
python -c "from pathlib import Path; Path('data/cache').mkdir(parents=True, exist_ok=True)"
python -m sbom_sentinel snapshot-registry --purl 'pkg:pypi/urllib3@1.24.1' > urllib3-health.json
```

If you're creating the first snapshot, move `urllib3-health.json` to `data/cache/package-health.json`. For an existing snapshot, merge its package URL entry into the existing JSON object to retain the other packages. Run the same command with each package's versioned PURL to add coverage. Set `SENTINEL_HEALTH` on the API and worker to use a different file. Adding a snapshot makes maintenance scores available on existing scans when you reopen or reload them. New scans also save available health evidence in their reports.

### Enable XGBoost scores locally

```sh
python -m pip install ".[ml]"
python -m sbom_sentinel.demo_model
```

Reload the dashboard and open **Settings → Model evaluation** for the demo results. The demo trains on 288 synthetic examples and evaluates on 72 held-out synthetic examples. These metrics measure the demo workflow. To measure ranking quality for real findings, use the [reviewed training and evaluation workflow](#feature-engineering-and-model-research). An explicit `SENTINEL_MODEL` is used first, then a locally trained model at the default path, then the demo model.

## Feature engineering and model research

The [feature schema](docs/feature_engineering.md) documents the 55 fields, their scales, and how missing values are represented. The [scoring methodology](docs/scoring_methodology.md) explains the weighted baseline. `extract-features` works without the optional ML dependencies and exports observations for later review.

To train a model, install the ML extra and obtain two reviewed JSONL datasets. The dashboard's **Export reviewed labels** action exports the latest priority and saved scan features for each reviewed finding. Training and evaluation each use reviewed priorities from 0 to 3. Evaluation requires different projects and scan dates later than the training set.

To split a combined reviewed file, choose a cutoff and the project IDs to hold out. The output directory must be new. Add another `--evaluation-project` for each extra project.

```sh
python -m sbom_sentinel split-labels --labels reviewed.jsonl --output-dir artifacts/split --cutoff 2025-12-31 --evaluation-project HELD_OUT_PROJECT_ID
```

The split manifest records dates, excluded rows, group counts, and hashes for both datasets. Use the generated files in the training commands below.

```sh
python -m pip install ".[ml]"
python -m sbom_sentinel train --labels artifacts/split/training.jsonl
python -c "from pathlib import Path; Path('artifacts/metrics').mkdir(parents=True, exist_ok=True)"
python -m sbom_sentinel evaluate --labels artifacts/split/evaluation.jsonl > artifacts/metrics/evaluation.json
python -m sbom_sentinel analyze --offline --sbom my-sbom.json --ranker ml
```

The report includes NDCG, precision and recall at 5 and 10, MAP, MRR, Kendall's tau-b, and time per scan. The repository ships without reviewed datasets or model weights. On macOS, an XGBoost OpenMP loading error can be resolved by installing `libomp` with Homebrew.

Training saves the SHA-256 fingerprint and row and group counts for its input. Evaluation records the fingerprints of both datasets, so you can identify the exact inputs behind the results. Run `python -m pytest tests/test_ml_workflow.py` after installing `.[dev,ml]` to check training, prediction, and the guard against evaluating on training projects. That test uses synthetic data to verify the workflow. Measure ranking quality with independently reviewed findings from multiple projects and dates.

## Git workflow

`main` is the integration branch. Use a descriptive feature branch such as `feat/restore-local-startup`. The table records earlier feature work.

| Feature | Branch                        | Work                                                                                       |
| ------- | ----------------------------- | ------------------------------------------------------------------------------------------ |
| #01     | `feat/01-dependency-context`  | Direct and transitive dependency paths                                                     |
| #02     | `feat/02-source-evidence`     | Python and JavaScript package import evidence                                              |
| #03     | `feat/03-feature-engineering` | Versioned features and JSONL export                                                        |
| #04     | `feat/04-nvd-enrichment`      | Offline NVD severity index                                                                 |
| #05     | `feat/05-readme`              | Setup, usage, and contributor documentation                                                |
| #06     | `feat/06-scan-worker`         | Durable scan queue, background worker, and dashboard progress                              |
| #07     | `feat/07-report-exports`      | Standalone HTML reports and OpenVEX exports                                                |
| #08     | `feat/08-local-deployment`    | Docker Compose and a browser workflow test                        |
| #09     | `feat/09-package-health`      | Public release, GitHub, and OpenSSF metadata snapshots                                     |
| #10     | `feat/10-research-datasets`   | Reviewed dataset validation, temporal splitting, and reproducibility manifest              |
| #11     | `feat/11-symbol-evidence`     | Curated Python and JavaScript affected-symbol call sites                                   |
| #12     | `feat/12-hardening`           | Streaming request limits and long-scan lease renewal                                       |
| #13     | `feat/13-offline-index`       | Offline OSV package lookup and snapshot checksums                                          |
| #14     | `feat/14-baseline-ranking`    | Versioned 100-point baseline with reachability, maintenance, and remediation contributions |
| #15     | `feat/15-dashboard-redesign`  | Project navigation, searchable investigations, evidence panel, and example workspace       |
| #16     | `feat/16-project-upload`      | One-file project scanning, dependency locations, and beginner VS Code setup                |
| #17     | `feat/17-pnpm-uploads`        | pnpm lockfile uploads and clearer errors about missing resolved versions                   |
| #18     | `feat/18-folder-scanning`     | Folder and source scanning with an upload menu beside New scan                             |
| #19     | `feat/19-queue-status`        | Scan coverage and filter reset in the investigation queue                                  |
| #20     | `feat/20-unified-upload`      | One upload control for folders, ZIPs, and files                                            |
| #21     | `feat/21-vscode-local-setup`  | VS Code startup tasks, debugging, and beginner setup                                       |
| #22     | `feat/22-verified-sbom`       | Coverage status, Syft and Trivy comparison, detection benchmark, and ML data provenance    |

If you have write access, branch from an up-to-date `main` and push the feature branch:

```sh
git switch main
git pull --ff-only origin main
git switch -c feat/api-docs

git status
git diff
git add README.md
git commit -m "Document API responses"
git push -u origin feat/api-docs
```

Change the branch name and staged files to match your work. Open a pull request against `main`, describe the change and checks, and merge after review. Then update your local copy with `git switch main` followed by `git pull --ff-only origin main`.

If you lack write access, fork [the repository](https://github.com/vasavisinganamalla/REPO-SEIVE) on GitHub and clone your fork. Add the canonical repository as `upstream` once, then branch from its current `main` and push to your fork:

```sh
git remote add upstream https://github.com/vasavisinganamalla/REPO-SEIVE.git
git fetch upstream
git switch -c feat/api-docs upstream/main
git add README.md
git commit -m "Document API responses"
git push -u origin feat/api-docs
```

Make your edits before staging. Open the pull request from your fork's feature branch to `vasavisinganamalla/REPO-SEIVE:main`.

### Checks before a pull request

```sh
python -m pip install ".[dev,ml]"
python -m pytest
cd frontend
pnpm install --frozen-lockfile
pnpm build
```

Stage only files needed for the change. Keep generated reports, scratch datasets, caches, model outputs, and local SQLite files out of commits.

## Fixes and verification

- Restored the installed Python package, `python -m sbom_sentinel` CLI, API imports, and scan worker startup.
- Added the documented VS Code tasks and debug profiles. Corrected the sample SBOM links and advisory benchmark input path.
- Added registry release signals to maintenance ranking and enabled cached health data for existing scan comparisons. Unified model selection for the dashboard comparison and scan worker.
- Verified the Python test suite, frontend production build, browser scan and report workflow, and advisory benchmark. The benchmark found all 3 expected advisories with zero known false positives in those cases.

## Troubleshooting

| Symptom                                            | What to check                                                                                                       |
| -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| Dashboard cannot load projects                     | Confirm the API health endpoint responds at the address configured in Vite. The default port is 8000.                                         |
| Scan stays queued                                  | Start `python -m sbom_sentinel worker` with the same database as the API.                                           |
| The scan finds zero advisories                     | Check the listed snapshots, coverage count, and versioned PURLs in the SBOM. Run `sync-data` and retry. |
| The upload is rejected                             | Use a supported file or folder. Single files and the combined contents of direct folder uploads are limited to 20 MiB. ZIP uploads are limited to 100 MiB compressed.                                                       |
| Maintenance rank sum is unavailable | Collect release history or repository evidence for the finding's exact versioned PURL. |
| The dashboard's XGBoost ranker or evaluation fails | Install the ML extra and create the model or evaluation file listed in local configuration.                         |
| A sync only partly succeeds                        | Read the failed feed names in the terminal, then rerun `sync-data` when the connection is available.                |

See the [architecture and roadmap](docs/architecture.md) for module boundaries and remaining work. The project is available under the [MIT License](LICENSE).
