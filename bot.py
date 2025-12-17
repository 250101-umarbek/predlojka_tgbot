from aiogram import Bot, Dispatcher, types, F
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import Command
from aiogram.fsm.storage.memory import MemoryStorage
import asyncio

BOT_TOKEN = "8029845266:AAEHIelsImKOlNnLpDaKxeMKET0YUYsV1V8"
GROUP_ID = -5020558804  # ID группы, обязательно начинается с -100

bot = Bot(BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# message_id в группе -> (user_id, private_message_id)
msg_map = {}


# ---------- /start ----------
@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(
        "👋 Привет!\n\n"
        "Отправь сообщение, фото, видео, стикер, гифку, голосовое или музыку — "
        "я перешлю это админу."
    )


# ---------- ПРИЁМ ЛЮБОГО КОНТЕНТА ----------
@dp.message(
    F.chat.type == "private",
    ~F.text.startswith("/")
)
async def receive(message: types.Message):
    user = message.from_user
    name = user.full_name
    username = f"@{user.username}" if user.username else "без username"

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✉ Ответить", callback_data="reply")]
        ]
    )

    # ---------- ЕСЛИ ЭТО ТЕКСТ ----------
    if message.text:
        sent = await bot.send_message(
            GROUP_ID,
            f"📩 От: {name} ({username})\n\n{message.text}",
            reply_markup=keyboard
        )

    # ---------- ЕСЛИ ЭТО МЕДИА ----------
    else:
        caption = f"📩 От: {name} ({username})"
        sent = await bot.copy_message(
            chat_id=GROUP_ID,
            from_chat_id=message.chat.id,
            message_id=message.message_id,
            caption=caption,
            reply_markup=keyboard
        )

    msg_map[sent.message_id] = (user.id, message.message_id)
    await message.answer("✅ Сообщение отправлено")

# ---------- КНОПКА «ОТВЕТИТЬ» ----------
@dp.callback_query(F.data == "reply")
async def reply_button(callback: types.CallbackQuery):
    await callback.answer()  # важно, чтобы кнопка не крутилась
    await callback.message.reply(
        "✏️ Напишите ответ **реплаем** на это сообщение"
    )


# ---------- ОТВЕТ ИЗ ГРУППЫ ПОЛЬЗОВАТЕЛЮ ----------
@dp.message(F.chat.id == GROUP_ID, F.reply_to_message)
async def reply(message: types.Message):
    replied_id = message.reply_to_message.message_id

    if replied_id in msg_map:
        user_id, private_msg_id = msg_map[replied_id]

        await bot.copy_message(
            chat_id=user_id,
            from_chat_id=message.chat.id,
            message_id=message.message_id,
            reply_to_message_id=private_msg_id
        )

        await message.reply("✅ Ответ отправлен")

async def main():
    await dp.start_polling(bot)

asyncio.run(main())
