from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ParseMode

BLACKLISTED_WORDS: list[str] = []


async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    member = await context.bot.get_chat_member(
        update.effective_chat.id, update.effective_user.id
    )
    return member.status in ("administrator", "creator")


async def blacklist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /blacklist <word>  — add a word (admin only)
    /blacklist list    — show all blacklisted words (anyone)
    """
    args = context.args

    if not args or args[0].lower() == "list":
        if not BLACKLISTED_WORDS:
            await update.message.reply_text("✅ No words are blacklisted.")
        else:
            words = "\n".join(f"• {w}" for w in sorted(BLACKLISTED_WORDS))
            await update.message.reply_text(f"🚫 Blacklisted words:\n{words}")
        return

    if not await is_admin(update, context):
        notice = await update.message.reply_text("⛔ Admins only.")
        context.job_queue.run_once(
            lambda ctx: ctx.bot.delete_message(notice.chat_id, notice.message_id), when=4
        )
        return

    word = args[0].lower().strip()
    if word in BLACKLISTED_WORDS:
        await update.message.reply_text(f"ℹ️ '{word}' is already blacklisted.")
    else:
        BLACKLISTED_WORDS.append(word)
        await update.message.reply_text(f"✅ '{word}' added to the blacklist.")


async def unblacklist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/unblacklist <word> — remove a word (admin only)."""
    if not await is_admin(update, context):
        notice = await update.message.reply_text("⛔ Admins only.")
        context.job_queue.run_once(
            lambda ctx: ctx.bot.delete_message(notice.chat_id, notice.message_id), when=4
        )
        return

    if not context.args:
        await update.message.reply_text("Usage: /unblacklist <word>")
        return

    word = context.args[0].lower().strip()
    if word in BLACKLISTED_WORDS:
        BLACKLISTED_WORDS.remove(word)
        await update.message.reply_text(f"✅ '{word}' removed from the blacklist.")
    else:
        await update.message.reply_text(f"ℹ️ '{word}' is not in the blacklist.")


async def handle_blacklist_filter(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Auto-deletes messages containing blacklisted words."""
    if not update.message or not update.message.text or not BLACKLISTED_WORDS:
        return

    text = update.message.text.lower()
    if any(word in text for word in BLACKLISTED_WORDS):
        username = update.effective_user.mention_html()
        try:
            await update.message.delete()
            warning = await update.message.chat.send_message(
                f"⚠️ {username}, your message was removed — it contained a banned word.",
                parse_mode=ParseMode.HTML,
            )
            context.job_queue.run_once(
                lambda ctx: ctx.bot.delete_message(warning.chat_id, warning.message_id),
                when=5,
            )
        except Exception:
            pass