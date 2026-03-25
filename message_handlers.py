import asyncio
from aiogram import types, executor
from aiogram.contrib.middlewares.logging import LoggingMiddleware
from aiogram.dispatcher import FSMContext
from aiogram.types import InputFile
from database import session_scope, User_info, create_all_tables, Messages, Turniki, Roundpopa, Homeparni, Homegirls, \
    Gymparni
from bot_config import bot, chat_id, dp, TOKEN
from aiogram import Bot, Dispatcher, types
from sqlalchemy import desc
from datetime import datetime, date, timedelta
from prettytable import PrettyTable
import json
from storage import RedisStorage


redis = RedisStorage()

create_all_tables()


@dp.message_handler(commands=['start'])
async def process_start_command(message: types.Message):
    if not message.chat.type == types.ChatType.PRIVATE:
        return
    with session_scope() as session:
        await message.answer(f"{session.query(Messages).filter(Messages.message_name == 'start').first().message_text}")


@dp.message_handler(chat_type=[types.ChatType.SUPERGROUP, types.ChatType.GROUP], content_types=types.ContentTypes.PHOTO)
async def forward_photo(message: types.Message):
    if message.caption.startswith("@" + (await bot.me).username):
        words = message.caption.split()
        user = await redis.get(message.from_user.id)
        if user:
            topic = json.loads(user)
            if topic.get(str(message.message_thread_id)):
                if len(words) == 2 and words[1].lower() == 'фото':
                    thread_id = message.reply_to_message.message_thread_id if message.reply_to_message.message_thread_id else None
                    topic_name = None
                    if thread_id in {2, 7, 8, 509, 507}:
                        if thread_id == 2:
                            topic_name = "Турники и брусья"
                            UserClass = Turniki
                        elif thread_id == 7:
                            topic_name = "Для дома парни"
                            UserClass = Homeparni
                        elif thread_id == 8:
                            topic_name = "Для зала девушки"
                            UserClass = Roundpopa
                        elif thread_id == 509:
                            topic_name = 'Для зала парни'
                            UserClass = Gymparni
                        elif thread_id == 507:
                            topic_name = 'Для дома девушки'
                            UserClass = Homegirls
                        with session_scope() as session:
                            user = session.query(User_info).filter_by(tg_id=message.from_user.id).first()
                            if user:
                                measurements = session.query(UserClass).filter_by(user_id=user.id).order_by(
                                    UserClass.date.desc()).first()
                                if measurements:
                                    user_info = f"@{message.from_user.username}" if message.from_user.username else f"{message.from_user.first_name} {message.from_user.last_name}"
                                    caption = f"{user_info}\nТип: {topic_name}\nДата: {datetime.now().strftime('%Y-%m-%d')}\n" \
                                              f"Вес: {measurements.weight + ' кг' if measurements.weight else 'данные не заполнены'}\n" \
                                              f"Рост: {measurements.height + ' см' if measurements.height else 'данные не заполнены'}\n" \
                                              f"Талия: {measurements.waist + ' см' if measurements.waist else 'данные не заполнены'}\n" \
                                              f"Объём руки: {measurements.hand + ' см' if measurements.hand else 'данные не заполнены'}\n" \
                                              f"Объём ноги: {measurements.leg + ' см' if measurements.leg else 'данные не заполнены'}"
                                    photo_id = message.photo[-1].file_id
                                    file_path = await bot.get_file(photo_id)
                                    url = bot.get_file_url(file_path.file_path)
                                    measurements.photo_id = url
                                    session.commit()
                        forward_chat_id = -1002125292289
                        await bot.send_photo(chat_id=forward_chat_id, photo=message.photo[-1].file_id, caption=caption)
                        mes_todel = await message.reply("Ваше фото успешно сохранено")
                        await asyncio.sleep(3)
                        await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
                        await bot.delete_message(chat_id=message.chat.id, message_id=mes_todel.message_id)


PARAMETER_MAPPING = {
    "вес": "weight",
    "рост": "height",
    "рука": "hand",
    "талия": "waist",
    "нога": "leg",
    'пол': 'sex',
    'попа': 'popa'
}
TOPIC_TABLE_MAPPING = {
    2: Turniki,
    7: Homeparni,
    8: Roundpopa,
    507: Homegirls,
    509: Gymparni
}


@dp.message_handler(chat_type=[types.ChatType.SUPERGROUP])
async def process_parameter(message: types.Message, state: FSMContext):
    if message.text.startswith("@" + (await bot.me).username):
        words = message.text.split()
        user = await redis.get(message.from_user.id)
        if user:
            topic = json.loads(user)
            if topic.get(str(message.message_thread_id)):

                if len(words) == 2 and words[1].lower() == 'help':
                    with session_scope() as session:

                        mes_text = session.query(Messages).filter(Messages.message_name == 'help').first().message_text
                        mes_help = await bot.send_message(chat_id=message.chat.id, text=f'{mes_text}',
                                                          reply_to_message_id=message.reply_to_message.message_thread_id)
                        await asyncio.sleep(20)
                        await bot.delete_message(chat_id, message.message_id)
                        await bot.delete_message(chat_id=chat_id, message_id=mes_help.message_id)
                else:
                    try:
                        if len(words) == 3:
                            if words[1].lower() in PARAMETER_MAPPING and words[2].replace('.', '', 1).replace(',', '',
                                                                                                              1).isdigit():
                                parameter = PARAMETER_MAPPING.get(words[1].lower())
                                value = words[2]
                                print(message.reply_to_message.message_thread_id)
                                async with state.proxy() as data:
                                    data['parameter'] = parameter
                                    data['value'] = value

                                thread_id = message.reply_to_message.message_thread_id
                                await save_user_data(message.from_user, message.chat.id, message.message_id, thread_id, state)
                                await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
                            else:
                                raise ValueError("Неверная команда")
                        else:
                            raise ValueError("Неверная команда")
                    except ValueError as e:
                        error_message = await bot.send_message(chat_id=message.chat.id, text=str(e),
                                                               reply_to_message_id=message.reply_to_message.message_id)
                        await asyncio.sleep(5)
                        await bot.delete_message(chat_id, message.message_id)
                        await bot.delete_message(chat_id=message.chat.id, message_id=error_message.message_id)


async def save_user_data(user: types.User, chat_id: int, reply_to_message_id: int, thread_id: int, state: FSMContext):
    async with state.proxy() as data:
        with session_scope() as session:
            existing_user = session.query(User_info).filter(User_info.tg_id == user.id).first()
            if not existing_user:
                new_user = User_info(
                    tg_id=user.id,
                    username=user.username,
                    first_name=user.first_name,
                    last_name=user.last_name,
                    chat_id=str(user.id),
                    date=datetime.now().replace(microsecond=0),
                    sex='',
                )
                session.add(new_user)
                session.commit()
                existing_user = new_user
            else:
                # Обновляем значение пола
                if data['parameter'] == 'sex':
                    existing_user.sex = data['value']
            # поиск последней записи пользователя за сегодня
            topic_table = TOPIC_TABLE_MAPPING.get(thread_id)
            if topic_table:
                # поиск последней записи пользователя за сегодня
                existing_entry = session.query(topic_table).filter(
                    topic_table.user_id == existing_user.id,
                    topic_table.date >= datetime.now().replace(hour=0, minute=0, second=0, microsecond=0),
                    topic_table.date < datetime.now().replace(hour=23, minute=59, second=59, microsecond=999999)
                ).order_by(topic_table.date.desc()).first()

                if existing_entry:
                    # Получаем предыдущее значение
                    previous_value = getattr(existing_entry, data['parameter'], None)
                    # Обновляем запись
                    setattr(existing_entry, data['parameter'], data['value'])
                    session.commit()

                    if previous_value:
                        message = await bot.send_message(chat_id,
                                                         f"Ваши данные успешно обновлены. Предыдущий результат: {previous_value}",
                                                         reply_to_message_id=reply_to_message_id)
                    else:
                        message = await bot.send_message(chat_id, "Ваши данные успешно обновлены",
                                                         reply_to_message_id=reply_to_message_id)
                else:
                    # Поиск предыдущей записи пользователя
                    previous_entry = session.query(topic_table).filter(
                        topic_table.user_id == existing_user.id
                    ).order_by(topic_table.date.desc()).first()

                    if previous_entry:
                        previous_value = getattr(previous_entry, data['parameter'], None)

                        if previous_value:
                            message = await bot.send_message(chat_id,
                                                             f"Ваши данные успешно сохранены. Предыдущий результат: {previous_value}",
                                                             reply_to_message_id=reply_to_message_id)
                        else:
                            message = await bot.send_message(chat_id, "Ваши данные успешно сохранены",
                                                             reply_to_message_id=reply_to_message_id)
                    else:
                        message = await bot.send_message(chat_id, "Ваши данные успешно сохранены",
                                                         reply_to_message_id=reply_to_message_id)

                    # Создаем новую запись
                    new_entry = topic_table(
                        user_id=existing_user.id,
                        date=datetime.now().replace(microsecond=0),
                        **{data['parameter']: data['value']}
                    )
                    session.add(new_entry)
                    session.commit()
            else:
                await bot.send_message("Ошибка")

            await asyncio.sleep(5)
            await bot.delete_message(chat_id, message.message_id)
