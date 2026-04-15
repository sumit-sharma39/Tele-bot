import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from telegram import Update
from telegram.ext import ContextTypes
from deep_translator import GoogleTranslator  # pip install deep-translator

# <------------------ /tr — translate replied message ------------------>
# usage: reply to a message + /tr en
# or: /tr en hello world

async def translate(update: Update, context: ContextTypes.DEFAULT_TYPE):

    # ✅ get target language
    if not context.args:
        await update.message.reply_text(
            "❌ Usage:\n"
            "• Reply to a message: `/tr en`\n"
            "• Direct text: `/tr en Hello world`",
            parse_mode="Markdown"
        )
        return

    target_lang = context.args[0].lower()

    # ✅ get text to translate
    if update.message.reply_to_message:
        text = update.message.reply_to_message.text
        if not text:
            await update.message.reply_text("❌ Replied message has no text.")
            return
    elif len(context.args) > 1:
        text = " ".join(context.args[1:])
    else:
        await update.message.reply_text("❌ Reply to a message or provide text to translate.")
        return

    try:
        translated = GoogleTranslator(source="auto", target=target_lang).translate(text)
        await update.message.reply_text(
            f"🌐 *Translated to {target_lang.upper()}:*\n\n{translated}",
            parse_mode="Markdown"
        )
    except Exception as e:
        await update.message.reply_text(
            f"❌ Translation failed: {e}\n\n"
            "💡 Use valid language codes like: `en`, `es`, `fr`, `de`, `hi`, `ar`",
            parse_mode="Markdown"
        )