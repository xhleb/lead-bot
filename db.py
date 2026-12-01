from sqlalchemy import create_engine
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

    def __repr__(self) -> str:
        return f"Lead(id={self.id!r}, name={self.name!r}, phone={self.phone!r}, task={self.task!r})"

engine = create_engine("sqlite:///leads.db", echo=True)

def save_lead(name:str, phone:str, task:str ):
    with Session(engine) as session, session.begin():
        
        session.add_all([Lead(name=name, phone=phone, task=task)])
#        session.commit() - session.begin() автоматически делает commit при выходе из блока with, если не было исключений
       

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