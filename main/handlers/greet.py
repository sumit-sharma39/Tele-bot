import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from utils.database import load_db, save_db

# ✏️ Replace with your Telegram numeric user ID
OWNER_ID = 6480600845


def get_greeting(chat_id: int) -> dict:
    db = load_db()
    if "greetings" not in db:
        db["greetings"] = {}
    return db["greetings"].get(str(chat_id), {
        "enabled": True,
        "message": "👋 Welcome {name} to {group}!\nEnjoy your stay! 🎉"
    })


def save_greeting(chat_id: int, data: dict):
    db = load_db()
    if "greetings" not in db:
        db["greetings"] = {}
    db["greetings"][str(chat_id)] = data
    save_db(db)


async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.message.from_user.id
    chat_id = update.message.chat.id
    member = await context.bot.get_chat_member(chat_id, user_id)
    return member.status in ["administrator", "creator"]


# <------------------ auto greet new members ------------------>

async def greet_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat

    for member in update.message.new_chat_members:
        if member.is_bot:
            continue

        # <------------------ owner special greeting ------------------>
        if member.id == OWNER_ID:
            keyboard = [[
                InlineKeyboardButton("👑 Owner", url=f"tg://user?id={member.id}")
            ]]
            await update.message.reply_text(
                f"⚡️ *The Owner has arrived!*\n\n"
                f"👑 [{member.first_name}](tg://user?id={member.id}) — the creator of this bot — just joined *{chat.title}*\n\n"
                f"Everyone bow down. 🫡",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            continue
        # <------------------ end owner greeting ------------------>

        greeting = get_greeting(chat.id)

        if not greeting["enabled"]:
            continue

        message = greeting["message"]
        message = message.replace("{name}", f"[{member.first_name}](tg://user?id={member.id})")
        message = message.replace("{group}", chat.title)
        message = message.replace("{id}", str(member.id))

        keyboard = [[InlineKeyboardButton("👋 Say Hi!", url=f"tg://user?id={member.id}")]]

        await update.message.reply_text(
            message,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )


# <------------------ /setgreeting — customize greeting ------------------>

async def set_greeting(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat

    if chat.type == "private":
        await update.message.reply_text("Use this command in a group.")
        return

    if not await is_admin(update, context):
        await update.message.reply_text("You need to be an ADMIN to set greetings.")
        return

    if not context.args:
        await update.message.reply_text(
            "❌ Usage: `/setgreeting Your welcome message`\n\n"
            "📝 Placeholders you can use:\n"
            "• `{name}` — new member's name\n"
            "• `{group}` — group name\n"
            "• `{id}` — new member's ID\n\n"
            "Example:\n"
            "`/setgreeting 👋 Welcome {name} to {group}!`",
            parse_mode="Markdown"
        )
        return

    new_message = " ".join(context.args)
    greeting = get_greeting(chat.id)
    greeting["message"] = new_message
    save_greeting(chat.id, greeting)

    await update.message.reply_text(
        f"✅ Greeting updated!\n\nPreview:\n{new_message}",
        parse_mode="Markdown"
    )


# <------------------ /greetings on/off ------------------>

async def toggle_greeting(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat

    if chat.type == "private":
        await update.message.reply_text("Use this command in a group.")
        return

    if not await is_admin(update, context):
        await update.message.reply_text("You need to be an ADMIN.")
        return

    greeting = get_greeting(chat.id)

    if not context.args:
        status = "✅ ON" if greeting["enabled"] else "❌ OFF"
        await update.message.reply_text(f"Greetings are currently: {status}")
        return

    action = context.args[0].lower()
    if action == "on":
        greeting["enabled"] = True
        save_greeting(chat.id, greeting)
        await update.message.reply_text("✅ Greetings turned ON.")
    elif action == "off":
        greeting["enabled"] = False
        save_greeting(chat.id, greeting)
        await update.message.reply_text("❌ Greetings turned OFF.")
    else:
        await update.message.reply_text("Usage: `/greetings on` or `/greetings off`", parse_mode="Markdown")