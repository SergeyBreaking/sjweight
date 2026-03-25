from contextlib import contextmanager
import psycopg2
from sqlalchemy import create_engine, Column, Integer, String, Boolean, BigInteger, DateTime, Float, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker

db_url = "postgresql+psycopg2://kramer:GrenZX123456@94.124.78.52:5432/sjbody_user_control"
# db_url = "postgresql+psycopg2://kramer:GrenZX123456@80.89.239.246:5432/user_params_control"
engine = create_engine(db_url, pool_size=100, max_overflow=25, pool_recycle=60, pool_pre_ping=True)
Session = sessionmaker(bind=engine)
Base = declarative_base()


def create_all_tables():
    Base.metadata.create_all(engine)


@contextmanager
def session_scope():
    session = Session()
    try:
        yield session
        session.commit()
    except:
        session.rollback()
        raise
    finally:
        session.close()


class User_info(Base):
    __tablename__ = 'user_info'
    id = Column(BigInteger, primary_key=True)
    tg_id = Column(BigInteger)
    username = Column(String)
    first_name = Column(String)
    last_name = Column(String)
    sex = Column(String)
    chat_id = Column(String)
    date = Column(DateTime)


class Messages(Base):
    __tablename__ = 'messages'
    id = Column(BigInteger, primary_key=True)
    message_name = Column(String)
    message_text = Column(String)


class Turniki(Base):
    __tablename__ = 'turniki'
    id = Column(BigInteger, primary_key=True)
    user_id = Column(BigInteger, ForeignKey('user_info.id'))
    weight = Column(String)
    height = Column(String)
    waist = Column(String)
    hand = Column(String)
    leg = Column(String)
    popa = Column(String)
    photo_id = Column(String)
    date = Column(DateTime)


class Homeparni(Base):
    __tablename__ = 'homeparni'
    id = Column(BigInteger, primary_key=True)
    user_id = Column(BigInteger, ForeignKey('user_info.id'))
    weight = Column(String)
    height = Column(String)
    waist = Column(String)
    hand = Column(String)
    leg = Column(String)
    popa = Column(String)
    photo_id = Column(String)
    date = Column(DateTime)


class Roundpopa(Base):
    __tablename__ = 'roundpopa'
    id = Column(BigInteger, primary_key=True)
    user_id = Column(BigInteger, ForeignKey('user_info.id'))
    weight = Column(String)
    height = Column(String)
    waist = Column(String)
    hand = Column(String)
    leg = Column(String)
    popa = Column(String)
    photo_id = Column(String)
    date = Column(DateTime)

class Gymparni(Base):
    __tablename__ = 'gymparni'
    id = Column(BigInteger, primary_key=True)
    user_id = Column(BigInteger, ForeignKey('user_info.id'))
    weight = Column(String)
    height = Column(String)
    waist = Column(String)
    hand = Column(String)
    leg = Column(String)
    popa = Column(String)
    photo_id = Column(String)
    date = Column(DateTime)

class Homegirls(Base):
    __tablename__ = 'homegirls'
    id = Column(BigInteger, primary_key=True)
    user_id = Column(BigInteger, ForeignKey('user_info.id'))
    weight = Column(String)
    height = Column(String)
    waist = Column(String)
    hand = Column(String)
    leg = Column(String)
    popa = Column(String)
    photo_id = Column(String)
    date = Column(DateTime)
