"""
Pydantic Models for Request/Response Validation
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any, Literal
from datetime import datetime
from uuid import UUID


# ============ Authentication Models ============

class UserCredentials(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)

class UserRegistration(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., pattern=r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    password: str = Field(..., min_length=6)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    username: str


class User(BaseModel):
    id: int
    username: str
    email: str
    role: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============ Fighter Models ============

class SpecialAbility(BaseModel):
    name: str
    damage: Optional[int] = None
    damage_reduction: Optional[float] = None
    bonus_damage: Optional[int] = None
    cooldown: int = Field(..., ge=1)


class TerrainAffinity(BaseModel):
    forest: float = Field(default=1.0, ge=0.1, le=2.0)
    mountains: float = Field(default=1.0, ge=0.1, le=2.0)
    swamp: float = Field(default=1.0, ge=0.1, le=2.0)


class FighterCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    health: int = Field(..., ge=10, le=500)
    damage: int = Field(..., ge=5, le=100)
    fighter_class: Literal["warrior", "mage", "ranger"]
    special_ability: SpecialAbility
    terrain_affinity: TerrainAffinity


class FighterResponse(BaseModel):
    id: int
    name: str
    health: int
    damage: int
    fighter_class: str
    special_ability: Dict[str, Any]
    terrain_affinity: Dict[str, float]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class FighterWithPerformance(FighterResponse):
    total_battles: int = 0
    victories: int = 0
    win_rate: float = 0.0
    avg_damage: float = 0.0


class FighterUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    health: Optional[int] = Field(None, ge=10, le=500)
    damage: Optional[int] = Field(None, ge=5, le=100)
    is_active: Optional[bool] = None


# ============ Battle Configuration Models ============

class BattleConfig(BaseModel):
    terrain: Literal["forest", "mountains", "swamp"]
    basilisk_base_damage: int = Field(..., ge=10, le=50)
    rage_multiplier: float = Field(..., ge=1.0, le=1.2)
    battle_duration_limit: int = Field(..., ge=10, le=100)


# ============ Optimization Models ============

class OptimizationRequest(BaseModel):
    fighters: List[FighterCreate]
    config: BattleConfig
    optimization_mode: Literal["damage", "survival", "balanced"] = "balanced"
    
    @validator('fighters')
    def validate_fighter_count(cls, v):
        if len(v) < 2:
            raise ValueError("Must provide at least 2 fighters")
        return v


class BattleSimulation(BaseModel):
    duration: int
    damage_breakdown: Dict[str, float]
    synergy_bonuses: Dict[str, float]
    survival_probability: float
    special_abilities_used: Dict[str, int]


class AlgorithmResult(BaseModel):
    total_damage: float
    computation_time_ms: float
    algorithm_used: str
    nodes_explored: int


class MLPredictions(BaseModel):
    victory_probability: float
    expected_damage: float
    confidence_score: float
    risk_factors: List[str]


class OptimizationResponse(BaseModel):
    optimal_team: List[int]
    algorithm_result: AlgorithmResult
    ml_predictions: MLPredictions
    battle_simulation: BattleSimulation
    strategy: str
    alternative_teams: List[Dict[str, Any]]
    tactical_insights: List[str]


# ============ Battle Prediction Models ============

class BattlePredictionRequest(BaseModel):
    team_fighters: List[int]
    config: BattleConfig


class BattlePredictionResponse(BaseModel):
    victory_probability: float
    expected_damage: float
    battle_duration: float
    confidence_scores: Dict[str, float]
    risk_factors: List[str]
    tactical_insights: List[str]


# ============ Battle History Models ============

class BattleRecord(BaseModel):
    commander_id: Optional[int] = None
    fighter_ids: List[int]
    terrain: str
    basilisk_config: Dict[str, Any]
    total_damage: float
    battle_duration: float
    outcome: Literal["victory", "defeat", "timeout"]
    battle_log: Optional[Dict[str, Any]] = None


class BattleResponse(BaseModel):
    id: UUID
    commander_id: Optional[int]
    fighter_ids: List[int]
    terrain: str
    total_damage: float
    battle_duration: float
    outcome: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============ Analytics Models ============

class PerformanceAnalytics(BaseModel):
    total_battles: int
    victory_rate: float
    avg_response_time_ms: float
    ml_model_accuracy: float
    active_users: int
    total_fighters:int
    avg_damage:float

class FighterMetaAnalysis(BaseModel):
    top_fighters: List[Dict[str, Any]]
    best_combinations: List[Dict[str, Any]]
    terrain_strategies: Dict[str, Any]
    class_win_rates: Dict[str, float]


class BasiliskIntelligence(BaseModel):
    adaptive_patterns: List[str]
    weakness_opportunities: List[str]
    evolution_predictions: List[str]
    counter_strategies: List[str]


# ============ System Health Models ============

class HealthCheck(BaseModel):
    status: str
    api_status: str
    database_status: str
    ml_models_status: str
    cache_status: str
    timestamp: datetime


class SystemMetrics(BaseModel):
    uptime_seconds: float
    total_requests: int
    avg_response_time_ms: float
    error_rate: float
    active_connections: int