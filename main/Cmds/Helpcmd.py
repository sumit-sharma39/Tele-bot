from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes


# <------------------ keyboards ------------------>

def main_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("Moderation", callback_data="cmd_moderation"),
            InlineKeyboardButton("Antilink",   callback_data="cmd_links"),
            InlineKeyboardButton("Blacklist",  callback_data="cmd_blacklist"),
        ],
        [
            InlineKeyboardButton("Warnings",   callback_data="cmd_warnings"),
            InlineKeyboardButton("Pins",       callback_data="cmd_pins"),
            InlineKeyboardButton("Greetings",  callback_data="cmd_greetings"),
        ],
        [
            InlineKeyboardButton("Group Tools", callback_data="cmd_tools"),
            InlineKeyboardButton("Info", callback_data="cmd_info"),
        ],
        [InlineKeyboardButton("🔙 Back", callback_data="back")],
    ])

BACK_BTN = InlineKeyboardMarkup([
    [InlineKeyboardButton("🔙 Back", callback_data="help")]
])


# <------------------ help text sections ------------------>

MODERATION = (
    "*Moderation*\n"
    "_Admin only commands_\n\n"
    "✦ /ban — ban the replied or mentioned user\n"
    "✦ /unban — unban the replied or mentioned user\n"
    "✦ /kick — kick the replied or mentioned user\n"
    "✦ /del — reply to a message to delete it\n"
    "✦ /cleanaction on/off — auto-delete service messages (joins, leaves, pins)"
)

ANTILINK = (
    "*Antilink*\n"
    "_Detect and action Telegram group links_\n\n"
    "✦ /antilink on — enable antilink\n"
    "✦ /antilink off — disable antilink\n"
    "✦ /antilink status — show current settings\n"
    "✦ /antilink action delete — only delete the message\n"
    "✦ /antilink action warn — delete and warn user\n"
    "✦ /antilink action mute — delete and mute user\n"
    "✦ /antilink action kick — delete and kick user\n"
    "✦ /antilink action ban — delete and ban user\n\n"
    "_Admins are always exempt from antilink_"
)

BLACKLIST = (
    "*Blacklist*\n"
    "_Auto-delete messages with banned words_\n\n"
    "✦ /blacklist <word> — add a word to the blacklist\n"
    "✦ /blacklist list — show all blacklisted words\n"
    "✦ /unblacklist <word> — remove a word from the blacklist\n\n"
    "_Messages with banned words are auto-deleted and user gets a 5s warning_"
)

WARNINGS = (
    "*Warnings*\n"
    "_Warn and track misbehaving users_\n\n"
    "✦ /warn — warn the replied or mentioned user\n"
    "✦ /warns — show warn count of a user\n"
    "✦ /rwarn — remove one warning from a user\n"
    "✦ /rewarns — reset all warnings of a user"
)

PINS = (
    "*Pins*\n"
    "_Admin only commands_\n\n"
    "✦ /pin — silently pins the replied message\n"
    "✦ /unpin — unpins the currently pinned message\n"
    f"✦ /unpin\_all — unpins all messages in the group"
)

GREETINGS = (
    "*Greetings*\n"
    "_Welcome new members_\n\n"
    "✦ /greetings on — enable welcome messages\n"
    "✦ /greetings off — disable welcome messages\n"
    "✦ /setgreeting <message> — set a custom welcome message\n\n"
    "*Placeholders:*\n"
    "✧ `{name}` — new member's name\n"
    "✧ `{group}` — group name\n"
    "✧ `{id}` — new member's user ID"
)

TOOLS = (
    "*Group Tools*\n\n"
    "✦ /all or /everyone — tag all members in the group\n"
    "✦ /report — report a message to admins\n"
    "✦ /tr or /translate <text> — translate text"
)

INFO = (
    "*Info & Misc*\n\n"
    "✦ /info — get info about a user\n"
    "✦ /ping — check if the bot is alive\n"
    "✦ /start — start the bot\n"
    "✦ /help — show this menu"
)

MAIN_CAPTION = (
    "*Admin modules:*\n"
    "_Moderation and admin tools (bans, warns, antilink, greetings, etc)_"
)


# <------------------ callback handler ------------------>

async def help_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "help":
        await query.edit_message_caption(
            caption=MAIN_CAPTION,
            parse_mode="Markdown",
            reply_markup=main_keyboard()
        )

    elif query.data == "cmd_moderation":
        await query.edit_message_caption(
            caption=MODERATION,
            parse_mode="Markdown",
            reply_markup=BACK_BTN
        )

    elif query.data == "cmd_links":
        await query.edit_message_caption(
            caption=ANTILINK,
            parse_mode="Markdown",
            reply_markup=BACK_BTN
        )

    elif query.data == "cmd_blacklist":
        await query.edit_message_caption(
            caption=BLACKLIST,
            parse_mode="Markdown",
            reply_markup=BACK_BTN
        )

    elif query.data == "cmd_warnings":
        await query.edit_message_caption(
            caption=WARNINGS,
            parse_mode="Markdown",
            reply_markup=BACK_BTN
        )

    elif query.data == "cmd_pins":
        await query.edit_message_caption(
            caption=PINS,
            parse_mode="Markdown",
            reply_markup=BACK_BTN
        )

    elif query.data == "cmd_greetings":
        await query.edit_message_caption(
            caption=GREETINGS,
            parse_mode="Markdown",
            reply_markup=BACK_BTN
        )

    elif query.data == "cmd_tools":
        await query.edit_message_caption(
            caption=TOOLS,
            parse_mode="Markdown",
            reply_markup=BACK_BTN
        )

    elif query.data == "cmd_info":
        await query.edit_message_caption(
            caption=INFO,
            parse_mode="Markdown",
            reply_markup=BACK_BTN
        )

    elif query.data == "about":
        await query.edit_message_caption(
            caption=(
                "*About this bot*\n\n"
                "A group management bot with moderation, antilink, blacklist, greetings, and AI chat.\n\n"
                "Built with python-telegram-bot"
            ),
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back")]])
        )

    elif query.data == "back":
        await query.edit_message_caption(
            caption=MAIN_CAPTION,
            parse_mode="Markdown",
            reply_markup=main_keyboard()
        )


# <------------------ /help command ------------------>

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.chat.type == "private":
        await update.message.reply_photo(
            photo="https://telegra.ph/file/0b3bcad3c9bee1ed7b3f1.jpg",
            caption=MAIN_CAPTION,
            parse_mode="Markdown",
            reply_markup=main_keyboard()
        )
    else:
        await update.message.reply_text(
            text=MAIN_CAPTION,
            parse_mode="Markdown",
            reply_markup=main_keyboard()
        )