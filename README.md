# 🚀 Product Feature Enhancement Proposals

A lightweight CLI tool to collect, track, and report on product feature enhancement proposals from user feedback.

[![CI](https://github.com/YOUR_USERNAME/product-feature-proposals/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/product-feature-proposals/actions)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)

---

## Features

- **Submit proposals** with priority, feature area, and tags
- **Track lifecycle** — new → under review → approved → in progress → shipped
- **Voting system** — upvote proposals to surface high-demand features
- **Comments** — add team feedback to any proposal
- **Rich reports** — HTML dashboard, CSV export, Markdown template
- **Searchable & filterable** — by status, priority, area, or keyword
- **Zero dependencies** — uses only Python standard library (except pytest)

---

## Quick Start

```bash
# 1. Clone and install
git clone https://github.com/YOUR_USERNAME/product-feature-proposals.git
cd product-feature-proposals
pip install -r requirements.txt

# 2. Load demo data and generate dashboard
python main.py demo

# 3. Add a new proposal interactively
python main.py add
```

Open `reports/dashboard_<timestamp>.html` to view the proposal dashboard.

---

## CLI Commands

| Command | Description |
|---------|-------------|
| `demo` | Seed demo proposals and generate full report |
| `list` | List all proposals (supports `--status`, `--area`, `--priority`) |
| `add` | Submit a new proposal interactively |
| `vote <ID>` | Upvote a proposal |
| `status <ID> <new>` | Update proposal status |
| `report` | Re-generate HTML dashboard + CSV |
| `template` | Export a blank Markdown proposal template |
| `stats` | Print aggregate statistics |

### Examples

```bash
python main.py list --status approved
python main.py list --priority critical
python main.py vote A3F2B1
python main.py status A3F2B1 in_progress
python main.py stats
```

---

## Proposal Lifecycle

```
new → under_review → approved → in_progress → shipped
                  ↘ rejected
```

---

## Project Structure

```
product-feature-proposals/
├── main.py                        # CLI entry point
├── requirements.txt
├── src/
│   ├── proposal_manager.py        # Proposal data model & CRUD
│   └── reporter.py                # HTML / CSV / Markdown reports
├── tests/
│   └── test_proposals.py          # Pytest test suite
├── data/
│   └── proposals.json             # Persistent storage (auto-created)
├── reports/                       # Generated reports (gitignored)
├── templates/                     # Markdown templates
└── .github/workflows/ci.yml       # GitHub Actions CI
```

---

## Running Tests

```bash
pytest tests/ -v
pytest tests/ --cov=src --cov-report=term-missing
```

---

## Data Storage

Proposals are stored in `data/proposals.json` — a simple, human-readable JSON file you can commit to version control or sync with your team.

---

## License

MIT
