# Game Studio HQ (24/7 Cloud + Telegram + Web UI)

Your 8-agent game studio (`Researcher`, `Market Researcher`, `Tech Lead`, `Business Expert`, `Marketing Expert`, `Developer`, `QA`, `Tech Guru`) with a live Control Center UI, GitHub Actions 24/7 cloud automation, and Telegram updates.

## 1. Play with the UI Locally Right Now
```powershell
python server.py
```
Then open `http://localhost:8787/dashboard/` in your browser to view agent status, approve/reject ideas, or submit your own game idea.

## 2. Create Your Telegram Bot (2 Minutes)
1. Open Telegram and message `@BotFather` -> `/newbot` -> copy your **Bot Token**.
2. Message your new bot once, then get your **Chat ID** (e.g., via `@userinfobot` or `https://api.telegram.org/bot<TOKEN>/getUpdates`).
3. Test locally:
   ```powershell
   $env:TELEGRAM_BOT_TOKEN="your_bot_token"
   $env:TELEGRAM_CHAT_ID="your_chat_id"
   python runner/telegram_notify.py
   ```

## 3. Deploy Free 24/7 on GitHub + GitHub Pages
1. Push this folder to a new GitHub repository (`game-studio-hq`).
2. In **Settings -> Secrets and variables -> Actions**, add:
   - `GEMINI_API_KEY`
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID`
3. In **Settings -> Pages**, deploy from branch `main` (root `/`) so your UI is live at `https://<username>.github.io/game-studio-hq/dashboard/`.
4. In the UI, click **Cloud / GitHub Settings** to connect your repo + fine-grained PAT so you can approve ideas and trigger cloud runs from anywhere.
