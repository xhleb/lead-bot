from sqlalchemy import BigInteger, create_engine, select
from sqlalchemy.orm import Session

from sqlalchemy import String
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column





class Base(DeclarativeBase):
    pass

class Lead(Base):
    __tablename__ = "leads"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30))
    phone: Mapped[str] = mapped_column(String(30))
    task: Mapped[str] = mapped_column(String(100))
    user_id: Mapped[int] = mapped_column(BigInteger, unique=True)

    def __repr__(self) -> str:
        return f"Lead(id={self.id!r}, name={self.name!r}, phone={self.phone!r}, task={self.task!r})"

engine = create_engine("sqlite:///leads.db", echo=True)

def save_lead(name:str, phone:str, task:str, user_id:int):
    with Session(engine) as session, session.begin():

        session.add_all([Lead(name=name, phone=phone, task=task, user_id=user_id)])
#        session.commit() - session.begin() автоматически делает commit при выходе из блока with, если не было исключений

def update_lead(name:str, phone:str, task:str, user_id:int):
    with Session(engine) as session, session.begin():
        user = session.execute(select(Lead).where(Lead.user_id == user_id)).scalars().first()
        if user is not None:
            user.name = name
            user.phone = phone
            user.task = task
        

def get_user(user_id:int):
    with Session(engine) as session:
       try:
           user = session.execute(select(Lead).where(Lead.user_id == user_id)).scalars().first()
       except Exception as e:
           print(f"An error occurred while fetching the user: {e}")
           user = None
       return user

if __name__ == "__main__":
    Base.metadata.create_all(engine)

    lead = Lead(
        name = "Anna",
        phone = "+37120000000"
    )
    save_lead(
        name = lead.name , 
        phone = lead.phone,
        task= "need a bot",
        )