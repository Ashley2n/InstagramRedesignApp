from datetime import timedelta

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import Select, inspect
from sqlalchemy.exc import DatabaseError
from sqlalchemy.orm import Session
from typing import Annotated, List

from apps.server.core.database import Base, engine, get_session
from apps.server.models import User
from apps.server.schemas.JWT_models import Token
from apps.server.schemas.user import UserResponse, UserRequest
from apps.server.utils.Constants import ACCESS_TOKEN_EXPIRE_MINUTES
from apps.server.utils.auth.auth_functions import create_access_token

Base.metadata.create_all(bind=engine)

db_dependency = Annotated[Session, Depends(get_session)]
app = FastAPI()

@app.get("/")
def home():

    with Session(bind=engine) as session:
        stmt = Select(User)
        names = []

        for user in session.scalars(stmt).all():
            names.append(user.username)
            print(user.username)
    return {"message": "API Running", 'created':names.__str__()}

@app.get("/users/", response_model=List[UserResponse])
def get_users(db: db_dependency):
    raw_users = db.scalars(Select(User))

    users = list[UserResponse]()

    for row in raw_users:
        users.append( UserResponse(
            id=row.id,
            username=row.username,
            email=row.email,
            bio=row.bio,
            created_at=row.created_at,
        ) )
        print("Row Data"+ users.__str__())

    return users

@app.post('/new_user')
def new_user(db: db_dependency, user: UserRequest):


    try:

        test_user = User(
            username=user.username,
            email=user.email,
            password_hash=user.password

        )
        db.add(test_user)
        db.commit()

        # created_user = session.query(User).first()
        return {"message": "User Added", "created_user": test_user}
    except DatabaseError as e:
        db.rollback()
        return {"message": "User Not Created", "error": e}

@app.post('/token')
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()) -> Token:
    user = authenticate_user(db: db_dependency, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": user.username}, expires_delta=access_token_expires)

    return Token(access_token=access_token, token_type="bearer")
