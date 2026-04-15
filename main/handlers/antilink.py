import os
import sys
import re
import logging
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.constants import ParseMode
from utils.database import load_db, save_db

logger = logging.getLogger(__name__)

# Regex to detect Telegram group/channel invite links
LINK_PATTERN = re.compile(
    r"(https?://)?(t\.me|telegram\.me|telegram\.dog)/(joinchat/[a-zA-Z0-9_\-]+|[a-zA-Z0-9_\-]+)",
    re.IGNORECASE
)

# Valid actions the admin can set
VALID_ACTIONS = ("delete", "warn", "mute", "kick", "ban")


# <------------------ database helpers ------------------>

def get_antilink(chat_id: int) -> dict:
    db = load_db()
    if "antilink" not in db:
        db["antilink"] = {}
    return db["antilink"].get(str(chat_id), {
        "enabled": False,
        "action": "delete"   # default action
    })


def save_antilink(chat_id: int, data: dict):
    db = load_db()
    if "antilink" not in db:
        db["antilink"] = {}
    db["antilink"][str(chat_id)] = data
    save_db(db)


# <------------------ helper ------------------>

async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    try:
        member = await context.bot.get_chat_member(
            update.effective_chat.id, update.effective_user.id
        )
        return member.status in ("administrator", "creator")
    except Exception as e:
        logger.warning(f"[antilink] is_admin check failed: {e}")
        return False


async def is_admin_by_id(chat_id: int, user_id: int, context: ContextTypes.DEFAULT_TYPE) -> bool:
    try:
        member = await context.bot.get_chat_member(chat_id, user_id)
        return member.status in ("administrator", "creator")
    except Exception:
        return False


# <------------------ /antilink — toggle & set action ------------------>

async def antilink(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /antilink on               — enable antilink with current action
    /antilink off              — disable antilink
    /antilink action delete    — only delete the message
    /antilink action warn      — delete + warn the user
    /antilink action mute      — delete + mute the user
    /antilink action kick      — delete + kick the user
    /antilink action ban       — delete + ban the user
    /antilink status           — show current settings
    """
    chat = update.message.chat

    if chat.type == "private":
        await update.message.reply_text("Use this command in a group.")
        return

    if not await is_admin(update, context):
        notice = await update.message.reply_text("⛔ Admins only.")
        context.job_queue.run_once(
            lambda ctx: ctx.bot.delete_message(notice.chat_id, notice.message_id), when=4
        )
        return

    args = context.args
    config = get_antilink(chat.id)

    # No args — show help
    if not args:
        await update.message.reply_text(
            "🔗 *Antilink Settings*\n\n"
            "Commands:\n"
            "• `/antilink on` — enable\n"
            "• `/antilink off` — disable\n"
            "• `/antilink s` — current settings\n"
            "• `/antilink d` — just delete the link\n"
            "• `/antilink w` — delete \\+ warn user\n"
            "• `/antilink m` — delete \\+ mute user\n"
            "• `/antilink k` — delete \\+ kick user\n"
            "• `/antilink b` — delete \\+ ban user",
            parse_mode=ParseMode.MARKDOWN_V2
        )
        return

    # /antilink on
    if args[0].lower() == "on":
        config["enabled"] = True
        save_antilink(chat.id, config)
        await update.message.reply_text(
            f"✅ Antilink enabled\\. Action: *{config['action']}*",
            parse_mode=ParseMode.MARKDOWN_V2
        )
        logger.info(f"[antilink] ENABLED in '{chat.title}' (id={chat.id}) action={config['action']}")

    # /antilink off
    elif args[0].lower() == "off":
        config["enabled"] = False
        save_antilink(chat.id, config)
        await update.message.reply_text("🔕 Antilink disabled.")
        logger.info(f"[antilink] DISABLED in '{chat.title}' (id={chat.id})")

    # /antilink status
    elif args[0].lower() == "status":
        status = "✅ ON" if config["enabled"] else "❌ OFF"
        await update.message.reply_text(
            f"🔗 *Antilink Status*\n\n"
            f"Status: {status}\n"
            f"Action: `{config['action']}`",
            parse_mode=ParseMode.MARKDOWN_V2
        )

    # /antilink action <type>
    elif args[0].lower() == "action":
        if len(args) < 2 or args[1].lower() not in VALID_ACTIONS:
            await update.message.reply_text(
                f"Valid actions: `{'` | `'.join(VALID_ACTIONS)}`",
                parse_mode=ParseMode.MARKDOWN_V2
            )
            return
        config["action"] = args[1].lower()
        save_antilink(chat.id, config)
        await update.message.reply_text(
            f"✅ Antilink action set to: *{config['action']}*",
            parse_mode=ParseMode.MARKDOWN_V2
        )
        logger.info(f"[antilink] Action changed to '{config['action']}' in '{chat.title}' (id={chat.id})")

    else:
        await update.message.reply_text("Unknown option. Use `/antilink` to see all commands.", parse_mode=ParseMode.MARKDOWN_V2)


# <------------------ auto detect & handle links ------------------>

async def handle_antilink(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Scans every message for Telegram links and acts based on config."""
    msg = update.message
    if not msg or not msg.text:
        return

    chat = msg.chat
    user = msg.from_user

    config = get_antilink(chat.id)
    if not config["enabled"]:
        return

    # Skip admins — they can post links freely
    if await is_admin_by_id(chat.id, user.id, context):
        return

    if not LINK_PATTERN.search(msg.text):
        return

    action = config["action"]
    username = user.mention_html()

    logger.info(
        f"[antilink] Link detected | user={user.full_name} (id={user.id}) | "
        f"chat='{chat.title}' (id={chat.id}) | action={action} | msg_id={msg.message_id}"
    )

    # Always delete the message first
    try:
        await msg.delete()
        logger.info(f"[antilink] Message deleted | msg_id={msg.message_id} | chat={chat.id}")
    except Exception as e:
        logger.warning(f"[antilink] Failed to delete message: {e}")

    # delete — just remove, no further action
    if action == "delete":
        notice = await chat.send_message(
            f"🔗 {username}, external links are not allowed here.",
            parse_mode=ParseMode.HTML
        )
        context.job_queue.run_once(
            lambda ctx: ctx.bot.delete_message(notice.chat_id, notice.message_id), when=5
        )

    # warn — notify the user
    elif action == "warn":
        notice = await chat.send_message(
            f"⚠️ {username}, posting links is not allowed\\. *You have been warned\\.*",
            parse_mode=ParseMode.MARKDOWN_V2
        )
        context.job_queue.run_once(
            lambda ctx: ctx.bot.delete_message(notice.chat_id, notice.message_id), when=6
        )
        logger.info(f"[antilink] User warned | user={user.full_name} (id={user.id})")

    # mute — restrict the user from sending messages
    elif action == "mute":
        try:
            from telegram import ChatPermissions
            await context.bot.restrict_chat_member(
                chat.id, user.id,
                permissions=ChatPermissions(can_send_messages=False)
            )
            notice = await chat.send_message(
                f"🔇 {username} has been muted for posting a link.",
                parse_mode=ParseMode.HTML
            )
            context.job_queue.run_once(
                lambda ctx: ctx.bot.delete_message(notice.chat_id, notice.message_id), when=6
            )
            logger.info(f"[antilink] User muted | user={user.full_name} (id={user.id})")
        except Exception as e:
            logger.warning(f"[antilink] Failed to mute user: {e}")

    # kick — remove from group (can rejoin)
    elif action == "kick":
        try:
            await context.bot.ban_chat_member(chat.id, user.id)
            await context.bot.unban_chat_member(chat.id, user.id)
            notice = await chat.send_message(
                f"👢 {username} was kicked for posting a link.",
                parse_mode=ParseMode.HTML
            )
            context.job_queue.run_once(
                lambda ctx: ctx.bot.delete_message(notice.chat_id, notice.message_id), when=6
            )
            logger.info(f"[antilink] User kicked | user={user.full_name} (id={user.id})")
        except Exception as e:
            logger.warning(f"[antilink] Failed to kick user: {e}")

    # ban — permanent removal
    elif action == "ban":
        try:
            await context.bot.ban_chat_member(chat.id, user.id)
            notice = await chat.send_message(
                f"🚫 {username} has been banned for posting a link.",
                parse_mode=ParseMode.HTML
            )
            context.job_queue.run_once(
                lambda ctx: ctx.bot.delete_message(notice.chat_id, notice.message_id), when=6
            )
            logger.info(f"[antilink] User banned | user={user.full_name} (id={user.id})")
        except Exception as e:
            logger.warning(f"[antilink] Failed to ban user: {e}")