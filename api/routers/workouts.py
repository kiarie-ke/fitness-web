from pydantic import BaseModel
from typing import Optional
from fastapi import APIRouter, status, HTTPException
from api.models import Workout, WorkoutSession, SetLog
from api.deps import db_dependancy, user_dependancy
from sqlalchemy import desc

router = APIRouter(
    prefix='/workouts',
    tags=['workouts']
)


class WorkoutBase(BaseModel):
    name: str
    description: Optional[str] = None
    muscle_group: Optional[str] = 'Other'
    category: Optional[str] = 'Other'


class WorkoutCreate(WorkoutBase):
    pass


@router.get('/{workout_id}')
def get_workout(db: db_dependancy, user: user_dependancy, workout_id: int):
    return db.query(Workout).filter(Workout.id == workout_id).first()


@router.get('/{workout_id}/history')
def get_workout_history(db: db_dependancy, user: user_dependancy, workout_id: int):
    # Find the most recent session where this user did this specific workout
    last_session = db.query(WorkoutSession).join(SetLog).filter(
        WorkoutSession.user_id == user.get('id'),
        SetLog.workout_id == workout_id,
        WorkoutSession.is_completed == True
    ).order_by(desc(WorkoutSession.date)).first()

    if not last_session:
        return None
        
    # Get all sets for that workout in that session
    sets = [s for s in last_session.sets if s.workout_id == workout_id]
    if not sets:
        return None
        
    best_set = max(sets, key=lambda s: s.weight)
    
    return {
        "date": last_session.date,
        "weight": best_set.weight,
        "reps": best_set.reps,
        "total_sets": len(sets)
    }



@router.get('/')
def get_workouts(db: db_dependancy, user: user_dependancy):
    return db.query(Workout).all()


@router.post('/', status_code=status.HTTP_201_CREATED)
def create_workout(db: db_dependancy, user: user_dependancy, workout: WorkoutCreate):
    db_workout = Workout(**workout.model_dump(), user_id=user.get('id'))
    db.add(db_workout)
    db.commit()
    db.refresh(db_workout)
    return db_workout


@router.delete('/{workout_id}')
def delete_workout(db: db_dependancy, user: user_dependancy, workout_id: int):
    db_workout = db.query(Workout).filter(Workout.id == workout_id).first()
    if not db_workout:
        raise HTTPException(status_code=404, detail='Workout not found')
    db.delete(db_workout)
    db.commit()
    return {'message': 'Workout deleted'}