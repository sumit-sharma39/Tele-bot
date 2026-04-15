import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from telegram import Update
from telegram.ext import ContextTypes
from utils.logger import log
from datetime import datetime


async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.message.from_user.id
    chat_id = update.message.chat.id
    member = await context.bot.get_chat_member(chat_id, user_id)
    return member.status in ["administrator", "creator"]


# <------------------ @all — tag all admins ------------------>

async def tagall(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat
    sender = update.message.from_user

    if chat.type == "private":
        await update.message.reply_text("Use this in a group.")
        return

    if not await is_admin(update, context):
        await update.message.reply_text("❌ Only admins can use @all.")
        return

    # ✅ get all admins of the group
    admins = await context.bot.get_chat_administrators(chat.id)

    # ✅ build mention list — skip bots
    mentions = []
    for admin in admins:
        if not admin.user.is_bot:
            mentions.append(f"[{admin.user.first_name}](tg://user?id={admin.user.id})")

    if not mentions:
        await update.message.reply_text("No admins found.")
        return

    # ✅ get message if provided
    message = " ".join(context.args) if context.args else "📢 Attention!"

    # ✅ send in chunks of 10 to avoid too long messages
    chunk_size = 10
    for i in range(0, len(mentions), chunk_size):
        chunk = mentions[i:i + chunk_size]
        await update.message.reply_text(
            f"📢 {message}\n\n" + " ".join(chunk),
            parse_mode="Markdown"
        )

    await log(context,
        f"📢 *Tag All Log*\n\n"
        f"👮 By: [{sender.first_name}](tg://user?id={sender.id})\n"
        f"💬 Message: {message}\n"
        f"🏘 Group: {chat.title}\n"
        f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )