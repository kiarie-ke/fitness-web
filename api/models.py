from sqlalchemy import Column, Integer, String, ForeignKey, Table, DateTime, Boolean, Float
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime


workout_routine_association = Table(
    'workout_routine', Base.metadata,
    Column('workout_id', Integer, ForeignKey('workouts.id')),
    Column('routine_id', Integer, ForeignKey('routines.id'))
    )

class User(Base):
    __tablename__='users'
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    weight_unit = Column(String, default='kg')
    bodyweight = Column(Float, default=0.0)
    default_timer = Column(Integer, default=60)
    sessions = relationship('WorkoutSession', back_populates='user')

class Workout(Base):
    __tablename__= 'workouts'
    id = Column(Integer, primary_key=True, index=True) 
    user_id = Column(Integer, ForeignKey('users.id'))   
    name = Column(String, index=True)
    description = Column(String, index=True)
    muscle_group = Column(String, default='Other')
    category = Column(String, default='Other')
    routines = relationship('Routine', secondary=workout_routine_association, back_populates='workouts')

class Routine(Base):
    __tablename__= 'routines'
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    name = Column(String, index=True)
    description = Column(String, index=True)
    workouts = relationship(
        'Workout',
        secondary=workout_routine_association,
        back_populates='routines'
    )
    sessions = relationship('WorkoutSession', back_populates='routine')

class WorkoutSession(Base):
    __tablename__ = 'workout_sessions'
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    routine_id = Column(Integer, ForeignKey('routines.id'), nullable=True) # Optional link back to the routine
    date = Column(DateTime, default=datetime.utcnow)
    is_completed = Column(Boolean, default=False)
    
    user = relationship('User', back_populates='sessions')
    routine = relationship('Routine', back_populates='sessions')
    sets = relationship('SetLog', back_populates='session', cascade='all, delete-orphan')

class SetLog(Base):
    __tablename__ = 'set_logs'
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey('workout_sessions.id'))
    workout_id = Column(Integer, ForeignKey('workouts.id')) # The specific exercise
    reps = Column(Integer, default=0)
    weight = Column(Float, default=0.0)
    
    session = relationship('WorkoutSession', back_populates='sets')
    workout = relationship('Workout')
