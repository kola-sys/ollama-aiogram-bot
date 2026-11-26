from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
import data
import helpers
from random import choice
import logging

router = Router()
logger = logging.getLogger(name=f'handler.{__name__}')


@router.message(CommandStart())
async def start_message(message: Message):
    if message.from_user.id not in data.dialogs:
        user_name = message.from_user.full_name
        starting_with = choice([f'{user_name}, что сегодня на уме?',
                                f'{user_name}, как настроение?',
                                f'{user_name}, какие планы?'
                                ]
                               )
        await message.answer(starting_with)
        logger.debug('доставлено сообщение на /start')
    else:
        await helpers.block_message(message, 'вообще-то мы уже начали. Чем могу помочь?')
        logger.debug('сообшение /start удалено ботом')
