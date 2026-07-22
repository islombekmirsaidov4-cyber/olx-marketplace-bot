import asyncio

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

from config import (
    BOT_TOKEN,
    CHANNEL,
    CHANNEL_LINK,
    ADMIN_ID,
    ADMIN_PHONE
)

from database import create_db
from states import AdState


bot = Bot(token=BOT_TOKEN)

dp = Dispatcher()


# ================= MENU =================

menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="➕ E'lon berish"),
            KeyboardButton(text="👥 Referalim")
        ],
        [
            KeyboardButton(text="📦 E'lonlarim"),
            KeyboardButton(text="📞 Admin")
        ]
    ],
    resize_keyboard=True
)


# ================= OBUNA =================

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
            CHANNEL,
            user_id
        )

        return member.status in [
            "member",
            "administrator",
            "creator"
        ]

    except Exception as e:
        print(e)
        return False



# ================= START =================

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

Bu yangi avlod Telegram bozori 🚀
""",
        reply_markup=menu
    )



# ================= CHECK =================

@dp.callback_query(lambda c: c.data == "check_sub")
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
        )# ================= E'LON BERISH =================

@dp.message(lambda m: m.text == "➕ E'lon berish")
async def add_ad(message: Message, state: FSMContext):

    await message.answer(
        "📸 E'lon rasmini yuboring"
    )

    await state.set_state(
        AdState.photo
    )


# ================= RASM =================

@dp.message(AdState.photo)
async def get_photo(message: Message, state: FSMContext):

    if not message.photo:

        await message.answer(
            "❌ Rasm yuboring"
        )
        return


    await state.update_data(
        photo=message.photo[-1].file_id
    )


    await message.answer(
        "📝 E'lon nomini yozing"
    )


    await state.set_state(
        AdState.title
    )


# ================= NOM =================

@dp.message(AdState.title)
async def get_title(message: Message, state: FSMContext):

    await state.update_data(
        title=message.text
    )


    await message.answer(
        "💵 Narxini yozing"
    )


    await state.set_state(
        AdState.price
    )



# ================= NARX =================

@dp.message(AdState.price)
async def get_price(message: Message, state: FSMContext):

    await state.update_data(
        price=message.text
    )


    await message.answer(
        "📍 Manzilni yozing"
    )


    await state.set_state(
        AdState.location
    )



# ================= MANZIL =================

@dp.message(AdState.location)
async def get_location(message: Message, state: FSMContext):

    await state.update_data(
        location=message.text
    )


    await message.answer(
        "📞 Telefon raqamingizni yozing"
    )


    await state.set_state(
        AdState.phone
    )# ================= TELEFON =================

@dp.message(AdState.phone)
async def get_phone(message: Message, state: FSMContext):

    data = await state.get_data()

    photo = data["photo"]
    title = data["title"]
    price = data["price"]
    location = data["location"]
    phone = message.text


    caption = f"""
📣 *{title}*
⚙️ *HOLATI:* ✅ Yaxshi
💵 *NARXI:* 💰 {price} so‘m
📍 *MANZIL:* 📌 {location}
📞 *TELEFON:* ☎️ {phone}
━━━━━━━━━━━━━━
🔥 *OLX Marketplace*
Bu yangi avlod Telegram bozori 🚀
📢 Kanal:
{CHANNEL_LINK}
👨🏻‍💼 *Admin:*
☎️ {ADMIN_PHONE}
"""


    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Kanalga chiqarish",
                    callback_data="approve"
                )
            ],
            [
                InlineKeyboardButton(
                    text="❌ Bekor qilish",
                    callback_data="cancel"
                )
            ]
        ]
    )


    await bot.send_photo(
        ADMIN_ID,
        photo,
        caption=caption,
        reply_markup=keyboard
    )


    await message.answer(
        "✅ E'lon admin tekshiruviga yuborildi!",
        reply_markup=menu
    )


    await state.clear()



# ================= TASDIQLASH =================

@dp.callback_query(lambda c: c.data == "approve")
async def approve(call: CallbackQuery):

    await bot.copy_message(
        chat_id=CHANNEL,
        from_chat_id=call.message.chat.id,
        message_id=call.message.message_id
    )


    await call.answer(
        "✅ Kanalga chiqarildi!"
    )



# ================= BEKOR =================

@dp.callback_query(lambda c: c.data == "cancel")
async def cancel(call: CallbackQuery):

    await call.message.delete()

    await call.answer(
        "❌ E'lon bekor qilindi"
    )# ================= REFERAL =================

@dp.message(lambda m: m.text == "👥 Referalim")
async def referal(message: Message):

    link = (
        f"https://t.me/OLX_UZ_MarketplaceBot"
        f"?start={message.from_user.id}"
    )


    await message.answer(
        f"""
👥 *Referal tizim*

Sizning shaxsiy linkingiz:

{link}

Do‘stlaringizni taklif qiling 🚀
""",
        parse_mode="Markdown"
    )



# ================= E'LONLARIM =================

@dp.message(lambda m: m.text == "📦 E'lonlarim")
async def my_ads(message: Message):

    await message.answer(
        """
📦 *E'lonlarim*

Hozircha e'lonlaringiz yo‘q.
""",
        parse_mode="Markdown"
    )



# ================= ADMIN =================

@dp.message(lambda m: m.text == "📞 Admin")
async def admin(message: Message):

    await message.answer(
        f"""
📞 *Admin bilan aloqa*

👨🏻‍💼 Islombek

☎️ {ADMIN_PHONE}
""",
        parse_mode="Markdown"
    )



# ================= START BOT =================

async def main():

    await create_db()


    await bot.delete_webhook(
        drop_pending_updates=True
    )


    print(
        "🔥 OLX Marketplace ishga tushdi!"
    )


    await dp.start_polling(bot)



if __name__ == "__main__":

    asyncio.run(main())