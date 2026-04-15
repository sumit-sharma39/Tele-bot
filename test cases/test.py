from typing import Final

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes , MessageHandler, filters

TOKEN: Final = '8739373758:AAGifUSsfP8mKOlOnJlRmRHk5D7H1RR9Uag'
BOT_USERNAME: Final = '@qazzzwsxedcbot'

# commands are coded here.

async def start_Command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('HELLO SUKA BLYAAT')

async def help_Command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('HELP SUKA BLYAAT')


# responses to messages are coded here.


def handle_response(    text: str) -> str:
    processed: str = text.lower()

    if 'hello' in processed:
        return 'Hello there!'

    if 'how are you' in processed:
        return 'im suka fine blyatt'

    if 'what is your name' in processed:
        return 'My name is QAZZZWSEDXBot blyattt'

    return 'I am sorry, I do not understand.'

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message_type : str = update.message.chat.type  #inform the type of message (group or private)
    text : str = update.message.text #get the text from the message

    print(f"user ({update.message.chat.id}) in {message_type} sent: {text}")

    if message_type == 'group':
        if BOT_USERNAME in text:
            new_text: str = text.replace(BOT_USERNAME, '').strip()
            response: str = handle_response(new_text)
        else:
            return 
    else:
        response: str = handle_response(text)

    print('bot: ', response)

    await update.message.reply_text(response)

async def error(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print(f"Update {update} caused error {context.error}")




if __name__ == '__main__':
    print('Starting bot...')
    
    app = Application.builder().token(TOKEN).build()

    #commands 
    app.add_handler(CommandHandler('start', start_Command))
    app.add_handler(CommandHandler('help', help_Command))

    #message handler
    app.add_handler(MessageHandler(filters.TEXT, handle_message))

    app.add_error_handler(error)

    print('Bot is running...')
    app.run_polling()
