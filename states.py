from aiogram.fsm.state import State, StatesGroup


class AdState(StatesGroup):

    photo = State()
    title = State()
    price = State()
    location = State()
    phone = State()