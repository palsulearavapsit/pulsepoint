# PulsePoint ⚡

![PulsePoint Banner](banner.png)

**A self-verifying Grok Bot skill & plugin registry with automated health checks and LLM-ready manifests.**

PulsePoint curates, validates, and indexes production-ready Grok Bot skills, MCP servers, and workflow plugins into structured, machine-readable formats (`catalog.csv`, `plugins.json`, and `llms.txt`)—backed by automated Node.js pipelines that continuously verify link liveness and repository health.

---

## Key Features

* **Automated Catalog & Manifest Builder (`.github/scripts/build-catalog.mjs`):** Compiles raw entries into structured `catalog.csv`, `plugins.json`, and `llms.txt` indexes so Grok Bot agents can discover and load verified skills dynamically.
* **Continuous Link & Entry Health Audits (`entry-health.mjs` & `check-links.mjs`):** Runs scheduled validation workflows to catch dead links, stale repositories, and broken manifests, outputting status badges (`badges/`) and `entry-health-report.md`.
* **LLM-Native Discovery (`llms.txt`):** Exposes a clean, token-efficient index tailored for direct ingestion by Grok Bot and autonomous agent workflows.
* **Structured Contribution & PR Validation (`.github/workflows/pr-validate.yml`):** Enforces schema and metadata checks automatically on every new skill submission.

---

## Repository Structure

```text
pulsepoint/
├── .github/
│   ├── data/                # Repo ID mappings & first-seen tracking metadata
│   ├── scripts/             # Node.js automation (build-catalog, check-links, entry-health)
│   └── workflows/           # GitHub Actions CI for catalog builds & health checks
├── badges/                  # Auto-generated JSON status badges (entries, manifests, checked-at)
├── banner.png               # Project banner
├── catalog.csv              # Structured tabular index of verified skills & tools
├── plugins.json             # Machine-readable plugin manifest for Grok Bot
├── llms.txt                 # LLM-optimized directory index for agent consumption
└── entry-health-report.md   # Latest automated link & repository health audit
```

---

## Local Setup & Automation Scripts

### Prerequisites
* Node.js (v18+)
* GitHub Personal Access Token (`GITHUB_TOKEN`) for API rate limits during health checks

### Run the Catalog & Health Pipelines Locally
```bash
# 1. Clone the repository
git clone [https://github.com/](https://github.com/)<your-username>/pulsepoint.git
cd pulsepoint

# 2. Rebuild catalog.csv, plugins.json, and llms.txt
node .github/scripts/build-catalog.mjs

# 3. Verify external links and repository health
node .github/scripts/check-links.mjs
node .github/scripts/entry-health.mjs
```

---

## Acknowledgments

Built on the open-source Grok Bot ecosystem catalog architecture, extended for automated skill discovery, health verification, and developer workflows.