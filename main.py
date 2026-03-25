import logging
import asyncio
from aiogram import Bot, Dispatcher, executor, types
from aiogram.contrib.middlewares.logging import LoggingMiddleware
from bot_config import bot, chat_id, dp
from aiogram.types import BotCommand
from database import create_all_tables


async def set_bot_menu(dp: bot):
    await bot.set_my_commands(
        commands=[
            BotCommand('start', "⭐️Запуск / перезапуск")
        ],
        scope=types.BotCommandScopeAllPrivateChats(type='all_private_chats'),
    )


if __name__ == '__main__':
    create_all_tables()
    from message_handlers import *
    # loop = asyncio.get_event_loop()
    # loop.create_task(check_user_weight())

    logging.basicConfig(level=logging.INFO)
    dp.middleware.setup(LoggingMiddleware())
    executor.start_polling(dp, on_startup=set_bot_menu, skip_updates=True)
