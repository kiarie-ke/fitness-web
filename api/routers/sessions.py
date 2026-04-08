from fastapi import APIRouter, status, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from api.models import WorkoutSession, SetLog, Routine, Workout
from api.deps import db_dependancy, user_dependancy

router = APIRouter(
    prefix='/sessions',
    tags=['sessions']
)

# Schemas
class SessionCreate(BaseModel):
    routine_id: Optional[int] = None

class SetCreate(BaseModel):
    workout_id: int
    reps: int
    weight: float

# Endpoints
@router.post('/', status_code=status.HTTP_201_CREATED)
def start_session(db: db_dependancy, user: user_dependancy, session: SessionCreate):
    db_session = WorkoutSession(user_id=user.get('id'), routine_id=session.routine_id)
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session

@router.post('/{session_id}/sets', status_code=status.HTTP_201_CREATED)
def log_set(db: db_dependancy, user: user_dependancy, session_id: int, set_data: SetCreate):
    # Verify session belongs to user
    session = db.query(WorkoutSession).filter(WorkoutSession.id == session_id, WorkoutSession.user_id == user.get('id')).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    db_set = SetLog(
        session_id=session_id,
        workout_id=set_data.workout_id,
        reps=set_data.reps,
        weight=set_data.weight
    )
    db.add(db_set)
    db.commit()
    db.refresh(db_set)
    return db_set

@router.delete('/{session_id}/sets/{set_id}')
def delete_set(db: db_dependancy, user: user_dependancy, session_id: int, set_id: int):
    # Verify session belongs to user
    session = db.query(WorkoutSession).filter(WorkoutSession.id == session_id, WorkoutSession.user_id == user.get('id')).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    db_set = db.query(SetLog).filter(SetLog.id == set_id, SetLog.session_id == session_id).first()
    if not db_set:
        raise HTTPException(status_code=404, detail="Set not found")
        
    db.delete(db_set)
    db.commit()
    return {"message": "Set deleted"}

@router.put('/{session_id}/complete')
def complete_session(db: db_dependancy, user: user_dependancy, session_id: int):
    session = db.query(WorkoutSession).filter(WorkoutSession.id == session_id, WorkoutSession.user_id == user.get('id')).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    session.is_completed = True
    db.commit()
    db.refresh(session)
    return session

@router.get('/')
def get_sessions(db: db_dependancy, user: user_dependancy):
    # Return all sessions, ordering by date DESC
    sessions = db.query(WorkoutSession).filter(
        WorkoutSession.user_id == user.get('id'),
        WorkoutSession.is_completed == True
    ).order_by(WorkoutSession.date.desc()).all()
    
    # Format beautifully for the history page
    result = []
    for s in sessions:
        sets = db.query(SetLog).filter(SetLog.session_id == s.id).all()
        routine = db.query(Routine).filter(Routine.id == s.routine_id).first() if s.routine_id else None
        
        # Calculate volume for the session
        total_volume = sum(log.reps * log.weight for log in sets)
        
        result.append({
            "id": s.id,
            "date": s.date,
            "routine_name": routine.name if routine else "Custom Workout",
            "total_sets": len(sets),
            "total_volume": total_volume
        })
    return result

@router.get('/{session_id}')
def get_session_details(db: db_dependancy, user: user_dependancy, session_id: int):
    session = db.query(WorkoutSession).filter(WorkoutSession.id == session_id, WorkoutSession.user_id == user.get('id')).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    sets = db.query(SetLog).filter(SetLog.session_id == session_id).all()
    
    # Add workout name to the sets response for easy frontend rendering
    sets_formatted = []
    for s in sets:
        workout = db.query(Workout).filter(Workout.id == s.workout_id).first()
        sets_formatted.append({
            "id": s.id,
            "workout_id": s.workout_id,
            "workout_name": workout.name if workout else "Unknown",
            "reps": s.reps,
            "weight": s.weight
        })

    return {
        "id": session.id,
        "routine_id": session.routine_id,
        "is_completed": session.is_completed,
        "date": session.date,
        "sets": sets_formatted
    }
