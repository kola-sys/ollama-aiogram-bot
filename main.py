from aiogram import Dispatcher, Bot
import asyncio
from handlers import start, ai_chat
import config

bot = Bot(token=config.BOT_TOKEN)
dp = Dispatcher()
dp.include_router(start.router)
dp.include_router(ai_chat.router)



async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    print('бот готов отвечать...')
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())
