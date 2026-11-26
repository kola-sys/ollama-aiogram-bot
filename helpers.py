from aiogram.types import Message
from aiogram.enums import ChatAction
import data
import asyncio


def init_user_dialogs(user_id: str):
    if user_id not in data.dialogs:
        data.dialogs[user_id] = [{'role': "system",
                                  'content': 'Ты работаешь в Telegram-боте. '
                                             'Отвечай сразу на русском языке. Используй простое форматирование, '
                                             'удобное для чтения с экрана телефона.'}
                                 ]


async def send_long_message(response: str, message: Message, maxlength: int = 4000):
    for i in range(0, len(response), maxlength):
        await message.answer(response[i:i + maxlength])


async def typing(message: Message):
    while True:
        await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)
        await asyncio.sleep(4)


async def block_message(message: Message, answer_text: str):
    try:
        await message.delete()
        warning = await message.answer(answer_text)
        await asyncio.sleep(2)
        await warning.delete()
    except:
        pass
