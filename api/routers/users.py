from pydantic import BaseModel
from fastapi import APIRouter, HTTPException
from api.models import User
from api.deps import db_dependancy, user_dependancy

router = APIRouter(
    prefix='/users',
    tags=['users']
)

class UserSettingsUpdate(BaseModel):
    weight_unit: str
    bodyweight: float
    default_timer: int

@router.get('/me')
def get_user_profile(db: db_dependancy, user: user_dependancy):
    db_user = db.query(User).filter(User.id == user.get('id')).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "id": db_user.id,
        "username": db_user.username,
        "weight_unit": db_user.weight_unit,
        "bodyweight": db_user.bodyweight,
        "default_timer": db_user.default_timer
    }

@router.put('/me/settings')
def update_user_settings(db: db_dependancy, user: user_dependancy, settings: UserSettingsUpdate):
    db_user = db.query(User).filter(User.id == user.get('id')).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db_user.weight_unit = settings.weight_unit
    db_user.bodyweight = settings.bodyweight
    db_user.default_timer = settings.default_timer
    
    db.commit()
    db.refresh(db_user)
    return {
        "weight_unit": db_user.weight_unit,
        "bodyweight": db_user.bodyweight,
        "default_timer": db_user.default_timer
    }
