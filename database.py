import os
import sys

from sqlalchemy import create_engine, Column, Integer, Float, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()


class Record(Base):
    __tablename__ = 'records'
    id = Column(Integer, primary_key=True)
    rank = Column(Integer)
    year = Column(Integer)
    work_days = Column(Integer)
    worked_days = Column(Integer)
    oklad = Column(Float)
    salary = Column(Float)
    bonus = Column(Boolean)


def db_path():
    base = os.path.dirname(sys.executable if getattr(sys, 'frozen', False)
                           else os.path.abspath(__file__))
    return os.path.join(base, 'harvest.db')


engine = create_engine(f'sqlite:///{db_path()}')
Base.metadata.create_all(engine)
session = sessionmaker(bind=engine)()

MROT = 15279
RANKS = {1: 1.00, 2: 1.05, 3: 1.10, 4: 1.15}
BONUS = 0.10
PREV_SALARY = 32000
