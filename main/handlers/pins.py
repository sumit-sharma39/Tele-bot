from telegram import Update
from telegram.ext import ContextTypes
from datetime import datetime
import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from utils.logger import log


# <------------------ check if admin or not ------------------>

async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.message.from_user.id
    chat_id = update.message.chat.id
    member = await context.bot.get_chat_member(chat_id, user_id)
    return member.status in ["administrator", "creator"]


# <------------------ pin messages ------------------>

async def pin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat
    admin = update.message.from_user

    if chat.type == "private":
        await update.message.reply_text("You need to use this command in a group.")
        return

    chat_info = await context.bot.get_chat(chat.id)
    all_can_pin = chat_info.permissions.can_pin_messages

    if not all_can_pin:
        if not await is_admin(update, context):
            await update.message.reply_text("Ask owner for Adminship.")
            return

    if not update.message.reply_to_message:
        await update.message.reply_text(
            "❌ Reply to a message to pin it.\n"
            "Usage: reply to a message + `/pin`",
            parse_mode="Markdown"
        )
        return

    silent = False
    if context.args and context.args[0].lower() == "silent":
        silent = True

    try:
        await context.bot.pin_chat_message(
            chat_id=chat.id,
            message_id=update.message.reply_to_message.message_id,
            disable_notification=silent
        )
        if silent:
            await update.message.reply_text("📌 Message pinned silently.")
        else:
            await update.message.reply_text("📌 Message pinned.")

        # ✅ log the pin
        await log(context,
            f"📌 *Pin Log*\n\n"
            f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
            f"🆔 Admin ID: `{admin.id}`\n"
            f"🏘 Group: {chat.title}\n"
            f"🔇 Silent: {'Yes' if silent else 'No'}\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

    except Exception as e:
        await update.message.reply_text(f"❌ Failed to pin: {e}")
        # ✅ log the failure
        await log(context,
            f"❌ *Pin Failed*\n\n"
            f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
            f"🏘 Group: {chat.title}\n"
            f"⚠️ Error: `{e}`\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )


# <------------------ unpin ------------------>

async def unpin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat
    admin = update.message.from_user

    if chat.type == "private":
        await update.message.reply_text("You need to use this command in a group.")
        return

    if not await is_admin(update, context):
        await update.message.reply_text("You need to be an ADMIN to use this command.")
        return

    if not update.message.reply_to_message:
        await update.message.reply_text("❌ Reply to a message to unpin it.")
        return

    try:
        await context.bot.unpin_chat_message(
            chat_id=chat.id,
            message_id=update.message.reply_to_message.message_id
        )
        await update.message.reply_text("📌 Message unpinned.")

        # ✅ log the unpin
        await log(context,
            f"📌 *Unpin Log*\n\n"
            f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
            f"🆔 Admin ID: `{admin.id}`\n"
            f"🏘 Group: {chat.title}\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

    except Exception as e:
        await update.message.reply_text(f"❌ Failed to unpin: {e}")
        # ✅ log the failure
        await log(context,
            f"❌ *Unpin Failed*\n\n"
            f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
            f"🏘 Group: {chat.title}\n"
            f"⚠️ Error: `{e}`\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )


# <------------------ unpin all ------------------>

async def unpin_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat
    admin = update.message.from_user

    if chat.type == "private":
        await update.message.reply_text("You need to use this command in a group.")
        return

    if not await is_admin(update, context):
        await update.message.reply_text("You need to be an ADMIN to use this command.")
        return

    try:
        await context.bot.unpin_all_chat_messages(chat_id=chat.id)
        await update.message.reply_text("📌 All messages unpinned.")

        # ✅ log the unpin all
        await log(context,
            f"📌 *Unpin All Log*\n\n"
            f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
            f"🆔 Admin ID: `{admin.id}`\n"
            f"🏘 Group: {chat.title}\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

    except Exception as e:
        await update.message.reply_text(f"❌ Failed to unpin all: {e}")
        # ✅ log the failure
        await log(context,
            f"❌ *Unpin All Failed*\n\n"
            f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
            f"🏘 Group: {chat.title}\n"
            f"⚠️ Error: `{e}`\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )