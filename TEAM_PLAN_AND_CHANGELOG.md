# Game Studio HQ — Master Plan & Team Changelog

> **Single Source of Truth:** All team roles, 24/7 cloud automation plans, and every change made to the agent team are tracked in this file and versioned in Git.

---

## 1. The 8-Agent Team Roster

| # | Role | Agent File | Responsibility |
| :-: | :--- | :--- | :--- |
| 1 | **Researcher** | [researcher.md](team/agents/researcher.md) | Deep research on the game idea and concrete, feasible solution design |
| 2 | **Market Researcher** | [market-researcher.md](team/agents/market-researcher.md) | 24/7 R&D on market trends, competitors, and pitching new game ideas |
| 3 | **Tech Lead (TL)** | [tech-lead.md](team/agents/tech-lead.md) | Converts solution into technical spec, makes tech decisions, reviews code |
| 4 | **Business Expert** | [business-expert.md](team/agents/business-expert.md) | Monetization strategy, Google AdSense/AdMob integration, compliance (`ads.txt`, Privacy, Terms) |
| 5 | **Marketing Expert** | [marketing-expert.md](team/agents/marketing-expert.md) | Positioning, SEO/ASO, landing page copy, and launch plan |
| 6 | **Developer** | [developer.md](team/agents/developer.md) | Builds the game, UI, and monetization hooks per TL spec |
| 7 | **QA Engineer** | [qa.md](team/agents/qa.md) | Automated tests, edge-case checks, responsiveness, and ad-overlap safety |
| 8 | **Tech Guru** | [tech-guru.md](team/agents/tech-guru.md) | Final cross-check, green light, collecting user domain/AdSense resources, and publishing |

---

## 2. 24/7 Cloud + Telegram + UI Architecture

* **Workspace Root:** `D:\jdeep\Projects\automation`
* **Control Center UI:** [dashboard/index.html](dashboard/index.html) (served locally via [server.py](server.py) or hosted free on GitHub Pages)
* **Shared State:** [data/studio_state.json](data/studio_state.json)
* **Cloud Runner:** [runner/studio_runner.py](runner/studio_runner.py) + [runner/telegram_notify.py](runner/telegram_notify.py)
* **GitHub Actions Cron:** [.github/workflows/studio_24_7.yml](.github/workflows/studio_24_7.yml)
  * `0 */12 * * *` → **Market R&D** (`rd` mode): Pitches new ideas + sends Telegram alert
  * `30 */2 * * *` → **Factory** (`factory` mode): Picks next `APPROVED` idea, runs all 8 agents, stages build in `projects/<slug>/`, sends Telegram alert
  * `0 9 * * *` → **Daily Ops** (`daily-ops` mode): Sends daily backlog & status digest to Telegram

---

## 3. Team Changelog

### 2026-12-25 — Initial Setup & Migration to `D:\jdeep\Projects\automation`
* Created global Antigravity plugin `game-studio-team` with all 8 agent definitions.
* Built Control Center Web UI (`dashboard/index.html`), local server (`server.py`), headless runner (`runner/studio_runner.py`), Telegram notifier (`runner/telegram_notify.py`), and GitHub Actions 24/7 workflow (`.github/workflows/studio_24_7.yml`).
* Consolidated everything into `D:\jdeep\Projects\automation` with `TEAM_PLAN_AND_CHANGELOG.md` and initialized Git for personal GitHub sync.
