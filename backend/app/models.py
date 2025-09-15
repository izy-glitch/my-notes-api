# models.py
#created by Ilayda Zehra Yilmaz

import enum
from datetime import datetime

from sqlalchemy import  Integer, String, Text, ForeignKey, Enum, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import ModelBase


#user roles as defined in the handout (default is AGENT/regular user, ADMINs have global access)
class UserRole(str, enum.Enum):

    ADMIN = "ADMIN"
    AGENT = "AGENT"


# user model
class User(ModelBase):

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key = True)

    # email cannot exceed 254 chars so we used 255 column length due to convention
    email: Mapped[str] = mapped_column(String(255), unique = True, index = True, nullable = False) #also cannot be null and needs to be unique

    # password is stored in hash and 128 characters covers bcrypt/argon2/pbkdf2 encodings
    password_hash: Mapped[str] = mapped_column(String(128), nullable = False) #also cannot be null

    user_role: Mapped[UserRole] = mapped_column(Enum(UserRole), default = UserRole.AGENT, nullable = False) #default role agent (regular user)
    created_on: Mapped[datetime] = mapped_column(DateTime(timezone = True), server_default = func.now()) #timezone awareness

    notes = relationship("Note", back_populates = "owner") # one-to-many relationship with notes (one user-many notes)


# note statuses for asynch
class NoteStatus(str, enum.Enum):

    QUEUED = "queued"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"

#note model
class Note(ModelBase):

    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(Integer, primary_key = True)

    # foreign key to user table, many to one relationship with users (one user-many notes)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable = False, index = True) #indexed for faster listing of notes
    
    #don't allow the text to be null for simplicity of the system as the summary would be complicated to generate (from handout you asked for a simple system)
    raw_text: Mapped[str] = mapped_column(Text, nullable = False) #Text type for long notes 
    
    summary: Mapped[str | None] = mapped_column(Text) #summaries can be null until processed
    status: Mapped[NoteStatus] = mapped_column(Enum(NoteStatus), default = NoteStatus.QUEUED, nullable = False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone = True), server_default  = func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone = True), server_default = func.now(), onupdate = func.now()) 

    owner = relationship("User", back_populates = "notes") # many-to-one relationship with users (one user-many notes)