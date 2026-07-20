"""
CompTIA A+ Core 2 daily quiz bot.

Posts one question a day with A/B/C/D buttons, records each member's answer
(hidden from others), reveals the answer at a set time, and tracks a leaderboard.

Setup lives at the bottom of the file / in the README. You need three env vars:
  DISCORD_TOKEN     - your bot token
  QUIZ_CHANNEL_ID   - the channel ID where the quiz is posted
  GUILD_ID          - your server ID (makes slash commands sync instantly)
"""

import os
import json
import random
import sqlite3
import datetime
from zoneinfo import ZoneInfo

import discord
from discord import app_commands
from discord.ext import tasks
from dotenv import load_dotenv

# ----------------------------- CONFIG ---------------------------------------
# Reads .env from the working directory if present. Real environment variables
# still take precedence, so the PowerShell $env: method also keeps working.
load_dotenv()

TOKEN = os.environ["DISCORD_TOKEN"]
CHANNEL_ID = int(os.environ.get("QUIZ_CHANNEL_ID", "0"))
GUILD_ID = int(os.environ.get("GUILD_ID", "0"))

TZ = ZoneInfo("America/Chicago")                      # your timezone (CDT/CST)
POST_TIME = datetime.time(hour=9, minute=0, tzinfo=TZ)     # daily question posts
REVEAL_TIME = datetime.time(hour=20, minute=0, tzinfo=TZ)  # daily answer reveal

DB_PATH = "quiz.db"
QUESTIONS_PATH = "questions.json"

# Weight the random pick toward your weak domains. Higher = more likely.
# Defaults mirror the Core 2 exam weighting (OS 28%, Sec 28%, SW-TS 23%, Ops 21%).
DOMAIN_WEIGHTS = {
    "Operating Systems": 4,
    "Security": 4,
    "Software Troubleshooting": 3,
    "Operational Procedures": 3,
}
# ----------------------------------------------------------------------------


def load_questions():
    with open(QUESTIONS_PATH, "r", encoding="utf-8") as f:
        return {q["id"]: q for q in json.load(f)}


QUESTIONS = load_questions()


# ------------------------------ DATABASE ------------------------------------
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS active_quiz (
                quiz_date   TEXT PRIMARY KEY,
                question_id TEXT NOT NULL,
                message_id  INTEGER,
                revealed    INTEGER DEFAULT 0
            )""")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS responses (
                user_id     INTEGER NOT NULL,
                quiz_date   TEXT NOT NULL,
                question_id TEXT NOT NULL,
                choice      TEXT NOT NULL,
                correct     INTEGER NOT NULL,
                PRIMARY KEY (user_id, quiz_date)
            )""")


def today_key():
    return datetime.datetime.now(TZ).date().isoformat()


def get_active(date=None):
    date = date or today_key()
    with db() as conn:
        return conn.execute(
            "SELECT * FROM active_quiz WHERE quiz_date = ?", (date,)
        ).fetchone()


def weighted_question_id():
    ids, weights = [], []
    for qid, q in QUESTIONS.items():
        ids.append(qid)
        weights.append(DOMAIN_WEIGHTS.get(q["domain"], 1))
    return random.choices(ids, weights=weights, k=1)[0]


# ------------------------------ DISCORD UI ----------------------------------
class QuizButton(discord.ui.Button):
    def __init__(self, letter: str):
        super().__init__(
            label=letter,
            style=discord.ButtonStyle.primary,
            custom_id=f"quiz:{letter}",
        )
        self.letter = letter

    async def callback(self, interaction: discord.Interaction):
        active = get_active()
        if not active or active["revealed"]:
            await interaction.response.send_message(
                "There's no open question right now.", ephemeral=True
            )
            return

        with db() as conn:
            already = conn.execute(
                "SELECT 1 FROM responses WHERE user_id = ? AND quiz_date = ?",
                (interaction.user.id, active["quiz_date"]),
            ).fetchone()
            if already:
                await interaction.response.send_message(
                    "You've already locked in an answer for today. \U0001F512",
                    ephemeral=True,
                )
                return

            q = QUESTIONS[active["question_id"]]
            correct = 1 if self.letter == q["answer"] else 0
            conn.execute(
                "INSERT INTO responses VALUES (?, ?, ?, ?, ?)",
                (interaction.user.id, active["quiz_date"],
                 active["question_id"], self.letter, correct),
            )

        await interaction.response.send_message(
            f"Locked in **{self.letter}**. Result reveals tonight. \u2705",
            ephemeral=True,
        )


class QuizView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)   # persistent across restarts
        for letter in ("A", "B", "C", "D"):
            self.add_item(QuizButton(letter))


def question_embed(q):
    opts = "\n".join(f"**{k}.** {v}" for k, v in q["options"].items())
    embed = discord.Embed(
        title="\U0001F4DA CompTIA A+ Core 2 \u2014 Daily Question",
        description=f"**{q['question']}**\n\n{opts}",
        color=0x2F81F7,
    )
    embed.set_footer(text=f"Domain: {q['domain']}  \u2022  Answer reveals tonight")
    return embed


# ------------------------------ BOT CORE ------------------------------------
class QuizBot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        self.add_view(QuizView())  # re-register persistent buttons
        if GUILD_ID:
            guild = discord.Object(id=GUILD_ID)
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()
        post_question.start()
        reveal_answer.start()

    async def on_ready(self):
        print(f"Logged in as {self.user} \u2014 {len(QUESTIONS)} questions loaded.")


bot = QuizBot()


async def do_post(force=False):
    channel = bot.get_channel(CHANNEL_ID)
    if channel is None:
        print("Quiz channel not found. Check QUIZ_CHANNEL_ID.")
        return
    date = today_key()
    if get_active(date) and not force:
        return  # already posted today

    qid = weighted_question_id()
    q = QUESTIONS[qid]
    msg = await channel.send(embed=question_embed(q), view=QuizView())
    with db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO active_quiz VALUES (?, ?, ?, 0)",
            (date, qid, msg.id),
        )


async def do_reveal():
    channel = bot.get_channel(CHANNEL_ID)
    active = get_active()
    if channel is None or not active or active["revealed"]:
        return

    q = QUESTIONS[active["question_id"]]
    with db() as conn:
        rows = conn.execute(
            "SELECT user_id, correct FROM responses WHERE quiz_date = ?",
            (active["quiz_date"],),
        ).fetchall()
        conn.execute(
            "UPDATE active_quiz SET revealed = 1 WHERE quiz_date = ?",
            (active["quiz_date"],),
        )

    winners = [f"<@{r['user_id']}>" for r in rows if r["correct"]]
    total = len(rows)
    embed = discord.Embed(
        title="\u2705 Answer Reveal",
        description=(
            f"**{q['question']}**\n\n"
            f"Correct answer: **{q['answer']}. {q['options'][q['answer']]}**\n\n"
            f"{q['explanation']}"
        ),
        color=0x3FB950,
    )
    tally = f"{len(winners)}/{total} got it right." if total else "No one answered today."
    if winners:
        tally += "\n" + ", ".join(winners)
    embed.add_field(name="Results", value=tally, inline=False)
    await channel.send(embed=embed)


@tasks.loop(time=POST_TIME)
async def post_question():
    await do_post()


@tasks.loop(time=REVEAL_TIME)
async def reveal_answer():
    await do_reveal()


for _loop in (post_question, reveal_answer):
    @_loop.before_loop
    async def _wait(loop=_loop):
        await bot.wait_until_ready()


# ------------------------------ COMMANDS ------------------------------------
@bot.tree.command(description="Force-post today's question now (admin/testing).")
async def quiz(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    await do_post(force=True)
    await interaction.followup.send("Posted a question.", ephemeral=True)


@bot.tree.command(description="Reveal today's answer now (admin/testing).")
async def reveal(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    await do_reveal()
    await interaction.followup.send("Revealed.", ephemeral=True)


@bot.tree.command(description="Show the all-time leaderboard.")
async def leaderboard(interaction: discord.Interaction):
    with db() as conn:
        rows = conn.execute("""
            SELECT user_id,
                   SUM(correct) AS score,
                   COUNT(*)     AS answered
            FROM responses
            GROUP BY user_id
            ORDER BY score DESC, answered ASC
            LIMIT 15
        """).fetchall()
    if not rows:
        await interaction.response.send_message("No scores yet.", ephemeral=True)
        return
    lines = [
        f"**{i}.** <@{r['user_id']}> \u2014 {r['score']}/{r['answered']} correct"
        for i, r in enumerate(rows, 1)
    ]
    embed = discord.Embed(
        title="\U0001F3C6 A+ Core 2 Leaderboard",
        description="\n".join(lines),
        color=0xE3B341,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(description="Show your own stats.")
async def mystats(interaction: discord.Interaction):
    with db() as conn:
        row = conn.execute(
            "SELECT SUM(correct) AS score, COUNT(*) AS answered "
            "FROM responses WHERE user_id = ?",
            (interaction.user.id,),
        ).fetchone()
    score = row["score"] or 0
    answered = row["answered"] or 0
    pct = f"{(score / answered * 100):.0f}%" if answered else "n/a"
    await interaction.response.send_message(
        f"You've answered **{answered}** questions and gotten **{score}** right ({pct}).",
        ephemeral=True,
    )


if __name__ == "__main__":
    init_db()
    bot.run(TOKEN)
