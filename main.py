import ollama
from aiogram import Dispatcher, Bot
from aiogram.types import Message
import asyncio
from config import BOT_TOKEN, MODEL
from aiogram.enums import ChatAction

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
dialogs = {}
config = {
    'model': MODEL,
    'stream': False,
    'options': {
        'repeat_last_n': 0,
        'num_predict': 4096,
        'temperature': 0.7,
    }
}

def init_user_dialogs(user_id):
    if user_id not in dialogs:
        dialogs[user_id] = [{'role': "system",
                             'content': 'Ты — локальная ИИ-модель qwen2.5:7b, работающая в Telegram-боте. '
                             'Отвечай сразу на русском языке. Используй простое форматирование, '
                             'удобное для чтения с экрана телефона.'}
                            ]


async def send_long_message(response:str, message:Message, maxlength: int=4000):
        for i in range(0,len(response),maxlength):
            await message.answer(response[i:i+maxlength])


async def typing(message:Message):
    while True:
        await bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)
        await asyncio.sleep(4)
        print('повтор')

@dp.message()
async def prompt_message(message:Message):
    asyncio.create_task(typing(message))

    user_id=message.from_user.id
    user_text=message.text
    init_user_dialogs(user_id)
    dialogs[user_id].append({'role':'user','content':user_text})
    response=await asyncio.to_thread(ollama.chat, messages=dialogs[user_id], **config)
    dialogs[user_id].append({'role':response['message']['role'],'content':response['message']['content']})
    await send_long_message(response['message']['content'], message)


async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    print('бот готов отвечать...')
    await dp.start_polling(bot)


if __name__=='__main__':
    asyncio.run(main())
