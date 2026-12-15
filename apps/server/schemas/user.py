import json
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class UserResponse(BaseModel):
    id:UUID
    username: str
    email:str
    bio:str
    created_at:datetime

    class Config:
        from_attributes = True

    def __str__(self):
        return json.dumps({'id': self.id.__str__(),
                           'username': self.username,
                           'email': self.email,
                           'bio': self.bio,
                           'created_at': self.created_at.isoformat()})


class UserRequest(BaseModel):
    username: str = "TestUser"
    email: str = ""
    password: str
