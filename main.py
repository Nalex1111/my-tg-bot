# bot.py — PUBG UC inline shop (aiogram v3, FSM для PUBG ID)
import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

# === Настройки ===
BOT_TOKEN = "8297843401:AAEACHnDLNXHqxUfXFR_0jEffeQ9zuxv0rQ"   # <-- сюда свой токен
ADMIN_USER_ID = 6036088759          # <-- сюда свой Telegram ID (цифры, не 000)

# Пакеты UC (UC : цена ₽)
PACKS = [
    (60, 81),
    (120, 162),
    (180, 243),
    (325, 410),
    (385, 491),
    (660, 815),
    (720, 896),
    (985, 1239),
    (1320, 1630),
    (1800, 2049),
    (1920, 2212),
    (3850, 4130),
    (5650, 6290),
    (8100, 8190),
    (9900, 10240),
    (12010, 12299),
    (16200, 16380),
    (24300, 24570),
    (32400, 32760),
    (40500, 40950),
    (81000, 81900),
]

# === FSM ===
class BuyUC(StatesGroup):
    waiting_for_pubg_id = State()

# === Клавиатура ===
def menu_keyboard():
    rows = []
    for uc, price in PACKS:
        rows.append([
            InlineKeyboardButton(
                text=f"{uc} UC — {price} ₽",
                callback_data=f"buy:{uc}:{price}"
            )
        ])
    return InlineKeyboardMarkup(inline_keyboard=rows)

# === Хендлеры ===
async def cmd_start(message: Message):
    await message.answer(
        "<b>NALEX UC 24/7</b>\nВыбери нужный пак UC 👇",
        reply_markup=menu_keyboard(),
        parse_mode=ParseMode.HTML
    )

# обработка кнопки "Купить"
async def on_buy(c: CallbackQuery, state: FSMContext):
    _, uc, price = c.data.split(":")
    await state.update_data(uc=uc, price=price)

    await c.message.answer(
        f"Ты выбрал <b>{uc} UC</b> за <b>{price} ₽</b>.\n\n"
        "✍ Введи свой <b>PUBG ID</b>:",
        parse_mode=ParseMode.HTML
    )
    await state.set_state(BuyUC.waiting_for_pubg_id)
    await c.answer()

# получение PUBG ID от пользователя
async def process_pubg_id(message: Message, state: FSMContext, bot: Bot):
    pubg_id = message.text.strip()

    # Проверка PUBG ID
    if not pubg_id.isdigit() or not (6 <= len(pubg_id) <= 15):
        await message.answer(
            "❌ Некорректный PUBG ID.\n"
            "ID должен содержать только цифры (от 6 до 15).\n"
            "Попробуй ещё раз:"
        )
        return  # остаёмся в состоянии ожидания

    data = await state.get_data()
    uc = data["uc"]
    price = data["price"]

    buyer = message.from_user
    buyer_tag = f"@{buyer.username}" if buyer.username else f"id:{buyer.id}"

    # Отправляем админу по ID пользователя
    text_admin = (
        f"🛒 <b>Новый заказ!</b>\n"
        f"Покупатель: {buyer_tag}\n"
        f"Выбрал: <b>{uc} UC</b> за <b>{price} ₽</b>\n"
        f"PUBG ID: <code>{pubg_id}</code>"
    )
    try:
        await bot.send_message(ADMIN_USER_ID, text_admin, parse_mode=ParseMode.HTML)
    except Exception as e:
        print(f"Ошибка отправки сообщения админу: {e}")
        await message.answer("❌ Произошла ошибка при отправке заявки. Свяжитесь с администратором.")

    # Подтверждаем пользователю
    await message.answer(
        f"✅ Твоя заявка на {uc} UC отправлена админу.\n"
        f"PUBG ID: <code>{pubg_id}</code>\n"
        f"Скоро с тобой свяжутся.",
        parse_mode=ParseMode.HTML
    )

    await state.clear()


# === Запуск ===
async def main():
    bot = Bot(BOT_TOKEN)
    dp = Dispatcher()

    dp.message.register(cmd_start, CommandStart())
    dp.callback_query.register(on_buy, F.data.startswith("buy:"))
    dp.message.register(process_pubg_id, BuyUC.waiting_for_pubg_id)

    print("Bot started...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())