import asyncio
import os 


from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters import   CommandStart
from dotenv import load_dotenv
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup


#importing functions from db.py
from db import Base, Lead, engine, save_lead


load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")


if not TOKEN:
    raise RuntimeError("NO BOT_TOKEN in .env")

dp = Dispatcher()

class Form(StatesGroup):
    name = State()
    phone_number = State()
    task = State()


@dp.message(CommandStart())
async def start(message: Message, state: FSMContext) -> None:
    await state.set_state(Form.name)
    await message.answer("Hello! What is your name?")

@dp.message(Form.name)
async def process_name (message: Message, state : FSMContext) -> None:
    await state.update_data(name = message.text)
    await state.set_state(Form.phone_number)
    await message.answer("What is your phone number?")

@dp.message(Form.phone_number)
async def process_phone_number(message: Message, state: FSMContext) -> None:
    await state.update_data(phone_number = message.text.strip())
    await state.set_state(Form.task)
    await message.answer("What is your task?")

@dp.message(Form.task)
async def process_task(message:Message, state: FSMContext) -> None:
    data = await state.update_data(task = message.text)
    name = data.get("name")
    phone_number = data.get("phone_number")
    task = data.get("task")
##saving lead to db
    try:
        save_lead(name=name, phone=phone_number, task=task)     
    except Exception as e:
        await message.answer(f"An error occurred while saving the lead: {e}, Try again later")
        return

    await state.clear()

    await message.answer(f"Thank you, {name}! The task: {task} is saved for {phone_number}.")


@dp.message()
async def echo(message: Message):
    text = answers(message)
    await message.answer(f"{text}")

def answers(message: Message):
    if message.text is None or not message.text.strip():
        if message.sticker is not None:
            return  "I only understand text messages, not stickers."
        else:
            return "I understand only text"
    else:
        return f"You said: {message.text}"
    


async def main():
    bot = Bot(token=TOKEN)
    Base.metadata.create_all(engine)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())