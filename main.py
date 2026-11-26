import sys
from aiogram import Dispatcher, Bot
import asyncio
from handlers import start, ai_chat
import logging
import config

bot = Bot(token=config.BOT_TOKEN)
dp = Dispatcher()
dp.include_router(start.router)
dp.include_router(ai_chat.router)

logging.basicConfig(level=logging.DEBUG,
                    format='[%(asctime)s] %(name)s(%(filename)s): %(levelname)s: %(message)s',
                    stream=sys.stdout)
logger = logging.getLogger(name=__name__)
logger_handler = logging.getLogger(name='handler')

logging.getLogger('aiogram.dispatcher').setLevel(logging.WARNING)
logging.getLogger('aiogram.event').setLevel(logging.WARNING)
logging.getLogger('httpx').setLevel(logging.WARNING)
logging.getLogger('httpcore').setLevel(logging.WARNING)
logging.getLogger('asyncio').setLevel(logging.WARNING)


async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    logger.info('бот работает...')
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())
