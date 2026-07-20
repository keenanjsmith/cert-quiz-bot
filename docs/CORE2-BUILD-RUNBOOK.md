# Core 2 build + screenshot runbook

Goal: stand up the A+ Core 2 bot as a second application, in your existing test server
("inawordsmitty's server"), capturing all 10 screenshots as you go. ~10-15 min.

**Everything runs from `D:\cert-quiz-bot\`** (SSD, plenty of room). Your Core 1 production bot
at `C:\quizbot\` is untouched and can keep running.

Screenshots save to `D:\cert-quiz-bot\docs\images\` with the exact filenames in **bold** below.
Blur the token BEFORE the shutter, never rely on cropping.

---

## Before you start (2 min, no screenshots)

1. You've already got the folder: `D:\cert-quiz-bot\`
2. Make sure these three files are in it: `bot.py`, `questions.json`, `requirements.txt`
   (unzip the delivered `cert-quiz-bot` folder here — it drops them in place plus this doc).
3. Create an empty `.env` in `D:\cert-quiz-bot\` — you'll fill it in Part 2. Leave it open in Notepad.

---

## Part 1 — Create the Core 2 application (Developer Portal)

1. https://discord.com/developers/applications → **New Application** → name it exactly
   **A+ Core 2 Quiz** → Create.
   📸 **01-new-application.png** — the New Application dialog / the app's General page.

2. **Bot** tab (left). If there's no bot user yet, **Add Bot**. Then **Reset Token** → **Copy**.
   Paste it straight into `.env` as `DISCORD_TOKEN=...`. The token shows once — if you lose it,
   reset again.
   📸 **02-bot-token.png** — the Bot tab. **Black out the token in the shot itself.**

   Leave **Privileged Gateway Intents** OFF. This bot runs on default intents.

3. **OAuth2** → **URL Generator**:
   - Scopes: check `bot` and `applications.commands`
   - Bot Permissions (appears below): **Send Messages**, **Embed Links**, **Use Slash Commands**
   📸 **03-oauth2-url.png** — the generator showing scopes + permissions ticked.
   Copy the generated URL at the bottom.

---

## Part 2 — Invite it and grab IDs (in Discord)

4. Paste the OAuth URL into a browser → choose **inawordsmitty's server** → **Authorize** →
   complete the captcha. The bot now appears (offline) in the member list.

5. If Developer Mode isn't on: Discord **Settings** → **Advanced** → **Developer Mode** ON.
   Right-click **inawordsmitty's server** icon → **Copy Server ID**.
   Paste into `.env` as `GUILD_ID=...`
   📸 **04-copy-server-id.png** — the right-click menu open on "Copy Server ID".

6. Pick the channel the bot posts to (e.g. **#homework-help**, or make **#core2-quiz**).
   Right-click that channel → **Copy Channel ID**. Paste into `.env` as `QUIZ_CHANNEL_ID=...`

   `.env` now has all three lines filled. Save and close it.

---

## Part 3 — Install and run

7. Open a terminal in `D:\cert-quiz-bot\` (Shift+right-click the folder → "Open in Terminal" /
   PowerShell), then:
   ```
   pip install -r requirements.txt
   ```
   (Fast if discord.py/dotenv are already installed globally.)

8. Launch:
   ```
   python bot.py
   ```
   Wait for: `Logged in as A+ Core 2 Quiz — 28 questions loaded.`
   The bot flips to online in the member list. Leave this window open.
   (This creates `D:\cert-quiz-bot\quiz.db` — its own score database, separate from Core 1.)
   📸 **05-running.png** — the terminal showing that line.

---

## Part 4 — Exercise it and capture (all in the chosen channel)

> One-answer-per-day is enforced, so you get ONE full post→answer→reveal cycle per calendar
> day. That's exactly enough for these shots. Do them in this order:

9. In the channel, run `/quiz` → the question posts with A/B/C/D buttons.
   📸 **06-question-posted.png** — the embed: question, options, domain in the footer.

10. Click one answer button → you get a private "Locked in" reply.
    📸 **07-locked-in.png** — the ephemeral confirmation (only you can see it).

11. Run `/reveal` → the answer + explanation + tally posts.
    📸 **08-reveal.png** — the reveal embed.

12. Run `/leaderboard`.
    📸 **09-leaderboard.png** — it'll show just you (1/1) since it's your solo test server.
    That's fine — it proves the command renders. It's your own name, so no privacy concern.

13. Run `/mystats`.
    📸 **10-mystats.png** — your hit-rate reply.

Done. If all 10 fired correctly, the bot is verified working.

---

## Going live to the real cohort (later, when ready)

The bot posts to a single channel (`QUIZ_CHANNEL_ID`). To point it at the real class server:

1. Re-run the OAuth URL and authorize it into the cohort server too.
2. Edit `.env` → change `QUIZ_CHANNEL_ID` to the cohort channel's ID (and `GUILD_ID` to that
   server) → save.
3. Stop the bot (Ctrl+C) and re-run `python bot.py`.

Core 1 (`C:\quizbot\`) and Core 2 (`D:\cert-quiz-bot\`) are independent folders/apps — you can
run both at once (two terminal windows) if you want the cohort drilling both, or just retire
Core 1 when the class moves on.

---

## Known item still open

The question picker is memoryless (same as the Core 1 bot) — it can repeat before exhausting
the bank. With 28 questions posting daily that's slower to bite than Core 1's 20, but the fix
is still the one real code change on the roadmap, and it lives in one function that both bots
share.
