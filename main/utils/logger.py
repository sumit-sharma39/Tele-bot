import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))


async def log(context, message: str):
    
    log_group_id = os.getenv("LOG_GROUP_ID")

    if not log_group_id:
        print("LOG_GROUP_ID not set in .env")
        return

    try:
        await context.bot.send_message(
            chat_id=int(log_group_id),
            text=message,
            parse_mode="Markdown"
        )
    except Exception as e:
        print(f"Failed to send log: {e}")