from aiogram import Dispatcher, Bot
from aiogram.types import Message
from aiogram.filters import command, CommandStart
import asyncio
from ollama import AsyncClient
import config
import helpers
import data
from random import choice

bot = Bot(token=config.BOT_TOKEN)
dp = Dispatcher()
client = AsyncClient()


@dp.message(CommandStart())
async def start_message(message: Message):
    if message.from_user.id not in data.dialogs:
        user_name = message.from_user.full_name
        starting_with = choice([f'{user_name}, что сегодня на уме?',
                                f'{user_name}, как настроение?',
                                f'{user_name}, какие планы?'
                                ]
                               )
        await message.answer(starting_with)
    else:
        await helpers.block_message(message, 'вообще-то мы уже начали. Чем могу помочь?')


@dp.message()
async def prompt_message(message: Message):
    user_id = message.from_user.id

    if user_id in data.busy:
        await helpers.block_message(message, 'Пожалуйста, подождите ответ на предыдущее сообщение')
        return

    data.busy.add(user_id)
    helpers.init_user_dialogs(user_id)
    data.dialogs[user_id].append({'role': 'user', 'content': message.text})

    try:
        task = asyncio.create_task(helpers.typing(message))
        response = await client.chat(messages=data.dialogs[user_id], **data.config_model)
        data.dialogs[user_id].append(
            {'role': response['message']['role'],
             'content': response['message']['content']
             })
        await helpers.send_long_message(response['message']['content'], message)
    except Exception as e:
        print(f'произошла ошибка: {e}')
    finally:
        data.busy.discard(user_id)
        task.cancel()


async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    print('бот готов отвечать...')
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())
