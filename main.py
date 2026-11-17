from logging import warning

import ollama
from aiogram import Dispatcher, Bot
from aiogram.types import Message
import asyncio
from config import BOT_TOKEN, MODEL
from aiogram.enums import ChatAction
from ollama import AsyncClient
from aiogram.filters import command, CommandStart
from random import choice

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
client = AsyncClient()

busy=set()
dialogs = {}
config = {
    'model': MODEL}


def init_user_dialogs(user_id):
    if user_id not in dialogs:
        dialogs[user_id] = [{'role': "system",
                             'content': 'Ты — локальная ИИ-модель qwen2.5:7b, работающая в Telegram-боте. '
                                        'Отвечай сразу на русском языке. Используй простое форматирование, '
                                        'удобное для чтения с экрана телефона.'}
                            ]


async def send_long_message(response: str, message: Message, maxlength: int = 4000):
    for i in range(0, len(response), maxlength):
        await message.answer(response[i:i + maxlength])


async def typing(message: Message):
    while True:
        await bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)
        await asyncio.sleep(4)


@dp.message(CommandStart())
async def start_message(message: Message):
    if message.from_user.id not in dialogs:
        user_name = message.from_user.full_name
        starting_with = choice([f'{user_name}, что сегодня на уме?',
                                f'{user_name}, как настроение?',
                                f'{user_name}, какие планы?'
                                ]
                               )
        await message.answer(starting_with)
    else:
        try:
            await message.delete()
            warning = await message.answer('вообще-то мы уже начали. Чем могу помочь?')
            await asyncio.sleep(2)
            await warning.delete()
        except:
            pass


@dp.message()
async def prompt_message(message: Message):
    user_id = message.from_user.id
    user_text = message.text

    if user_id in busy:
        try:
            await message.delete()
            warning = await message.answer('Пожалуйста, подождите ответ на предыдущее сообщение')
            await asyncio.sleep(2)
            await warning.delete()
        except:
             pass
        return

    busy.add(user_id)
    init_user_dialogs(user_id)
    dialogs[user_id].append({'role': 'user', 'content': message.text})

    try:
        task = asyncio.create_task(typing(message))
        response = await client.chat(messages=dialogs[user_id], **config)
        dialogs[user_id].append({'role': response['message']['role'], 'content': response['message']['content']})
        await send_long_message(response['message']['content'], message)
    except Exception as e:
        print(f'произошла ошибка:{e}')
    finally:
        busy.discard(user_id)
        task.cancel()


async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    print('бот готов отвечать...')
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())
