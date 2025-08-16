from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class NotificationBase(BaseModel):
    message:str
    
class NotificationCreate(NotificationBase):
    id_utilisateur: int
    
class NotificationOut(BaseModel):
    id_notification: int
    id_utilisateur: int
    id_document: Optional[int]
    message: str
    lecture: bool
    date_notification : datetime
    
    class Config:
        orm_mode = True