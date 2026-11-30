"""Разминка Пн 30.11 (5 минут). Пиши по памяти, bot.py закрыт.

Вчера в боте была функция process_task: последний шаг анкеты.
Напиши её заново. Менять нужно только код внутри process_task().

К этому шагу имя и телефон уже сохранены в state под ключами "name" и "phone_number".
В message.text лежит задача, например "need a bot".

Что должна сделать функция:
    1. сохранить задачу в state под ключом "task" и получить словарь со всеми ответами;
    2. достать из словаря имя, телефон и задачу;
    3. очистить состояние;
    4. отправить ответ:
       "Thank you, Anna! The task: need a bot is saved for +371 200."
       (вместо Anna, need a bot и +371 200 — ответы из словаря)

Вспомни, где нужен await, а где нет.
Декоратор @dp.message(...) здесь не нужен.

Запуск из папки lead-bot:  python warmup\\razminka.py   ->  «Разминка: всё верно»
Бот и токен для этого не нужны. Проверки внизу не меняй.
"""

import asyncio




async def process_task(message, state):
    data = await state.update_data(task=message.text)
    task = data.get("task")
    name = data.get("name")
    phone_number = data.get("phone_number")

    await state.clear()
    return await message.answer(f"Thank you, {name}! The task: {task} is saved for {phone_number}.")


# ---------- ниже ничего не меняй ----------

class FakeMessage:
    """Замена сообщения из Telegram: запоминает ответы вместо отправки"""

    def __init__(self, text):
        self.text = text
        self.sent = []

    async def answer(self, text):
        self.sent.append(text)


class FakeState:
    """Замена state: хранит ответы в обычном словаре"""

    def __init__(self, data):
        self.data = dict(data)
        self.cleared = False

    async def update_data(self, **kwargs):
        self.data.update(kwargs)
        return dict(self.data)

    async def clear(self):
        self.data = {}
        self.cleared = True


async def check(name, phone, task):
    message = FakeMessage(task)
    state = FakeState({"name": name, "phone_number": phone})
    await process_task(message, state)
    expected = f"Thank you, {name}! The task: {task} is saved for {phone}."
    assert message.sent, "ответ не отправлен"
    assert message.sent == [expected], f"не тот ответ: {message.sent}"
    assert state.cleared, "состояние не очищено"


if __name__ == "__main__":
    asyncio.run(check("Anna", "+371 200", "need a bot"))
    asyncio.run(check("Ivan", "+371 300", "parse prices"))

    print("Разминка: всё верно")
