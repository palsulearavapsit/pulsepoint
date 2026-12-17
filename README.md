# PulsePoint ⚡

**A self-verifying Grok Bot skill & plugin registry with automated health checks and LLM-ready manifests.**

PulsePoint curates, validates, and indexes production-ready Grok Bot skills, MCP servers, and workflow plugins into structured, machine-readable formats (`CATALOG.md`, `catalog.csv`, `plugins.json`, and `llms.txt`)—backed by automated Node.js pipelines that continuously verify link liveness and repository health.

---

## Key Features

- **Automated Catalog & Manifest Builder (`.github/scripts/build-catalog.mjs`):** Compiles curated entries (from `README.md` catalog markers when present, or `plugins.json`/`catalog.csv`) into `CATALOG.md`, `catalog.csv`, `plugins.json`, `llms.txt`, `badges/*.json`, `.github/data/first-seen.json`, and marker-scoped `README.md` blocks so Grok Bot agents can discover and load verified skills dynamically.
- **Continuous Link & Entry Health Audits (`entry-health.mjs` & `check-links.mjs`):** Runs scheduled validation workflows to catch dead links, stale repositories, and broken manifests, outputting live status badges (`badges/`).
- **LLM-Native Discovery (`llms.txt`):** Auto-generated, token-efficient routing guide and grouped entry index tailored for direct ingestion by Grok Bot and autonomous agent workflows.
- **Structured Contribution & PR Validation (`.github/workflows/pr-validate.yml`):** Enforces schema and metadata checks automatically on every new skill submission.

---

## Repository Structure

```text
pulsepoint/
├── .github/
│   ├── data/                # Repo ID mappings & first-seen tracking metadata
│   ├── scripts/             # Node.js automation (build-catalog, check-links, entry-health)
│   └── workflows/           # GitHub Actions CI for catalog builds & health checks
├── badges/                  # Auto-generated JSON status badges (entries, manifests, checked-at)
├── index.html               # Zero-build interactive dark-mode registry dashboard
├── catalog.csv              # Structured tabular index of verified skills & tools
├── plugins.json             # Machine-readable plugin manifest for Grok Bot
├── llms.txt                 # LLM-optimized directory index for agent consumption
├── LICENSE                  # Open-source license
├── run.py                   # Zero-dependency launcher for pipeline + dashboard
└── README.md                # Project documentation
```

---

## One-Command Run (`run.py`)

Run the full catalog pipeline and launch the local dashboard using Python's standard library (no extra packages required):

```bash
# Run the pipeline (if GH_TOKEN / GITHUB_TOKEN is set), then serve the dashboard and open it
python run.py

# Offline / meetup demo mode: skip Node.js scripts and serve the dashboard immediately
python run.py --skip-pipeline

# Include link-check and entry-health sweeps alongside the catalog rebuild
python run.py --checks
```

Additional flags: `--skip-server` (run only the Node.js scripts and exit), `--port <int>` (default `8080`), and `--no-browser`.

---

## Local Setup & Automation Scripts

### Prerequisites
- Node.js (v18+)
- GitHub Personal Access Token (`GITHUB_TOKEN`) for API rate limits during health checks

### Run the Catalog & Health Pipelines Locally
```bash
# 1. Clone the repository
git clone https://github.com/palsulearavapsit/pulsepoint.git
cd pulsepoint

# 2. Rebuild CATALOG.md, catalog.csv, plugins.json, llms.txt, badges/*.json, and .github/data/first-seen.json
GH_TOKEN=your_token node .github/scripts/build-catalog.mjs .

# 3. Verify external links and repository health
node .github/scripts/check-links.mjs README.md
node .github/scripts/entry-health.mjs README.md plugins.json
```

---

## Live Dashboard

PulsePoint includes a zero-build, dark-mode web dashboard (`index.html`) that reads directly from `plugins.json`, `badges/*.json`, `llms.txt`, `entry-health-report.md`, `link-report.json`, and `.github/data/repo-ids.json`.

### Preview Locally
Because browsers block `fetch()` calls over `file://`, serve the repository over a local HTTP server:

```bash
# Option 1: Node.js
npx serve .

# Option 2: Python
python -m http.server 8080
```

Or open `index.html` with the **Live Server** extension in VS Code / Cursor.

### Deploy on GitHub Pages
1. Go to **Settings → Pages** in your GitHub repository.
2. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
3. Select the **`main`** branch and **`/ (root)`** folder, then click **Save**. (`.nojekyll` is included at the root so `.github/data/repo-ids.json` is served alongside the rest of the files.)

---

## Acknowledgments

Built on the open-source Grok Bot ecosystem catalog architecture, extended for automated skill discovery, health verification, and developer workflows.