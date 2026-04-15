import time
import os
import sys
from telegram import Update
from telegram.ext import ContextTypes
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from utils.database import get_stats

START_TIME = time.time()


def get_allowed_users():
    allowed = os.getenv("ALLOWED_USERS", "")
    return [int(uid.strip()) for uid in allowed.split(",") if uid.strip()]

def get_uptime():
    seconds = int(time.time() - START_TIME)
    days    = seconds // 86400
    hours   = (seconds % 86400) // 3600
    minutes = (seconds % 3600) // 60
    secs    = seconds % 60
    return f"{days}d {hours}h {minutes}m {secs}s"


async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id

    if user_id not in get_allowed_users():
        await update.message.reply_text("NO.")
        return

    start = time.time()
    msg = await update.message.reply_text("🏓 Pinging...")
    speed = (time.time() - start) * 1000

    stats = get_stats()
    uptime = get_uptime()

    await msg.edit_text(
        f"🤖 *Bot Stats*\n\n"
        f"🟢 Status: Online\n"
        f"⚡ Speed: `{speed:.2f}ms`\n"
        f"⏱ Uptime: `{uptime}`\n\n"
        f"👥 Total Users: `{stats['total_users']}`\n"
        f"💬 DM Users: `{stats['dm_users']}`\n"
        f"🏘 Groups: `{stats['groups']}`",
        parse_mode="Markdown"
    )