from pydantic import BaseModel
from typing import Optional, List
from fastapi import APIRouter, HTTPException, status
from sqlalchemy.orm import joinedload
from api.models import Workout, Routine
from api.deps import db_dependancy, user_dependancy


router = APIRouter(
    prefix='/routines',
    tags=['routines']
)


class RoutineBase(BaseModel):
    name: str
    description: Optional[str] = None


class RoutineCreate(RoutineBase):
    workouts: List[int] = []


@router.get('/')
def get_routines(db: db_dependancy, user: user_dependancy):
    return db.query(Routine).options(joinedload(Routine.workouts)).filter(Routine.user_id == user.get('id')).all()


@router.post('/', status_code=status.HTTP_201_CREATED)
def create_routine(db: db_dependancy, user: user_dependancy, routine: RoutineCreate):
    db_routine = Routine(name=routine.name, description=routine.description, user_id=user.get('id'))
    for workout_id in routine.workouts:
        workout = db.query(Workout).filter(Workout.id == workout_id).first()
        if workout:
            db_routine.workouts.append(workout)
    db.add(db_routine)
    db.commit()
    db.refresh(db_routine)
    return db.query(Routine).options(joinedload(Routine.workouts)).filter(Routine.id == db_routine.id).first()


@router.delete('/{routine_id}')
def delete_routine(db: db_dependancy, user: user_dependancy, routine_id: int):
    db_routine = db.query(Routine).filter(Routine.id == routine_id).first()
    if not db_routine:
        raise HTTPException(status_code=404, detail='Routine not found')
    db.delete(db_routine)
    db.commit()
    return {'message': 'Routine deleted'}