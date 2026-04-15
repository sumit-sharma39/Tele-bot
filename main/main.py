from telegram.ext import CallbackQueryHandler, MessageHandler, filters
import os
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes
from handlers.greet import greet_new_member, set_greeting, toggle_greeting
from handlers.Ban import ban, unban
from handlers.kick import kick
from handlers.ping import ping
from handlers.pins import pin, unpin, unpin_all
from handlers.info import info                              
from handlers.aichat import aichat
from Cmds.Helpcmd import help_buttons, help_command
from utils.database import init_db, get_stats, add_user, add_dm_user, add_group, cache_user  
from handlers.antilink import antilink, handle_antilink
from handlers.blacklist import blacklist, unblacklist, handle_blacklist_filter
from handlers.report import report_callback
from handlers.tagall import tagall
from handlers.translator import translate
from handlers.warn import warn , warns , remove_warn, resetwarns
from handlers.delete import cleanactions, handle_service_messages


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bot_name = await context.bot.get_my_name()
    user_name = update.message.from_user.first_name

    if update.message.chat.type == "private":
        keyboard = [
            [InlineKeyboardButton("Help & Commands", callback_data="help")],
            [InlineKeyboardButton("About", callback_data="about")],
            [InlineKeyboardButton("Language", callback_data="language")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_photo(
            photo="https://telegra.ph/file/0b3bcad3c9bee1ed7b3f1.jpg",
            caption=f"Hello! I'm {bot_name.name} ✨\nHow can I help you {user_name}",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    else:
       await update.message.reply_photo(
            photo="https://telegra.ph/file/0b3bcad3c9bee1ed7b3f1.jpg",
            caption=f"Hello! I'm {bot_name.name} ✨\nHow can I help you? {user_name}",
            parse_mode=ParseMode.MARKDOWN
        )


async def track_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    user = update.message.from_user
    chat = update.message.chat

    add_user(user.id)

    if user.username:
        cache_user(user.id, user.username)

    if chat.type == "private":
        add_dm_user(user.id)
    elif chat.type in ["group", "supergroup"]:
        add_group(chat.id)


if __name__ == "__main__":
    print(load_dotenv())
    print(os.getenv("BOT_TOKEN"))
    init_db()

    app = Application.builder().token(os.getenv("BOT_TOKEN")).concurrent_updates(256).build() 
    app.add_handler(MessageHandler(filters.ALL, track_users), group=1)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, aichat), group=2) 
    app.add_handler(MessageHandler(filters.StatusUpdate.ALL, handle_service_messages), group=3)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_blacklist_filter), group=4)
    app.add_handler(CallbackQueryHandler(remove_warn, pattern="^removewarn_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_antilink), group=5)
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, greet_new_member))
    app.add_handler(CommandHandler("setgreeting", set_greeting))
    app.add_handler(CommandHandler("greetings", toggle_greeting))
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ban", ban))
    app.add_handler(CommandHandler("unban", unban))
    app.add_handler(CommandHandler("kick", kick))
    app.add_handler(CommandHandler("pin", pin))
    app.add_handler(CommandHandler("unpin", unpin))
    app.add_handler(CommandHandler("unpin_all", unpin_all))
    app.add_handler(CommandHandler("ping", ping))
    app.add_handler(CommandHandler("info", info))                
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(help_buttons))
    app.add_handler(CommandHandler("blacklist", blacklist))
    app.add_handler(CommandHandler("unblacklist", unblacklist))
    app.add_handler(CommandHandler("report" , report_callback))
    app.add_handler(CommandHandler("all" , tagall))
    app.add_handler(CommandHandler("everyone" , tagall))
    app.add_handler(CommandHandler("tr" , translate))
    app.add_handler(CommandHandler("translate" , translate))
    app.add_handler(CommandHandler("warn" , warn))
    app.add_handler(CommandHandler("warns" , warns))
    app.add_handler(CommandHandler("rwarn" , remove_warn))
    app.add_handler(CommandHandler("rewarns" , resetwarns))
    app.add_handler(CommandHandler("cleanaction" , cleanactions))
    app.add_handler(CommandHandler("antilink", antilink))

    print("Bot is running...")
    app.run_polling()