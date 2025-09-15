# db.py
# created by Ilayda Zehra Yilmaz

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DATABASE_URL = os.getenv("DATABASE_URL") or "sqlite:////data/local.db" 

# SQLite needs extra args
extra_args = {}
if DATABASE_URL.startswith("sqlite"):
    extra_args = {"check_same_thread": False } 


# database engine creation
db_engine = create_engine(
    DATABASE_URL,
    connect_args = extra_args,
    echo = False,       
    future = True
)


#creates a new session for each request
SessionMaker = sessionmaker(
    bind = db_engine,
    autocommit = False,
    autoflush = False,
    future = True

)

#base class for models (all models will inherit from this class)
class ModelBase(DeclarativeBase):
    pass
