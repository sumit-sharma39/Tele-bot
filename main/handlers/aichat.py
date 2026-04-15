import os
import random
import logging
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from telegram import Update
from telegram.ext import ContextTypes
from groq import Groq
from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger(__name__)

BOT_PERSONALITY = """WHen someone tags you be nice to them but when someone is being rude to others just jump in 
the convo and bully them the worst way possible and if someone uses the words like "rape" just bully them more
"""

RANDOM_REPLY_CHANCE = 0.05
MAX_HISTORY = 10

# ✅ load all keys from .env and filter out empty ones
GROQ_API_KEYS = [
    os.getenv(f"GROQ_API_KEY_{i}") 
    for i in range(1, 6)
    if os.getenv(f"GROQ_API_KEY_{i}")
]

if not GROQ_API_KEYS:
    raise ValueError("No GROQ API keys found in .env file!")

# ✅ track which key is currently being used
current_key_index = 0

def get_groq_client():
    """Returns a Groq client using the current API key."""
    return Groq(api_key=GROQ_API_KEYS[current_key_index])

def rotate_key():
    """Switch to the next available API key."""
    global current_key_index
    current_key_index = (current_key_index + 1) % len(GROQ_API_KEYS)
    logger.info(f"Rotated to API key {current_key_index + 1}")


# store chat history per chat
chat_histories = {}


def get_history(chat_id):
    if chat_id not in chat_histories:
        chat_histories[chat_id] = []
    return chat_histories[chat_id]


def add_to_history(chat_id, name, text):
    history = get_history(chat_id)
    history.append({"name": name, "text": text})
    if len(history) > MAX_HISTORY:
        history.pop(0)


async def ask_groq(chat_id, user_name, user_text):
    history = get_history(chat_id)

    conversation = ""
    for msg in history:
        conversation += f"{msg['name']}: {msg['text']}\n"

    user_prompt = f"""Here's the recent group chat conversation:
{conversation}

Now "{user_name}" just said: "{user_text}"

Reply naturally as a group chat member. Keep it short (1-3 sentences usually).
Match the vibe and language of the conversation."""

    # ✅ try all keys before giving up
    for attempt in range(len(GROQ_API_KEYS)):
        try:
            client = get_groq_client()
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": BOT_PERSONALITY},
                    {"role": "user", "content": user_prompt},
                ],
                max_tokens=256,
            )
            return response.choices[0].message.content.strip()

        except Exception as e:
            logger.warning(f"Key {current_key_index + 1} failed: {e}")
            rotate_key()  # ✅ switch to next key and retry

    # all keys failed
    logger.error("All Groq API keys failed!")
    return None


def should_reply(update: Update, bot_username: str):
    message = update.message
    if not message or not message.text:
        return None

    if bot_username and f"@{bot_username}" in message.text:
        return "tagged"

    if message.reply_to_message and message.reply_to_message.from_user:
        if message.reply_to_message.from_user.username == bot_username:
            return "replied"

    if random.random() < RANDOM_REPLY_CHANCE:
        return "random"

    return None


async def aichat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    if not message or not message.text:
        return

    chat_id = message.chat_id
    user_name = message.from_user.first_name or "Someone"
    user_text = message.text
    bot_username = context.bot.username

    clean_text = user_text.replace(f"@{bot_username}", "").strip()
    add_to_history(chat_id, user_name, clean_text)

    reply_reason = should_reply(update, bot_username)
    if reply_reason is None:
        return

    logger.info(f"Replying ({reply_reason}) to {user_name} in chat {chat_id}")

    reply = await ask_groq(chat_id, user_name, clean_text)
    if reply:
        add_to_history(chat_id, "Me", reply)
        await message.reply_text(reply)
    else:
        # ✅ only notify if bot was directly tagged or replied to
        if reply_reason in ["tagged", "replied"]:
            await message.reply_text("⚠️ AI is unavailable right now. Try again later.")