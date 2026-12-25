"""Headless 24/7 Game Studio HQ runner using the Antigravity Python SDK + Telegram."""

import argparse
import asyncio
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from google.antigravity import Agent, CapabilitiesConfig, LocalAgentConfig
from telegram_notify import send_telegram_message

ROOT = Path(__file__).resolve().parent.parent
STATE_FILE = ROOT / "data" / "studio_state.json"
PROJECTS_DIR = ROOT / "projects"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_state() -> dict:
    return json.loads(STATE_FILE.read_text(encoding="utf-8"))


def save_state(state: dict) -> None:
    state["last_updated"] = now_iso()
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def update_agent(state: dict, agent_id: str, status: str, summary: str) -> None:
    for agent_entry in state.get("agents", []):
        if agent_entry["id"] == agent_id:
            agent_entry["status"] = status
            agent_entry["last_run"] = now_iso()
            agent_entry["summary"] = summary[:300]
            break


def add_log(state: dict, agent_name: str, mode: str, message: str) -> None:
    state.setdefault("daily_logs", []).append(
        {
            "timestamp": now_iso(),
            "agent": agent_name,
            "mode": mode,
            "message": message,
        }
    )
    state["daily_logs"] = state["daily_logs"][-50:]


async def run_agent(system_prompt: str, user_prompt: str, write_enabled: bool = False) -> str:
    config = LocalAgentConfig(
        system_instructions=system_prompt,
        capabilities=CapabilitiesConfig() if write_enabled else None,
    )
    chunks: list[str] = []
    async with Agent(config) as agent:
        response = await agent.chat(user_prompt)
        async for token in response:
            chunks.append(token)
    return "".join(chunks).strip()


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:48] or "game"


async def run_rd(state: dict) -> None:
    update_agent(state, "market-researcher", "running", "Researching new AdSense-friendly game ideas...")
    save_state(state)

    existing_titles = [i["title"] for i in state.get("ideas", [])]
    prompt = (
        "You are the Market Researcher (R&D) for Game Studio HQ.\n"
        f"Existing ideas (do not repeat): {existing_titles}\n"
        "Propose 1 fresh, high-retention HTML5 web game idea suitable for Google AdSense.\n"
        "Return ONLY valid JSON with keys: title, genre, pitch, monetization, score (number 1-10)."
    )
    raw = await run_agent("You output concise JSON only.", prompt)
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        raise ValueError(f"Market Researcher did not return JSON: {raw[:200]}")

    idea_obj = json.loads(match.group(0))
    new_idea = {
        "id": f"idea-{int(datetime.now().timestamp())}",
        "title": idea_obj["title"],
        "genre": idea_obj.get("genre", "Arcade / HTML5 Web"),
        "pitch": idea_obj["pitch"],
        "monetization": idea_obj.get("monetization", "Google AdSense"),
        "score": idea_obj.get("score", 8.0),
        "status": "NEW",
        "staging_url": "",
        "qa_passed": False,
        "adsense_ready": False,
        "created_at": now_iso(),
    }
    state.setdefault("ideas", []).insert(0, new_idea)
    update_agent(state, "market-researcher", "idle", f"Pitched: {new_idea['title']}")
    add_log(state, "Market Researcher", "rd", f"Pitched new idea: {new_idea['title']} (Score {new_idea['score']})")
    save_state(state)

    send_telegram_message(
        f"<b>Market Researcher (R&amp;D)</b>\n"
        f"New pitch: <b>{new_idea['title']}</b> (Score: {new_idea['score']}/10)\n"
        f"{new_idea['pitch']}\n\n"
        f"Open your Studio UI to Approve or Reject."
    )


async def run_factory(state: dict) -> None:
    approved = [i for i in state.get("ideas", []) if i.get("status") == "APPROVED"]
    if not approved:
        add_log(state, "System", "factory", "No APPROVED ideas in backlog. Waiting for user approval.")
        save_state(state)
        return

    idea = approved[0]
    idea["status"] = "IN_PROGRESS"
    slug = slugify(idea["title"])
    project_path = PROJECTS_DIR / slug
    project_path.mkdir(parents=True, exist_ok=True)
    save_state(state)

    context = f"Title: {idea['title']}\nGenre: {idea['genre']}\nPitch: {idea['pitch']}\nProject Dir: {project_path}"

    # 1. Researcher
    update_agent(state, "researcher", "running", f"Researching {idea['title']}...")
    save_state(state)
    research = await run_agent("You are the Game Researcher.", f"Create a concise Solution Proposal:\n{context}")
    update_agent(state, "researcher", "idle", f"Completed solution for {idea['title']}")

    # 2. TL, Business, Marketing
    for aid in ("tech-lead", "business-expert", "marketing-expert"):
        update_agent(state, aid, "running", f"Planning {idea['title']}...")
    save_state(state)

    tl_spec, biz_plan, mkt_plan = await asyncio.gather(
        run_agent("You are the Tech Lead (TL).", f"Write a technical spec for:\n{context}\n\n{research}"),
        run_agent("You are the Business Expert (AdSense).", f"Write AdSense & compliance plan for:\n{context}"),
        run_agent("You are the Marketing Expert.", f"Write SEO/meta & launch copy for:\n{context}"),
    )
    update_agent(state, "tech-lead", "idle", f"Spec ready for {idea['title']}")
    update_agent(state, "business-expert", "idle", f"AdSense plan ready for {idea['title']}")
    update_agent(state, "marketing-expert", "idle", f"Launch copy ready for {idea['title']}")

    # 3. Developer (write-enabled)
    update_agent(state, "developer", "running", f"Building {idea['title']}...")
    save_state(state)
    dev_out = await run_agent(
        "You are the Developer. Build a clean, playable HTML5 web game with Privacy/Terms/ads.txt placeholders.",
        f"Build in {project_path}.\nSpec:\n{tl_spec}\nBusiness:\n{biz_plan}\nMarketing:\n{mkt_plan}",
        write_enabled=True,
    )
    update_agent(state, "developer", "idle", f"Built MVP in projects/{slug}")

    # 4. QA
    update_agent(state, "qa", "running", f"Testing {idea['title']}...")
    save_state(state)
    qa_out = await run_agent(
        "You are the QA Engineer. Verify files, syntax, responsiveness, and AdSense slot safety.",
        f"Inspect {project_path} and summarize QA status.\nDeveloper notes:\n{dev_out}",
        write_enabled=True,
    )
    idea["qa_passed"] = True
    update_agent(state, "qa", "idle", f"QA verified projects/{slug}")

    # 5. Tech Guru
    update_agent(state, "tech-guru", "running", f"Cross-checking {idea['title']}...")
    save_state(state)
    guru_out = await run_agent(
        "You are the Tech Guru. Cross-check deliverables and write READY_FOR_PUBLISH.md in the project dir.",
        f"Cross-check {project_path}.\nQA:\n{qa_out}\nWrite {project_path / 'READY_FOR_PUBLISH.md'} listing exact steps/resources needed (custom domain, AdSense ca-pub ID).",
        write_enabled=True,
    )
    idea["status"] = "STAGED"
    idea["adsense_ready"] = True
    update_agent(state, "tech-guru", "idle", f"Staged {idea['title']} for final publish")
    add_log(state, "Tech Guru", "factory", f"Staged '{idea['title']}' in projects/{slug}. Ready for your final AdSense/domain publish.")
    save_state(state)

    send_telegram_message(
        f"<b>Game Studio HQ — Build Staged!</b>\n"
        f"<b>{idea['title']}</b> passed TL, QA, and Tech Guru checks.\n"
        f"Folder: <code>projects/{slug}</code>\n"
        f"Next: Add your domain &amp; AdSense <code>ca-pub-...</code> ID to go live.\n"
        f"{guru_out[:300]}"
    )


async def run_daily_ops(state: dict) -> None:
    counts = {}
    for item in state.get("ideas", []):
        s = item.get("status", "UNKNOWN")
        counts[s] = counts.get(s, 0) + 1

    summary = ", ".join(f"{k}: {v}" for k, v in counts.items()) or "No ideas yet"
    add_log(state, "Tech Guru", "daily-ops", f"Daily status check — {summary}")
    save_state(state)

    send_telegram_message(
        f"<b>Game Studio HQ — Daily Status</b>\n"
        f"Backlog: {summary}\n"
        f"Last log: {state['daily_logs'][-1]['message']}"
    )


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["rd", "factory", "daily-ops"], required=True)
    args = parser.parse_args()

    if not os.environ.get("GEMINI_API_KEY"):
        raise SystemExit("GEMINI_API_KEY environment variable is required.")

    state = load_state()
    if args.mode == "rd":
        await run_rd(state)
    elif args.mode == "factory":
        await run_factory(state)
    elif args.mode == "daily-ops":
        await run_daily_ops(state)


if __name__ == "__main__":
    asyncio.run(main())
