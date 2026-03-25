from aiogram import Bot, Dispatcher
from aiogram.contrib.fsm_storage.memory import MemoryStorage

TOKEN = '6700471174:AAHTUrxop5s5WPhFikoCNXmuQGAE4FSER8w' #Токен Серёги (основной)
chat_id = '-1001964953235'

bot = Bot(token=TOKEN)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)
