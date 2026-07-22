from aiogram import Router
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from states import AdState
from database import DB
from config import CHANNEL, CHANNEL_LINK

import aiosqlite


router = Router()



@router.message(AdState.category)
async def category(message: Message, state: FSMContext):

    await state.update_data(
        category=message.text
    )

    await message.answer(
        "📝 E'lon nomini kiriting:"
    )

    await state.set_state(
        AdState.title
    )



@router.message(AdState.title)
async def title(message: Message, state: FSMContext):

    await state.update_data(
        title=message.text
    )

    await message.answer(
        "📄 Tavsif yozing:"
    )

    await state.set_state(
        AdState.description
    )



@router.message(AdState.description)
async def description(message: Message, state: FSMContext):

    await state.update_data(
        description=message.text
    )

    await message.answer(
        "💰 Narxini kiriting:"
    )

    await state.set_state(
        AdState.price
    )



@router.message(AdState.price)
async def price(message: Message, state: FSMContext):

    await state.update_data(
        price=message.text
    )

    await message.answer(
        "📸 Rasm yuboring:"
    )

    await state.set_state(
        AdState.photo
    )



@router.message(AdState.photo)
async def photo(message: Message, state: FSMContext):

    if not message.photo:
        await message.answer(
            "❌ Rasm yuboring!"
        )
        return


    await state.update_data(
        photo=message.photo[-1].file_id
    )


    await message.answer(
        "📞 Telefon raqam kiriting:"
    )


    await state.set_state(
        AdState.phone
    )



@router.message(AdState.phone)
async def phone(message: Message, state: FSMContext):

    await state.update_data(
        phone=message.text
    )


    await message.answer(
        "📍 Lokatsiyani kiriting:"
    )


    await state.set_state(
        AdState.location
    )



@router.message(AdState.location)
async def location(message: Message, state: FSMContext):

    data = await state.get_data()


    caption = f"""
🔥 YANGI E'LON

📂 Kategoriya:
{data['category']}

📝 Nomi:
{data['title']}

📄 Tavsif:
{data['description']}

💰 Narx:
{data['price']}

📞 Telefon:
{data['phone']}

📍 Lokatsiya:
{message.text}


────────────

📢 OLX Marketplace
{CHANNEL_LINK}
"""


    async with aiosqlite.connect(DB) as db:

        await db.execute(
            """
            INSERT INTO ads
            (
            user_id,
            photo,
            title,
            price,
            location,
            description,
            phone
            )
            VALUES(?,?,?,?,?,?,?)
            """,

            (
            message.from_user.id,
            data["photo"],
            data["title"],
            data["price"],
            message.text,
            data["description"],
            data["phone"]
            )

        )

        await db.commit()



    await message.answer_photo(
        photo=data["photo"],
        caption=caption
    )



    await message.bot.send_photo(
        chat_id=CHANNEL,
        photo=data["photo"],
        caption=caption
    )


    await message.answer(
        "✅ E'lon joylandi!"
    )


    await state.clear()