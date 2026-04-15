import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from datetime import datetime
from utils.logger import log
from utils.database import load_db, save_db

# ✅ max warnings before auto ban
MAX_WARNS = 3


def get_warns(chat_id: int, user_id: int) -> int:
    db = load_db()
    if "warns" not in db:
        db["warns"] = {}
    key = f"{chat_id}_{user_id}"
    return db["warns"].get(key, 0)


def add_warn(chat_id: int, user_id: int) -> int:
    db = load_db()
    if "warns" not in db:
        db["warns"] = {}
    key = f"{chat_id}_{user_id}"
    db["warns"][key] = db["warns"].get(key, 0) + 1
    save_db(db)
    return db["warns"][key]


def reset_warns(chat_id: int, user_id: int):
    db = load_db()
    if "warns" not in db:
        db["warns"] = {}
    key = f"{chat_id}_{user_id}"
    db["warns"][key] = 0
    save_db(db)


async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.message.from_user.id
    chat_id = update.message.chat.id
    member = await context.bot.get_chat_member(chat_id, user_id)
    return member.status in ["administrator", "creator"]


# <------------------ /warn ------------------>

async def warn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat
    admin = update.message.from_user

    if chat.type == "private":
        await update.message.reply_text("Use this command in a group.")
        return

    if not await is_admin(update, context):
        await update.message.reply_text("You need to be an ADMIN to warn users.")
        return

    if not update.message.reply_to_message:
        await update.message.reply_text("❌ Reply to a message to warn the user.")
        return

    target = update.message.reply_to_message.from_user

    # ✅ cant warn admins
    target_member = await context.bot.get_chat_member(chat.id, target.id)
    if target_member.status in ["administrator", "creator"]:
        await update.message.reply_text("❌ You can't warn an admin.")
        return

    # ✅ get reason if provided
    reason = " ".join(context.args) if context.args else "No reason provided"

    # ✅ add warn and get current count
    warn_count = add_warn(chat.id, target.id)

    if warn_count >= MAX_WARNS:
        # ✅ auto ban after max warns
        await context.bot.ban_chat_member(chat.id, target.id)
        reset_warns(chat.id, target.id)
        await update.message.reply_text(
            f"⛔ {target.first_name} has reached {MAX_WARNS} warnings and has been banned!"
        )
        await log(context,
            f"⛔ *Auto Ban Log*\n\n"
            f"👤 Banned: [{target.first_name}](tg://user?id={target.id})\n"
            f"🆔 User ID: `{target.id}`\n"
            f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
            f"📝 Reason: {reason}\n"
            f"🏘 Group: {chat.title}\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
    else:
        keyboard = [[InlineKeyboardButton("🗑 Remove Warn", callback_data=f"removewarn_{target.id}")]]
        await update.message.reply_text(
            f"⚠️ {target.first_name} has been warned!\n"
            f"📝 Reason: {reason}\n"
            f"⚠️ Warnings: {warn_count}/{MAX_WARNS}",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        await log(context,
            f"⚠️ *Warn Log*\n\n"
            f"👤 Warned: [{target.first_name}](tg://user?id={target.id})\n"
            f"🆔 User ID: `{target.id}`\n"
            f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
            f"📝 Reason: {reason}\n"
            f"⚠️ Warnings: {warn_count}/{MAX_WARNS}\n"
            f"🏘 Group: {chat.title}\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )


# <------------------ /warns — check warns of a user ------------------>

async def warns(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat

    if chat.type == "private":
        await update.message.reply_text("Use this command in a group.")
        return

    if update.message.reply_to_message:
        target = update.message.reply_to_message.from_user
    else:
        target = update.message.from_user

    warn_count = get_warns(chat.id, target.id)
    await update.message.reply_text(
        f"⚠️ {target.first_name} has {warn_count}/{MAX_WARNS} warnings."
    )


# <------------------ /resetwarns ------------------>

async def resetwarns(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat
    admin = update.message.from_user

    if chat.type == "private":
        await update.message.reply_text("Use this command in a group.")
        return

    if not await is_admin(update, context):
        await update.message.reply_text("You need to be an ADMIN to reset warns.")
        return

    if not update.message.reply_to_message:
        await update.message.reply_text("❌ Reply to a message to reset warns.")
        return

    target = update.message.reply_to_message.from_user
    reset_warns(chat.id, target.id)

    await update.message.reply_text(f"✅ Warnings for {target.first_name} have been reset.")
    await log(context,
        f"🔄 *Reset Warns Log*\n\n"
        f"👤 User: [{target.first_name}](tg://user?id={target.id})\n"
        f"👮 By: [{admin.first_name}](tg://user?id={admin.id})\n"
        f"🏘 Group: {chat.title}\n"
        f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )


# <------------------ remove warn button callback ------------------>

async def remove_warn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    # ✅ check if the one clicking is an admin
    chat = query.message.chat
    user_id = query.from_user.id
    member = await context.bot.get_chat_member(chat.id, user_id)

    if member.status not in ["administrator", "creator"]:
        await query.answer("❌ Only admins can remove warnings!", show_alert=True)
        return

    # ✅ get target user ID from callback data
    target_id = int(query.data.split("_")[1])
    reset_warns(chat.id, target_id)

    await query.edit_message_text("✅ Warning has been removed.")