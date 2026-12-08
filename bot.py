import asyncio
import os
import re


from aiogram import Bot, Dispatcher
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove
from aiogram.filters import   Command, CommandStart 
from dotenv import load_dotenv
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram import F

#importing functions from db.py
from db import (
    Base,
    Lead,
    engine,
    save_lead,
    get_user_tg,
    update_lead,
    update_lead_status_by_id,
    update_lead_status_by_user_id,
)


load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")


if not TOKEN:
    raise RuntimeError("NO BOT_TOKEN in .env")

dp = Dispatcher()

class Form(StatesGroup):
    name = State()
    phone_number = State()
    task = State()
    user_id = State()
    
change_Status_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            
            InlineKeyboardButton(text="Pending", callback_data="status:pending"),
            InlineKeyboardButton(text="Accepted", callback_data="status:accepted"),
            InlineKeyboardButton(text="Rejected", callback_data="status:rejected")
        ]
    ]
)
yes_no_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="Yes", callback_data="yes"),
            InlineKeyboardButton(text="No", callback_data="no")
        ]
    ]
)
# update_not_update_keyboard = InlineKeyboardMarkup(
#     inline_keyboard=[
#         [
#             InlineKeyboardButton(text="Update", callback_data="/update_form"),
#             InlineKeyboardButton(text="leave as it is", callback_data="/do_not_update")
#         ]
#     ]
# ) 
@dp.callback_query(F.data.startswith("status:"))
async def change_status(callback: CallbackQuery) -> None:
    await callback.answer()
    status = callback.data.removeprefix("status:")
    await callback.message.edit_reply_markup(reply_markup=None)

    matched_id = re.search(r"^ID:\s*(\d+)$", callback.message.text, re.MULTILINE)
    matched_user_id = re.search(r"User ID:\s*(\d+)", callback.message.text, re.MULTILINE)

    try:
        if matched_id and matched_id != None:
            lead_id = int(matched_id.group(1))
            update_lead_status_by_id(lead_id, status=status)
        else:
            user_id = int(matched_user_id.group(1))
            update_lead_status_by_user_id(user_id, status=status)

    except Exception as e:
        print(f"An error occurred while updating the lead: {e}")
    await callback.message.answer(f"Saved to {status}.")
    

@dp.callback_query(F.data == "yes")
async def update_existing_form_button(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=None)
    await state.set_state(Form.name)
    await callback.message.answer("Please enter your name:")
                    
@dp.callback_query(F.data == "no")
async def do_not_update_existing_form(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer("Your existing form will not be updated.")
    await state.clear()

#add to find by id or to see every lead


@dp.message(CommandStart())
async def start_check(message: Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    check_for_user = get_user_tg(user_id)

    if check_for_user:
        await message.answer(f"You have already submitted a form, {check_for_user.name},  with data: \n {check_for_user.phone},\n {check_for_user.task},\n {check_for_user.source},\n {check_for_user.status},\n Do you want to update your existing form?", reply_markup=yes_no_keyboard)
    else:
        await state.set_state(Form.name)
        await message.answer("Hello! What is your name?")

# @dp.message(Command("////"))
# async def update_form(message: Message, state: FSMContext) -> None:
#     await state.set_state(Form.name)
#     await message.answer("Hello! What is your name?")
  

@dp.message(Form.name)
async def process_name (message: Message, state : FSMContext) -> None:

    check_result = check_for_text(message)
    if check_result:
        await message.answer(check_result)
        await message.answer("Please enter your name:")
        return 
   
    await state.update_data(name = message.text)
    await state.set_state(Form.phone_number)
    await message.answer("What is your phone number?")

@dp.message(Form.phone_number)
async def process_phone_number(message: Message, state: FSMContext) -> None:
    check_result = check_for_text(message)
    if check_result:
        await message.answer(check_result)
        await message.answer("Please enter your phone number:")
        return 
    
    await state.update_data(phone_number = message.text.strip())
    await state.set_state(Form.task)
    await message.answer("What is your task?")

@dp.message(Form.task)
async def process_task(message:Message, state: FSMContext) -> None:
    check_result = check_for_text(message)
    if check_result:
        await message.answer(check_result)
        await message.answer("Please enter your task:")
        return 
    else:

        data = await state.update_data(task = message.text)
        name = data.get("name")
        phone_number = data.get("phone_number")
        task = data.get("task")
        user_id = message.from_user.id

        existing = get_user_tg(message.from_user.id)
        try:
            if existing:
                update_lead( name=name, phone=phone_number, task=task, user_id=user_id, status="pending", source="telegram")
                await message.answer(f"Thank you, {name}! The task: {task} is updated for {phone_number}.") 
                await state.clear()
            else:

##saving lead to db
            
                save_lead(name=name, phone=phone_number, task=task, user_id=user_id, source="telegram", status="pending")    
                await message.answer(f"Thank you, {name}! The task: {task} is saved for {phone_number}.") 
                await state.clear()
                
        except Exception as e:
            print(e)
            await message.answer(f"Sorry, an error occurred while processing your request. Try again later")
            return

@dp.message()
async def echo(message: Message):
    if check_for_text(message):
        await message.answer(check_for_text(message))
        return
    await message.answer(f"You said: {message.text}")



def check_for_text(message: Message):
     if message.text is None or not message.text.strip():
            if message.sticker is not None:
                return  "I only understand text messages, not stickers."
            else:
                return "I understand only text"

async def main():
    bot = Bot(token=TOKEN)
    Base.metadata.create_all(engine)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())