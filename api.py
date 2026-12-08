
from pydantic import BaseModel, ConfigDict

from pydantic import BaseModel

from fastapi import FastAPI, HTTPException
import httpx
import os

import db
from bot import TOKEN as BOT_TOKEN
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from bot import change_Status_keyboard
app = FastAPI()

class LeadOut(BaseModel):
  ##esce ne ponimju vot eto chastj
  model_config = ConfigDict(from_attributes=True)

  id: int
  name: str
  phone: str
  task: str
  source: str
  status: str
  time: str
  user_id: int | None = None




@app.get("/")
async def root():
    return { "status": "ok", "message": "Server is running" }


@app.get("/get_data", response_model=LeadOut)
async def get_data(user_id: int) -> LeadOut:
    try:
        user = db.get_user_tg(user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to retrieve user data") from e
    

    if user is None:
        try:
            user = db.get_user(user_id)
        except Exception as e:
             raise HTTPException(status_code=404, detail="User not found")

    return LeadOut.model_validate(user)


async def send_telegramm_message(name: str, phone: str, task: str, source: str, status: str, id: int | None, user_id: int | None = None):
    text = (
        f"New lead received:\n"
        f"ID: {id}\n"
        f"Name: {name}\n"
        f"Phone: {phone}\n"
        f"Task: {task}\n"
        f"Source: {source}\n"
        f"Status: {status}\n"
        f"User ID: {user_id}\n"
        f"Time: {db.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
   
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    chat_id = os.getenv("ADMIN_CHAT_ID")
    if not chat_id:
        raise RuntimeError("ADMIN_CHAT_ID is not set")
    payload = {
        "chat_id": chat_id,
        "text": text,
        "reply_markup": change_Status_keyboard.model_dump(exclude_none=True)
    }
    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=payload)
        if response.status_code != 200:
            try:
                error_body = response.json()
            except ValueError:
                error_body = {}

            description = (
                error_body.get("description")
                if isinstance(error_body, dict)
                else None
            )
            if not isinstance(description, str) or not description:
                description = "No error details returned"

            raise HTTPException(
                status_code=response.status_code,
                detail=f"Telegram API error: {description}",
            )

    
@app.post("/save_data")


async def save_data(name: str, phone: str, task: str, source: str, status: str | None = "pending", user_id: int | None = None,):
        
    try:
        db.save_lead(name=name, phone=phone, task=task, user_id=user_id, source=source, status=status)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to save data")

    try:
        get_user = db.get_user_tg(user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to retrieve user data")

    try:
        await send_telegramm_message(name=name, phone=phone, task=task, source=source, status=status, user_id=user_id, id=get_user.id if get_user else None)
        
    except HTTPException as e:
        raise e
    
    print(f"Message sent to Telegram for user {user_id}")
    return {"message": f"Data saved successfully for user {user_id}"}


