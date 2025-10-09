"""
Configuration Management for Basilisk Combat Intelligence Platform
"""
from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    # Database Configuration
    database_url: str = "postgresql+asyncpg://neondb_owner:npg_KXPvc1UuH2EJ@ep-flat-moon-a1lecuh2-pooler.ap-southeast-1.aws.neon.tech/neondb"
    
    # API Configuration
    api_title: str = "Basilisk Combat Intelligence API"
    api_version: str = "2.0.0"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_description: str = "Advanced AI-powered platform for optimizing combat against Digital Basilisks"
    
    # Security Configuration
    secret_key: str = "your-secret-key-here-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 300
    
    # ML Configuration
    model_path: str = "./data/models/"
    enable_model_training: bool = True
    prediction_cache_ttl: int = 300  # seconds
    
    # Performance Configuration
    max_workers: int = 4
    request_timeout: int = 30
    rate_limit_per_minute: int = 100
    
    # Logging Configuration
    log_level: str = "INFO"
    log_format: str = "json"
    
    # Redis Configuration (optional)
    redis_url: Optional[str] = None
    
    # CORS Configuration
    cors_origins: list[str] = ["*"]
    
    # Fighter Configuration
    min_team_size: int = 2
    max_team_size: int = 5
    min_fighter_health: int = 10
    max_fighter_health: int = 500
    min_fighter_damage: int = 5
    max_fighter_damage: int = 100
    
    # Battle Configuration
    min_battle_duration: int = 10
    max_battle_duration: int = 100
    basilisk_min_damage: int = 10
    basilisk_max_damage: int = 50
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Global settings instance
settings = get_settings()