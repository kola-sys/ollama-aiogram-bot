from aiogram import Router
from aiogram.types import Message
from asyncio import create_task
import logging
from clients import client
import helpers
import data

router = Router()
logger = logging.getLogger(name=f'handler.{__name__}')


@router.message()
async def prompt_message(message: Message):
    user_id = message.from_user.id

    if user_id in data.busy:
        await helpers.block_message(message, 'Пожалуйста, подождите ответ на предыдущее сообщение')
        logger.debug('сообшение удалено ботом')
        return

    data.busy.add(user_id)
    helpers.init_user_dialogs(user_id)
    data.dialogs[user_id].append({'role': 'user', 'content': message.text})

    try:
        task = create_task(helpers.typing(message))
        response = await client.chat(messages=data.dialogs[user_id], **data.config_model)
        data.dialogs[user_id].append(
            {'role': response['message']['role'],
             'content': response['message']['content']
             })
        await helpers.send_long_message(response['message']['content'], message)
        logger.debug('сообшение от модели доставлено')
    except Exception as e:
        logger.error(e)
    finally:
        data.busy.discard(user_id)
        task.cancel()
