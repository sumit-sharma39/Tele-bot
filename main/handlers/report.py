import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from utils.logger import log
from datetime import datetime


# <------------------ /report — report a message to admins ------------------>

async def report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat
    reporter = update.message.from_user

    if chat.type == "private":
        await update.message.reply_text("Use this command in a group.")
        return

    if not update.message.reply_to_message:
        await update.message.reply_text(
            "❌ Reply to a message to report it.\n"
            "Usage: reply to a message + `/report reason`",
            parse_mode="Markdown"
        )
        return

    reported_user = update.message.reply_to_message.from_user
    reason = " ".join(context.args) if context.args else "No reason provided"

    # ✅ cant report admins
    target_member = await context.bot.get_chat_member(chat.id, reported_user.id)
    if target_member.status in ["administrator", "creator"]:
        await update.message.reply_text("❌ You can't report an admin.")
        return

    # ✅ get all admins to notify them
    admins = await context.bot.get_chat_administrators(chat.id)
    admin_mentions = " ".join([
        f"[{a.user.first_name}](tg://user?id={a.user.id})"
        for a in admins if not a.user.is_bot
    ])

    # ✅ buttons for admins to take action
    keyboard = [
        [
            InlineKeyboardButton("🔨 Ban", callback_data=f"report_ban_{reported_user.id}"),
            InlineKeyboardButton("👢 Kick", callback_data=f"report_kick_{reported_user.id}")
        ],
        [
            InlineKeyboardButton("⚠️ Warn", callback_data=f"report_warn_{reported_user.id}"),
            InlineKeyboardButton("✅ Dismiss", callback_data=f"report_dismiss_{reported_user.id}")
        ]
    ]

    await update.message.reply_text(
        f"🚨 *Report*\n\n"
        f"👤 Reported: [{reported_user.first_name}](tg://user?id={reported_user.id})\n"
        f"📝 Reason: {reason}\n"
        f"👮 Reported by: [{reporter.first_name}](tg://user?id={reporter.id})\n\n"
        f"Notifying admins: {admin_mentions}",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    # ✅ confirm to reporter
    await update.message.reply_text("✅ Your report has been sent to the admins.")

    await log(context,
        f"🚨 *Report Log*\n\n"
        f"👤 Reported: [{reported_user.first_name}](tg://user?id={reported_user.id})\n"
        f"🆔 User ID: `{reported_user.id}`\n"
        f"📝 Reason: {reason}\n"
        f"👮 By: [{reporter.first_name}](tg://user?id={reporter.id})\n"
        f"🏘 Group: {chat.title}\n"
        f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )


# <------------------ report action callbacks ------------------>

async def report_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    chat = query.message.chat
    action_user = query.from_user

    # ✅ only admins can take action
    member = await context.bot.get_chat_member(chat.id, action_user.id)
    if member.status not in ["administrator", "creator"]:
        await query.answer("❌ Only admins can take action!", show_alert=True)
        return

    data = query.data.split("_")
    action = data[1]
    target_id = int(data[2])

    if action == "ban":
        await context.bot.ban_chat_member(chat.id, target_id)
        await query.edit_message_text(f"✅ User has been banned by {action_user.first_name}.")

    elif action == "kick":
        await context.bot.ban_chat_member(chat.id, target_id)
        await context.bot.unban_chat_member(chat.id, target_id)
        await query.edit_message_text(f"✅ User has been kicked by {action_user.first_name}.")

    elif action == "warn":
        # ✅ import warn function to reuse
        from handlers.warn import add_warn, MAX_WARNS
        warn_count = add_warn(chat.id, target_id)
        if warn_count >= MAX_WARNS:
            await context.bot.ban_chat_member(chat.id, target_id)
            await query.edit_message_text(f"⛔ User reached max warns and has been banned!")
        else:
            await query.edit_message_text(
                f"⚠️ User has been warned ({warn_count}/{MAX_WARNS}) by {action_user.first_name}."
            )

    elif action == "dismiss":
        await query.edit_message_text(f"✅ Report dismissed by {action_user.first_name}.")