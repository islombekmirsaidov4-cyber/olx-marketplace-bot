import asyncio
import aiosqlite

from aiogram import Bot, Dispatcher
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery
)
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from config import BOT_TOKEN, CHANNEL, CHANNEL_LINK, ADMIN_ID
from database import DB, create_db
from states import AdState


bot = Bot(token=BOT_TOKEN)

dp = Dispatcher()


# ========= MENU =========

menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="➕ E'lon berish"),
            KeyboardButton(text="👥 Referalim")
        ],
        [
            KeyboardButton(text="📞 Admin"),
            KeyboardButton(text="📦 E'lonlarim")
        ]
    ],
    resize_keyboard=True
)



# ========= OBUNA =========

def subscribe_keyboard():

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📢 Kanalga obuna bo‘lish",
                    url=CHANNEL_LINK
                )
            ],
            [
                InlineKeyboardButton(
                    text="✅ Tekshirish",
                    callback_data="check_sub"
                )
            ]
        ]
    )



async def check_sub(user_id):

    try:

        member = await bot.get_chat_member(
            chat_id=CHANNEL,
            user_id=user_id
        )

        print("USER STATUS:", member.status)

        return member.status in [
            "member",
            "administrator",
            "creator"
        ]

    except Exception as e:

        print("SUB ERROR:", e)
        return False




# ========= START =========

@dp.message(Command("start"))
async def start(message: Message):

    if not await check_sub(message.from_user.id):

        await message.answer(
            "⚠️ Avval kanalga obuna bo‘ling!",
            reply_markup=subscribe_keyboard()
        )

        return


    await message.answer(
        """
🔥 OLX Marketplace

Xush kelibsiz!
Kerakli bo‘limni tanlang.
""",
        reply_markup=menu
    )




# ========= CHECK =========

@dp.callback_query(lambda c: c.data=="check_sub")
async def check_button(call: CallbackQuery):

    if await check_sub(call.from_user.id):

        await call.message.answer(
            "✅ Obuna tasdiqlandi!",
            reply_markup=menu
        )

    else:

        await call.answer(
            "❌ Obuna topilmadi!",
            show_alert=True
        )




# ========= E'LON QABUL =========

@dp.message(AdState.waiting_ad)
async def receive_ad(
    message: Message,
    state: FSMContext
):

    await bot.send_message(
        ADMIN_ID,
        f"""
🆕 Yangi e'lon

👤 Foydalanuvchi:
{message.from_user.full_name}

🆔 ID:
{message.from_user.id}

📝 Matn:

{message.text}
"""
    )


    await message.answer(
        "✅ E'lon admin ga yuborildi.",
        reply_markup=menu
    )


    await state.clear()




# ========= MENYU =========

@dp.message()
async def menu_handler(
    message: Message,
    state: FSMContext
):


    if message.text=="➕ E'lon berish":

        await message.answer(
            """
➕ E'lon berish

Rasm yoki tayyor e'lon matnini yuboring.

Admin tekshiradi va kanalga chiqaradi.
"""
        )

        await state.set_state(
            AdState.waiting_ad
        )



    elif message.text=="👥 Referalim":

        link = (
            f"https://t.me/OLX_UZ_MarketplaceBot"
            f"?start={message.from_user.id}"
        )

        await message.answer(
            f"""
👥 Referalim

Sizning linkingiz:

{link}

Taklif qiling va bonus oling.
"""
        )



    elif message.text=="📞 Admin":

        await message.answer(
            """
📞 Admin

👤 Islombek

☎️ +998909222753
"""
        )



    elif message.text=="📦 E'lonlarim":

        await message.answer(
            """
📦 E'lonlarim

Hozircha e'lon yo‘q.
"""
        )




# ========= ISHGA TUSHISH =========

async def main():

    await create_db()

    await bot.delete_webhook(
        drop_pending_updates=True
    )


    print(
        "🔥 OLX Marketplace bot ishga tushdi!"
    )


    await dp.start_polling(bot)



if __name__=="__main__":

    asyncio.run(main())