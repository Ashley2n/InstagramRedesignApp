from datetime import timedelta, datetime, timezone
from typing import Annotated
from pwdlib import PasswordHash


import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt import InvalidTokenError
from sqlalchemy.orm import Session

from apps.server.core.database import get_session
from apps.server.models import User
from apps.server.schemas.JWT_models import TokenData
from apps.server.services.db_queries import get_user_by_name, db_dependency
from apps.server.utils.Constants import SECRET_KEY, ALGORITHM

oauth2_schema = OAuth2PasswordBearer(tokenUrl="token")
password_hash = PasswordHash.recommended()

def create_hashed_password(password: str) -> str:
    return password_hash.hash(password)
def verify_password(plain_password: str, hashed_password: str):
    return password_hash.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)

    to_encode.update({"exp": expire})
    encode_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encode_jwt


async def get_current_user(token: Annotated[str, Depends(oauth2_schema)], db: db_dependency):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except InvalidTokenError:
        raise credentials_exception
    user = get_user_by_name(db, username=token_data.username)

    if user is None:
        raise credentials_exception
    return user


def authenticate_user(db:db_dependency, username: str, password: str):
    user = get_user_by_name(db, username=username)
    if not User:
        verify_password(password, create_hashed_password("password"))
        return  False
    if verify_password(password, user.hashed_password):
        return False

    return user