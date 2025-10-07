"""
SQLAlchemy Database Models for Basilisk Combat Intelligence Platform
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, ARRAY, JSON, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime
import uuid

Base = declarative_base()


class User(Base):
    """User/Commander model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="commander", nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)


class Fighter(Base):
    """Fighter model with stats and abilities"""
    __tablename__ = "fighters"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    health = Column(Integer, nullable=False)
    damage = Column(Integer, nullable=False)
    fighter_class = Column(String(20), nullable=False, index=True)
    special_ability = Column(JSONB, nullable=False)
    terrain_affinity = Column(JSONB, nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    __table_args__ = (
        CheckConstraint('health > 0', name='check_health_positive'),
        CheckConstraint('damage > 0', name='check_damage_positive'),
        CheckConstraint("fighter_class IN ('warrior', 'mage', 'ranger')", name='check_fighter_class'),
    )


class Battle(Base):
    """Battle record with complete history"""
    __tablename__ = "battles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    commander_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    fighter_ids = Column(ARRAY(Integer), nullable=False)
    terrain = Column(String(50), nullable=False, index=True)
    basilisk_config = Column(JSONB, nullable=False)
    total_damage = Column(Float, nullable=False)
    battle_duration = Column(Float, nullable=False)
    outcome = Column(String(20), nullable=False, index=True)
    battle_log = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    __table_args__ = (
        CheckConstraint("outcome IN ('victory', 'defeat', 'timeout')", name='check_outcome'),
    )


class MLPrediction(Base):
    """ML model predictions for tracking accuracy"""
    __tablename__ = "ml_predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    battle_id = Column(UUID(as_uuid=True), ForeignKey("battles.id"), nullable=True)
    model_name = Column(String(100), nullable=False, index=True)
    model_version = Column(String(20), nullable=False)
    prediction_data = Column(JSONB, nullable=False)
    confidence_score = Column(Float, nullable=True)
    actual_outcome = Column(String(20), nullable=True)
    prediction_accuracy = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        CheckConstraint('confidence_score BETWEEN 0 AND 1', name='check_confidence_range'),
    )


class ModelPerformance(Base):
    """ML model performance metrics"""
    __tablename__ = "model_performance"
    
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(100), nullable=False, index=True)
    model_version = Column(String(20), nullable=False)
    accuracy = Column(Float, nullable=False)
    precision_score = Column(Float, nullable=True)
    recall = Column(Float, nullable=True)
    f1_score = Column(Float, nullable=True)
    training_date = Column(DateTime(timezone=True), nullable=False)
    evaluation_date = Column(DateTime(timezone=True), server_default=func.now())


class FighterPerformance(Base):
    """Cached fighter performance statistics"""
    __tablename__ = "fighter_performance"
    
    id = Column(Integer, primary_key=True, index=True)
    fighter_id = Column(Integer, ForeignKey("fighters.id"), nullable=False, unique=True)
    total_battles = Column(Integer, default=0)
    victories = Column(Integer, default=0)
    total_damage = Column(Float, default=0.0)
    avg_damage_per_battle = Column(Float, default=0.0)
    best_terrain = Column(String(50), nullable=True)
    synergy_partners = Column(JSONB, nullable=True)
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class UserPreferences(Base):
    """User preferences and settings"""
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    preferred_fighter_classes = Column(ARRAY(String(50)), nullable=True)
    favorite_terrain = Column(String(50), nullable=True)
    strategy_style = Column(String(30), nullable=True)
    notification_settings = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())