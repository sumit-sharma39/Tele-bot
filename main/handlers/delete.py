import logging
from telegram import Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)

CLEAN_ACTIONS_CHATS: set[int] = set()

SERVICE_FILTERS = [
    "new_chat_members",
    "left_chat_member",
    "new_chat_title",
    "new_chat_photo",
    "delete_chat_photo",
    "group_chat_created",
    "supergroup_chat_created",
    "channel_chat_created",
    "pinned_message",
    "video_chat_started",
    "video_chat_ended",
    "video_chat_participants_invited",
    "video_chat_scheduled",
    "message_auto_delete_timer_changed",
]

# Human-readable label for each service type
SERVICE_LABELS = {
    "new_chat_members":               "user joined",
    "left_chat_member":               "user left",
    "new_chat_title":                 "chat title changed",
    "new_chat_photo":                 "chat photo changed",
    "delete_chat_photo":              "chat photo deleted",
    "group_chat_created":             "group created",
    "supergroup_chat_created":        "supergroup created",
    "channel_chat_created":           "channel created",
    "pinned_message":                 "message pinned",
    "video_chat_started":             "video chat started",
    "video_chat_ended":               "video chat ended",
    "video_chat_participants_invited":"video chat invite",
    "video_chat_scheduled":           "video chat scheduled",
    "message_auto_delete_timer_changed": "auto-delete timer changed",
}


async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    try:
        member = await context.bot.get_chat_member(
            update.effective_chat.id, update.effective_user.id
        )
        return member.status in ("administrator", "creator")
    except Exception as e:
        logger.warning(f"[cleanactions] is_admin check failed: {e}")
        return False


async def cleanactions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/cleanactions on|off — toggle auto-deletion of service messages."""
    chat_id = update.effective_chat.id
    chat_name = update.effective_chat.title or str(chat_id)
    user = update.effective_user

    if not await is_admin(update, context):
        notice = await update.message.reply_text("⛔ Admins only.")
        context.job_queue.run_once(
            lambda ctx: ctx.bot.delete_message(notice.chat_id, notice.message_id), when=4
        )
        logger.warning(
            f"[cleanactions] Unauthorized use by {user.full_name} "
            f"(id={user.id}) in '{chat_name}' (id={chat_id})"
        )
        return

    args = context.args

    if not args or args[0].lower() not in ("on", "off"):
        status = "on" if chat_id in CLEAN_ACTIONS_CHATS else "off"
        await update.message.reply_text(
            f"Usage: /cleanaction on | off\nCurrent status: {status}"
        )
        return

    if args[0].lower() == "on":
        CLEAN_ACTIONS_CHATS.add(chat_id)
        await update.message.reply_text("✅ Service messages will now be auto-deleted.")
        logger.info(
            f"[cleanactions] ENABLED by {user.full_name} (id={user.id}) "
            f"in '{chat_name}' (id={chat_id})"
        )
    else:
        CLEAN_ACTIONS_CHATS.discard(chat_id)
        await update.message.reply_text("🔕 Service message deletion disabled.")
        logger.info(
            f"[cleanactions] DISABLED by {user.full_name} (id={user.id}) "
            f"in '{chat_name}' (id={chat_id})"
        )


async def handle_service_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Silently deletes service/action messages if enabled for this chat."""
    msg = update.message
    if not msg:
        return

    if msg.chat_id not in CLEAN_ACTIONS_CHATS:
        return

    # Find which service type this message is
    matched_type = next(
        (field for field in SERVICE_FILTERS if getattr(msg, field, None)), None
    )

    if not matched_type:
        return

    label = SERVICE_LABELS.get(matched_type, matched_type)
    chat_name = msg.chat.title or str(msg.chat_id)

    try:
        await msg.delete()
        logger.info(
            f"[cleanactions] Deleted service message | type='{label}' | "
            f"chat='{chat_name}' (id={msg.chat_id}) | msg_id={msg.message_id}"
        )
    except Exception as e:
        logger.warning(
            f"[cleanactions] Failed to delete service message | type='{label}' | "
            f"chat='{chat_name}' (id={msg.chat_id}) | msg_id={msg.message_id} | error={e}"
        )