from database.db import Base
from sqlalchemy import Column,Integer,String,Boolean,DateTime

class User(Base):
    __tablename__="user"
    id=Column(Integer,unique=True,autoincrement=True,primary_key=True)
    username=Column(String(100),nullable=False,unique=True,index=True)
    email=Column(String(100),nullable=False,unique=True)
    password=Column(String(1000),nullable=False)
    is_active = Column(Boolean,default=False)
    is_admin = Column(Boolean,default=False)
    is_superuser = Column(Boolean,default=False)
    failed_login_attempts=Column(Integer,default=0,nullable=False)
    locked_until=Column(
        DateTime,
        nullable=True
    )