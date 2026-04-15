from telegram import Update
from telegram.ext import ContextTypes
from datetime import datetime, timedelta
import re
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from utils.logger import log

async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.message.from_user.id
    chat_id = update.message.chat.id
    member = await context.bot.get_chat_member(chat_id, user_id)
    return member.status in ["administrator", "creator"]


async def kick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat

    if chat.type == "private":
        await update.message.reply_text("You need to use this command in a group.")
        return

    if not await is_admin(update, context):
        await update.message.reply_text("Ask owner for Adminship.")
        return

    user_kick = None
    duration = None

    if update.message.reply_to_message:
        user_ban = update.message.reply_to_message.from_user
        if context.args:
            duration = parse_duration(context.args[0])

    elif context.args:
        username_or_id = context.args[0]

        try:
            if username_or_id.startswith("@"):
                user_kick = await context.bot.get_chat(username_or_id)
            else:
                user_kick = await context.bot.get_chat(int(username_or_id))
        except Exception:
            await update.message.reply_text("Skill issue? \nUser dont exist.")
            return

    else:
        await update.message.reply_text(
            "Major skill issue now learn:"
            "• Reply to a message: `/kick`\n"
            "• By username: `/kick @username`",
            parse_mode="Markdown"
        )
        return  

    # check if user_ban was found
    if not user_kick:
        await update.message.reply_text("Could not find the user.")
        return

    # prevent banning admins
    target_member = await context.bot.get_chat_member(chat.id, user_kick.id)
    if target_member.status in ["administrator", "creator"]:
        await update.message.reply_text("Nice try but not enough. ")
        return

    try:
            await context.bot.ban_chat_member(chat.id, user_kick.id)  
            await context.bot.unban_chat_member(chat.id  , user_kick.id)
            await update.message.reply_text(
                f"✅ {user_kick.first_name} has been  molested and Kicked out of group."
            )

            await log(context,
            f"👢 *Kick Log*\n\n"
            f"👤 Kicked: [{user_kick.first_name}](tg://user?id={user_kick.id})\n"
            f"🆔 User ID: `{user_kick.id}`\n"
            f"👮 By: [{update.message.from_user.first_name}](tg://user?id={update.message.from_user.id})\n"
            f"🏘 Group: {update.message.chat.title}\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            )
        
    except Exception as e:
        await update.message.reply_text(f"❌ Failed to kick: {e}")

