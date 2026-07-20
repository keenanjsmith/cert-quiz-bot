# GitHub push runbook

Getting `D:\cert-quiz-bot\` onto GitHub as its own repo. ~5-10 min.

The repo will be **cert-quiz-bot** (the engine name — Core 2 is the bank it's loaded with now).
Do NOT put this in your profile repo (keenanjsmith/keenanjsmith). This is a standalone repo.

---

## Before you push — organize the screenshots (2 min)

Your 10 PNGs need to live in `docs\images\`. Move them there now if they aren't already:

```
D:\cert-quiz-bot\docs\images\
    01-new-application.png
    02-bot-token.png
    03-oauth2-url.png
    04-copy-server-id.png
    05-running.png
    06-question-posted.png
    07-locked-in.png
    08-reveal.png
    09-leaderboard.png
    10-mystats.png
```

(The README that ships in this folder already references these filenames, so if they match,
they wire up automatically.)

---

## Step 1 — Prerequisites

- Git installed. Check in PowerShell: `git --version`. If "not recognized," install from
  https://git-scm.com/download/win first, then reopen PowerShell.
- A GitHub account (keenanjsmith).

---

## Step 2 — Initialize the repo locally

Open a terminal in `D:\cert-quiz-bot\`:

```
cd D:\cert-quiz-bot
git init
git add .
git status
```

## Step 3 — READ THE STATUS. This is the safety gate.

Look at the list `git status` prints under "Changes to be committed."

**These SHOULD appear:**
- bot.py
- questions.json
- requirements.txt
- start.bat
- .env.example
- .gitignore
- README.md
- docs/ (the runbooks + your 10 images)

**These must NOT appear anywhere in the list:**
- `.env`         ← your real token
- `.env.txt`     ← the mis-saved one, if it's still around
- `quiz.db`      ← classmates' IDs and scores

If `.env`, `.env.txt`, or `quiz.db` show up: STOP. Do not commit. The `.gitignore` didn't catch
them — paste your `git status` output to Claude and fix it before going further. A token pushed
even once must be reset.

If the list is clean, continue.

## Step 4 — Commit

```
git commit -m "A+ Core 2 quiz bot: engine + 220-1202 bank, launcher, docs, screenshots"
```

## Step 5 — Create the empty repo on GitHub

1. github.com → **+** (top right) → **New repository**
2. Name: **cert-quiz-bot**
3. **Public**
4. Do NOT check "Add a README," ".gitignore," or "license" — you already have them.
5. **Create repository**

## Step 6 — Connect and push

GitHub shows you these commands on the new empty repo page (with your exact URL). It's:

```
git remote add origin https://github.com/keenanjsmith/cert-quiz-bot.git
git branch -M main
git push -u origin main
```

It'll prompt for authentication — a browser sign-in window or a Personal Access Token. Follow
the prompt through.

Repo's live. Refresh the GitHub page and your README renders with the screenshots.

---

## After it's up

- Link to it from your profile README (keenanjsmith/keenanjsmith) if you want it featured.
- The `.env` on your machine keeps working locally — it just never travels to GitHub.
- Future changes: `git add .` → `git commit -m "..."` → `git push`.
