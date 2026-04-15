from telegram import Update
from telegram.ext import ContextTypes
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from utils.logger import log

async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat

    # ✅ get target user
    if update.message.reply_to_message:
        # Method 1 — reply to a message
        target = update.message.reply_to_message.from_user

    elif context.args:
        # Method 2 — by username or ID
        username_or_id = context.args[0]
        try:
            if username_or_id.startswith("@"):
                chat_info = await context.bot.get_chat(username_or_id)
            else:
                chat_info = await context.bot.get_chat(int(username_or_id))
            target = chat_info
        except Exception:
            await update.message.reply_text("❌ User not found.")
            return

    else:
        # Method 3 — no args, show info of the person who sent the command
        target = update.message.from_user

    # ✅ get member status in group
    status = "N/A"
    if chat.type in ["group", "supergroup"]:
        try:
            member = await context.bot.get_chat_member(chat.id, target.id)
            status_map = {
                "creator":       "👑 Owner",
                "administrator": "⭐ Admin",
                "member":        "👤 Member",
                "restricted":    "🚫 Restricted",
                "left":          "🚪 Left",
                "kicked":        "❌ Banned"
            }
            status = status_map.get(member.status, member.status)
        except Exception:
            status = "Not in this group"

    # ✅ build username line
    username = f"@{target.username}" if target.username else "No username"

    # ✅ build name line
    full_name = target.first_name
    if hasattr(target, "last_name") and target.last_name:
        full_name += f" {target.last_name}"

    # ✅ check if premium
    is_premium = "✅ Yes" if getattr(target, "is_premium", False) else "❌ No"

    # ✅ check if bot
    is_bot = "🤖 Yes" if target.is_bot else "👤 No"

    # ✅ profile link
    profile_link = f"tg://user?id={target.id}"

    await update.message.reply_text(
        f"👤 *User Info*\n\n"
        f"📛 Name: [{full_name}]({profile_link})\n"
        f"🔖 Username: {username}\n"
        f"🆔 User ID: `{target.id}`\n"
        f"🤖 Bot: {is_bot}\n"
        f"⭐ Premium: {is_premium}\n"
        f"📊 Status: {status}\n"
        f"🌐 Language: {getattr(target, 'language_code', 'N/A')}",
        parse_mode="Markdown",
        disable_web_page_preview=True
    )
    await log(context,
            f"👢 *info Log*\n\n"
            f"🆔 User ID: `{user_kick.id}`\n"
            f"👮 By: [{update.message.from_user.first_name}](tg://user?id={update.message.from_user.id})\n"
            f"🏘 Group: {update.message.chat.title}\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            )