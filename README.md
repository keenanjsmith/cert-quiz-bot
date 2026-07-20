# Daily Cert Quiz Bot

> A self-hosted Discord bot that posts one certification practice question per day to a study
> cohort, hides everyone's answer until a nightly reveal, and tracks a running leaderboard.
> The question bank is swappable — the engine doesn't care which exam it's loaded with.

**Currently loaded:** CompTIA A+ Core 2 (220-1202) — 28 questions across all four domains
**Built for:** the MyComputerCareer ITSA cohort I admin on Discord

![The bot posting the daily question](docs/images/06-question-posted.png)

---

## Why I built this

I took initiative to solve a problem my classmates and I had: studying alone is easy to skip,
and recall practice is what actually makes information stick. So I built something that shows up
whether or not anybody feels like studying that day.

The method is the point. Getting reps in — answering one question at a time, at random, across
any objective — is how I built the confidence that got me through A+ Core 1. It's doable for
anyone. There's no excuse for not being able to answer **one question a day** on a random
objective for whatever certification you're chasing. That's the whole bar. One.

It's built as an engine, not as an A+ tool. The bot logic doesn't know or care what's in the
question bank. Swap the JSON and it's a different exam. That matters because A+ isn't the last
one — **AZ-900, AI-900, Linux Essentials, Network+, and Security+** are all coming, and I'm not
rebuilding a bot each time. The code stays. The bank changes.

We run one question a day. That's a deliberate choice: the cohort is most responsive first
thing in the morning, before work swallows the day, and one question clears the bar without
becoming noise.

---

## How this was built — read this first

**I did not write the Python. Claude (Anthropic's AI) did, to my specification.** I'm not going
to pretend otherwise, and I'm not embarrassed by it.

| Mine | AI's |
|---|---|
| The idea, and the study methodology behind it | The Python implementation |
| The spec: one/day, hidden answers, nightly reveal, weighted toward weak domains, leaderboard | Translating that spec into `discord.py` |
| The engine-vs-bank architecture decision | The SQLite schema |
| Deployment, configuration, and operating it live for a real cohort | — |
| Troubleshooting the install until it ran | — |
| The question bank content, sourced from the official exam objectives | — |
| Ongoing maintenance and each new exam's bank | — |

I'm a career-changer moving into IT, not a software engineer. What this project demonstrates
isn't that I can write `discord.py` from memory. It's that I can identify a real problem,
specify a solution precisely enough that it gets built correctly, stand it up, run it for real
users, and keep it running. If you want the line-by-line of how the code works, take it to any
AI and ask — that's a fair use of these tools, and it's how I'd answer that question myself.

---

## What it does

- Posts one question to the cohort channel every morning
- Answers are **A/B/C/D buttons** — one tap, works from a phone
- Every response is **ephemeral**: you see your own confirmation, nobody sees anyone else's
  answer, so the first answer doesn't anchor everyone
- **One answer per person per day**, enforced by the database, not just the UI
- A nightly reveal posts the correct answer with an explanation and tallies who got it
- `/leaderboard` for all-time standings, `/mystats` for your own hit rate
- Selection is **weighted toward the heavier exam domains**

---

## Screenshots

**The daily question and its answer buttons:**

![Question posted](docs/images/06-question-posted.png)

**Your answer is locked in privately — nobody else sees what you picked:**

![Locked in](docs/images/07-locked-in.png)

**The nightly reveal, with explanation and results:**

![Answer reveal](docs/images/08-reveal.png)

**The leaderboard and personal stats:**

![Leaderboard](docs/images/09-leaderboard.png)
![My stats](docs/images/10-mystats.png)

---

## Architecture

A single Python process holds a persistent WebSocket to the Discord gateway. Two scheduled task
loops (post in the morning, reveal at night) and a button-interaction handler. Answers are
scored at click time and written to SQLite. No web server, no cloud, no external database.

```
   Discord Gateway ──WebSocket──► bot.py
                                    │
       ┌────────────────────────────┼────────────────────────────┐
   tasks.loop (morning)      QuizView buttons             tasks.loop (night)
     post_question           (persistent)                  reveal_answer
       │                          │                              │
       └──────────────────────────┼──────────────────────────────┘
                                  ▼
                               quiz.db
                          (active_quiz, responses)
                                  ▲
                            questions.json
                    (the swappable bank — the only file
                     that changes between certifications)
```

**No privileged gateway intents.** Everything is slash commands and button interactions, so the
bot never reads message content. Least privilege by design.

---

## Setup

Full step-by-step, including the Discord Developer Portal, is in
[docs/CORE2-BUILD-RUNBOOK.md](docs/CORE2-BUILD-RUNBOOK.md).

Quick version:

```
git clone https://github.com/keenanjsmith/cert-quiz-bot.git
cd cert-quiz-bot
pip install -r requirements.txt
copy .env.example .env      REM then fill in DISCORD_TOKEN, GUILD_ID, QUIZ_CHANNEL_ID
```

Then double-click **start.bat**, or run `python bot.py`.

---

## Known limitations

Honest list.

**Question selection is memoryless.** It picks from the full bank each day without excluding
recently-asked questions, so repeats can occur before the bank is exhausted. This is the next
thing on the roadmap and it lives in one function.

**Uptime depends on the host staying awake.** The scheduler only fires while the process is
alive. Running it free and local means the machine stays on and the launcher window stays open.
A cheap always-on VPS under systemd would remove this entirely — a deliberate cost tradeoff, not
an oversight.

---

## Roadmap

- [ ] Exclude recently-asked questions from selection
- [ ] AZ-900 / AI-900 / Linux Essentials / Network+ / Security+ banks (engine unchanged)

---

## License

MIT — see [LICENSE](LICENSE).
