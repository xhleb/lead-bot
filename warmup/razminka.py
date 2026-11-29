"""Разминка Вс 29.11 (5 минут). Пиши по памяти, bot.py закрыт.

Вчера в боте была функция answers(message): она решает, ЧТО ответить на сообщение.
Напиши её заново. Менять нужно только код внутри answers().

Что приходит:    message, а его текст лежит в message.text
Что вернуть:
    текст "привет"           ->  "You said: привет"
    стикер (текста нет)      ->  "I only understand text messages."
    одни пробелы или ""      ->  "I only understand text messages."

Если это стикер, message.text равен None.
Функция ничего не отправляет в Telegram, а только возвращает строку.

Запуск из папки lead-bot:  python warmup\\razminka.py   ->  «Разминка: всё верно»
Бот и токен для этого не нужны. Проверки внизу не меняй.
"""


def answers(message):
    if message.text is None or message.text.strip() == "":
        return "I only understand text messages."

    return f"You said: {message.text}"

   


# ---------- ниже ничего не меняй ----------

class FakeMessage:
    """Простая замена сообщения из Telegram: у неё есть только .text"""

    def __init__(self, text):
        self.text = text


if __name__ == "__main__":
    assert answers(FakeMessage("привет")) == "You said: привет", "обычный текст"
    assert answers(FakeMessage(None)) == "I only understand text messages.", "стикер (None)"
    assert answers(FakeMessage("   ")) == "I only understand text messages.", "одни пробелы"
    assert answers(FakeMessage("")) == "I only understand text messages.", "пустая строка"

    print("Разминка: всё верно")
