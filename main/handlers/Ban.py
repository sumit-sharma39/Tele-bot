from telegram import Update
from telegram.ext import ContextTypes
from datetime import datetime, timedelta
import re
import os
import sys

# ✅ fix — sys.path.append MUST come before any utils imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from utils.logger import log
from utils.database import get_cached_user_id  # ✅ now works — path is set first


# <------------------ check if admin or not ------------------>

async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.message.from_user.id
    chat_id = update.message.chat.id
    member = await context.bot.get_chat_member(chat_id, user_id)
    return member.status in ["administrator", "creator"]


# <------------------ get user ------------------>

async def get_user(update, context, username_or_id):
    chat_id = update.message.chat.id
    try:
        # ✅ Method 1 — numeric ID, always works
        if str(username_or_id).lstrip("-").isdigit():
            member = await context.bot.get_chat_member(chat_id, int(username_or_id))
            return member.user

        # ✅ Method 2 — username lookup
        if str(username_or_id).startswith("@"):
            username = username_or_id.lstrip("@")

            # ✅ step 1 — check local cache first (most reliable for group members)
            cached_id = get_cached_user_id(username)
            if cached_id:
                try:
                    member = await context.bot.get_chat_member(chat_id, cached_id)
                    return member.user
                except Exception:
                    pass  # not in group but cached, try next method

            # ✅ step 2 — try resolving via Telegram API
            try:
                chat_obj = await context.bot.get_chat(f"@{username}")
                member = await context.bot.get_chat_member(chat_id, chat_obj.id)
                return member.user
            except Exception:
                pass  # in group check failed, try returning chat_obj directly

            # ✅ step 3 — return chat_obj even if not in group so ban can proceed
            try:
                chat_obj = await context.bot.get_chat(f"@{username}")
                return chat_obj
            except Exception:
                pass

    except Exception:
        pass

    return None  # all methods failed


# <------------------ ban ------------------>

async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat
    admin = update.message.from_user

    if chat.type == "private":
        await update.message.reply_text("You need to use this command in a group.")
        return

    if not await is_admin(update, context):
        await update.message.reply_text("You need to be an ADMIN to use this command.")
        return

    user_ban = None
    duration = None

    # ✅ Method 1 — reply to a message to ban
    if update.message.reply_to_message:
        user_ban = update.message.reply_to_message.from_user
        if context.args:
            duration = parse_duration(context.args[0])

    # ✅ Method 2 — by username or numeric ID
    elif context.args:
        username_or_id = context.args[0]

        if len(context.args) > 1:
            duration = parse_duration(context.args[1])

        user_ban = await get_user(update, context, username_or_id)

        if not user_ban:
            await update.message.reply_text(
                "❌ User not found.\n\n"
                "💡 Tips:\n"
                "• Reply to one of their messages with `/ban` — most reliable ✅\n"
                "• Use their numeric ID: `/ban 123456789`\n"
                "• Username only works if they have a public username\n\n"
                "To get someone's ID forward their message to @userinfobot",
                parse_mode="Markdown"
            )
            await log(context,
            f"🔨 *error: Ban Log*\n\n"
            f"👤 Banned: [{user_ban.first_name}](tg://user?id={user_ban.id})\n"
            f"🆔 User ID: `{user_ban.id}`\n"
            f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
            f"🏘 Group: {chat.title}\n"
            f"⏱ Duration: {context.args[-1] if duration else 'Permanent'}\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
            return

    else:
        await update.message.reply_text(
            "❌ Usage:\n"
            "• Reply to a message: `/ban` or `/ban 1h`\n"
            "• By username: `/ban @username` or `/ban @username 1h`\n"
            "• By user ID: `/ban 123456789`",
            parse_mode="Markdown"
        )
        return

    if not user_ban:
        await update.message.reply_text("❌ Could not find the user.")
        return

    # ✅ prevent banning admins
    target_member = await context.bot.get_chat_member(chat.id, user_ban.id)
    if target_member.status in ["administrator", "creator"]:
        await update.message.reply_text("❌ You can't ban an admin.")
        return

    try:
        if duration:
            until = datetime.now() + timedelta(seconds=duration)
            await context.bot.ban_chat_member(chat.id, user_ban.id, until_date=until)
            await update.message.reply_text(
                f"✅ {user_ban.first_name} has been banned for {context.args[-1]}."
            )
        else:
            await context.bot.ban_chat_member(chat.id, user_ban.id)
            await update.message.reply_text(
                f"✅ {user_ban.first_name} has been permanently banned."
            )

        await log(context,
            f"🔨 *Ban Log*\n\n"
            f"👤 Banned: [{user_ban.first_name}](tg://user?id={user_ban.id})\n"
            f"🆔 User ID: `{user_ban.id}`\n"
            f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
            f"🏘 Group: {chat.title}\n"
            f"⏱ Duration: {context.args[-1] if duration else 'Permanent'}\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

    except Exception as e:
        await update.message.reply_text(f"❌ Failed to ban: {e}")
        await log(context,
            f"❌ *Ban Failed*\n\n"
            f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
            f"🏘 Group: {chat.title}\n"
            f"⚠️ Error: `{e}`\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )


# <------------------ unban ------------------>

async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat
    admin = update.message.from_user

    if chat.type == "private":
        await update.message.reply_text("You need to use this command in a group.")
        return

    if not await is_admin(update, context):
        await update.message.reply_text("You need to be an ADMIN to use this command.")
        return

    user_unban = None

    if update.message.reply_to_message:
        user_unban = update.message.reply_to_message.from_user

    elif context.args:
        username_or_id = context.args[0]
        user_unban = await get_user(update, context, username_or_id)

        if not user_unban:
            await update.message.reply_text(
                "❌ User not found.\n\n"
                "💡 Tips:\n"
                "• Use their numeric ID: `/unban 123456789`\n"
                "• To get someone's ID forward their message to @userinfobot",
                parse_mode="Markdown"
            )
            await log(context,
            f"✅ *cant unban Log*\n\n"
            f"👤 Unbanned: [{user_unban.first_name}](tg://user?id={user_unban.id})\n"
            f"🆔 User ID: `{user_unban.id}`\n"
            f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
            f"🏘 Group: {chat.title}\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
            return

    else:
        await update.message.reply_text(
            "❌ Usage:\n"
            "• Reply to a message: `/unban`\n"
            "• By username: `/unban @username`\n"
            "• By user ID: `/unban 123456789`",
            parse_mode="Markdown"
        )
        return

    if not user_unban:
        await update.message.reply_text("❌ Could not find the user.")
        return

    try:
        member = await context.bot.get_chat_member(chat.id, user_unban.id)
        if member.status != "kicked":
            await update.message.reply_text(f"❌ {user_unban.first_name} is not banned.")
            return
    except Exception:
        pass

    try:
        await context.bot.unban_chat_member(
            chat_id=chat.id,
            user_id=user_unban.id,
            only_if_banned=True
        )
        await update.message.reply_text(
            f"✅ {user_unban.first_name} has been unbanned and can rejoin the group."
        )

        await log(context,
            f"✅ *Unban Log*\n\n"
            f"👤 Unbanned: [{user_unban.first_name}](tg://user?id={user_unban.id})\n"
            f"🆔 User ID: `{user_unban.id}`\n"
            f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
            f"🏘 Group: {chat.title}\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

    except Exception as e:
        await update.message.reply_text(f"❌ Failed to unban: {e}")
        await log(context,
            f"❌ *Unban Failed*\n\n"
            f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
            f"🏘 Group: {chat.title}\n"
            f"⚠️ Error: `{e}`\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )


# <------------------ parse duration helper ------------------>

def parse_duration(duration_str: str):
    match = re.match(r"(\d+)([smhd])", duration_str.lower())
    if not match:
        return None
    value, unit = int(match.group(1)), match.group(2)
    multipliers = {"s": 1, "m": 60, "h": 3600, "d": 86400}
    return value * multipliers[unit]