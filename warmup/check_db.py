"""Проверка db.py. Менять ничего не нужно.

Запуск из папки lead-bot:  python warmup\\check_db.py   ->  «db.py: всё верно»
Проверка создаёт свою временную базу, твой leads.db она не трогает.
"""

import os
import sqlite3
import sys
import tempfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PHONE = "+37120000000"


def main():
    sys.path.insert(0, str(PROJECT))
    import db

    assert hasattr(db, "Lead"), "нет класса Lead (шаг 1)"
    assert not hasattr(db, "User"), "остался класс User (шаг 1)"
    assert db.Lead.__tablename__ == "leads", "таблица должна называться leads"

    columns = db.Lead.__table__.columns
    assert {"id", "name", "phone", "task"} <= set(columns.keys()), "не хватает столбцов"
    assert columns["phone"].type.python_type is str, "phone должен быть строкой (шаг 2)"
    assert not columns["phone"].nullable, "phone должен быть обязательным (шаг 2)"
    assert hasattr(db, "save_lead"), "нет функции save_lead (шаг 4)"

    db.Base.metadata.create_all(db.engine)
    count = "select count(*) from leads"
    with sqlite3.connect("leads.db") as con:
        before = con.execute(count).fetchone()[0]
    con.close()
    assert before == 0, "import db сам сохраняет заявку: убери сохранение внутрь save_lead (шаг 4)"

    db.save_lead("Anna", PHONE, "need a bot")
    db.save_lead("Ivan", "+371 300", "parse prices")
    con = sqlite3.connect("leads.db")
    rows = con.execute("select name, phone, task from leads order by id").fetchall()
    con.close()
    db.engine.dispose()

    assert rows, "save_lead ничего не сохранила: проверь add и commit (шаг 4)"
    assert rows == [
        ("Anna", PHONE, "need a bot"),
        ("Ivan", "+371 300", "parse prices"),
    ], f"в базе не те данные: {rows}"


if __name__ == "__main__":
    start = os.getcwd()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        os.chdir(tmp)
        try:
            main()
        finally:
            os.chdir(start)
    print("db.py: всё верно")
