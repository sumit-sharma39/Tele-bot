from telethon import TelegramClient

API_ID =12345
API_HASH ='rvhnetcrhwer2435245'


CLIENT = TelegramClient('session_name', API_ID, API_HASH)

@CLIENT.on(events.NewMessage(pattern=r'\.start'))

async def start_Command(event):
    chat = await event.get_chat()
    await event.send_message(chat, f'HELLO SUKA BLYAAT {CLIENT.get_me().first_name}')

CLIENT.start()
print('Bot is running...')
CLIENT.run_until_disconnected()
