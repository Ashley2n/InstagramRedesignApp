from typing import Annotated

from fastapi import Depends
from sqlalchemy import Select
from sqlalchemy.orm import Session

from apps.server.core.database import get_session
from apps.server.models import User

db_dependency = Annotated[Session, Depends(get_session)]

def get_user_by_name(db:db_dependency, username: str):
    return db.execute(Select(User).where(User.username == username)).scalar()