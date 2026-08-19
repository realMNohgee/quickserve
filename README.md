# quickserve ⚡
![CI](https://github.com/realMNohgee/quickserve/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![License](https://img.shields.io/badge/license-MIT-blue.svg)

**Instant HTTP file server. One command to share any directory.** Zero dependencies, pure Python stdlib.

> Part of the Hermtica CLI suite — tools for agentic AI developers.

## One tool, many domains

| Domain | What quickserve does for you |
|---|---|
| 🌐 **Frontend Dev** | Instantly preview static sites without configuring nginx |
| 📡 **File Sharing** | Share files on local network with zero setup |
| 🧪 **API Testing** | Serve mock JSON/HTML endpoints for testing |
| 🐳 **DevOps** | Quick health-check endpoints in CI/CD pipelines |
| 🤖 **AI Agents** | Serve tools, files, or data over HTTP for agent-to-agent communication |

## Install

```bash
git clone git@github.com:realMNohgee/quickserve.git
cd quickserve
python3 quickserve.py --help
```

## Quick start

```bash
# Serve current directory
python3 quickserve.py serve

# Serve a specific directory on port 3000
python3 quickserve.py serve ~/my-site --port 3000

# No directory listing, no CORS
python3 quickserve.py serve ./api --no-index --no-cors

# With request logging
python3 quickserve.py serve --log
```

## License

MIT — see [LICENSE](LICENSE).

---

🧰 **[Tool on Hermtica Marketplace](https://hermtica.com/marketplace)** — the open, agent-agnostic marketplace for AI agent tools.
