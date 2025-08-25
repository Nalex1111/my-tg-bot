import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton

API_TOKEN = '7547798018:AAGMHOCHNCi5QIXAXiPLgyJrEk964YeMbPY'

ADMIN_ID = 6036088759

TIKTOK_LINK = "https://www.tiktok.com/@nalexpaabg"
TELEGRAM_CHANNEL_LINK = "https://t.me/nalexpabg"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

user_ids = set()

class StreamStates(StatesGroup):
    waiting_for_link = State()

@dp.message(Command("start"))
async def cmd_start(message: Message):
    user_ids.add(message.from_user.id)
    
    tiktok_button = InlineKeyboardButton(
        text="🎵 TikTok",
        url=TIKTOK_LINK
    )
    tg_channel_button = InlineKeyboardButton(
        text="📢 Telegram канал",
        url=TELEGRAM_CHANNEL_LINK
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [tiktok_button],
        [tg_channel_button]
    ])
    
    welcome_text = (
        "✨ Привет! Добро пожаловать в мир Nalex! ✨\n\n"
        "Здесь ты узнаешь о всех новых стримах первым! 🔔\n"
        "Подписывайся на канал и следи за TikTok! 🙌"
    )
    
    await message.answer(
        welcome_text,
        reply_markup=keyboard
    )

@dp.message(Command("стрим", "stream"))
async def cmd_stream(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        await message.answer("🚫 У вас нет прав для использования этой команды.")
        return
    
    user_ids.add(message.from_user.id)
    await message.answer("🔗 Отправьте ссылку на стрим.")
    await state.set_state(StreamStates.waiting_for_link)

@dp.message(StateFilter(StreamStates.waiting_for_link), F.text)
async def process_stream_link(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        await message.answer("🚫 У вас нет прав для использования этой команды.")
        await state.clear()
        return
    
    stream_link = message.text
    success_count = 0

    stream_button = InlineKeyboardButton(
        text="🔥 Перейти к стриму! 🔥",
        url=stream_link
    )
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[stream_button]])

    notification_text = (
        "🎉 НОВЫЙ СТРИМ НАЧАЛСЯ! 🎉\n\n"
        "🚀 Не упусти шанс и присоединяйся прямо сейчас!\n"
        "🎁 Вас ждут призы и крутые моменты!"
    )

    for user_id in user_ids:
        try:
            await bot.send_message(
                user_id,
                notification_text,
                reply_markup=keyboard
            )
            success_count += 1
        except Exception as e:
            logging.warning(f"Не удалось отправить сообщение пользователю {user_id}: {e}")

    await state.clear()

    await message.answer(f"✅ Рассылка завершена! Сообщение получили {success_count} человек. 🚀")

if __name__ == "__main__":
    dp.run_polling(bot)