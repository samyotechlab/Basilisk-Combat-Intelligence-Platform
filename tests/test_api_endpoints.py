"""
Test Suite for API Endpoints
"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.main import app
from app.database import get_db
from app.models.database_models import Base
from app.config import settings

# Test database URL
TEST_DATABASE_URL = "postgresql+asyncpg://test_user:test_pass@localhost:5432/test_basilisk_db"

# Create test engine
test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


@pytest.fixture
async def test_db():
    """Create test database"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield
    
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client(test_db):
    """Create test client"""
    async def override_get_db():
        async with TestSessionLocal() as session:
            yield session
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest.fixture
async def auth_token(client):
    """Get authentication token"""
    # Register user
    register_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpass123"
    }
    response = await client.post("/auth/register", json=register_data)
    assert response.status_code == 201
    
    data = response.json()
    return data["access_token"]


# ============ Authentication Tests ============

@pytest.mark.asyncio
async def test_register_user(client):
    """Test user registration"""
    user_data = {
        "username": "newuser",
        "email": "newuser@example.com",
        "password": "password123"
    }
    
    response = await client.post("/auth/register", json=user_data)
    assert response.status_code == 201
    
    data = response.json()
    assert "access_token" in data
    assert data["username"] == "newuser"


@pytest.mark.asyncio
async def test_register_duplicate_username(client):
    """Test registration with duplicate username"""
    user_data = {
        "username": "duplicate",
        "email": "user1@example.com",
        "password": "password123"
    }
    
    # First registration
    response1 = await client.post("/auth/register", json=user_data)
    assert response1.status_code == 201
    
    # Second registration with same username
    user_data["email"] = "user2@example.com"
    response2 = await client.post("/auth/register", json=user_data)
    assert response2.status_code == 400


@pytest.mark.asyncio
async def test_login(client, auth_token):
    """Test user login"""
    login_data = {
        "username": "testuser",
        "password": "testpass123"
    }
    
    response = await client.post("/auth/login", json=login_data)
    assert response.status_code == 200
    
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_credentials(client, auth_token):
    """Test login with invalid credentials"""
    login_data = {
        "username": "testuser",
        "password": "wrongpassword"
    }
    
    response = await client.post("/auth/login", json=login_data)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user(client, auth_token):
    """Test getting current user info"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = await client.get("/auth/me", headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"


# ============ Fighter Management Tests ============

@pytest.mark.asyncio
async def test_create_fighter(client, auth_token):
    """Test fighter creation"""
    fighter_data = {
        "name": "Test Warrior",
        "health": 100,
        "damage": 30,
        "fighter_class": "warrior",
        "special_ability": {
            "name": "Shield Bash",
            "damage_reduction": 0.2,
            "cooldown": 3
        },
        "terrain_affinity": {
            "forest": 1.0,
            "mountains": 1.2,
            "swamp": 0.8
        }
    }
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = await client.post("/fighters", json=fighter_data, headers=headers)
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Warrior"
    assert data["fighter_class"] == "warrior"


@pytest.mark.asyncio
async def test_get_fighter(client, auth_token):
    """Test getting fighter by ID"""
    # Create fighter first
    fighter_data = {
        "name": "Test Mage",
        "health": 60,
        "damage": 45,
        "fighter_class": "mage",
        "special_ability": {
            "name": "Fireball",
            "bonus_damage": 20,
            "cooldown": 3
        },
        "terrain_affinity": {
            "forest": 1.2,
            "mountains": 1.0,
            "swamp": 1.3
        }
    }
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    create_response = await client.post("/fighters", json=fighter_data, headers=headers)
    fighter_id = create_response.json()["id"]
    
    # Get fighter
    response = await client.get(f"/fighters/{fighter_id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["name"] == "Test Mage"
    assert "total_battles" in data


@pytest.mark.asyncio
async def test_list_fighters(client, auth_token):
    """Test listing fighters"""
    # Create multiple fighters
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    for i in range(3):
        fighter_data = {
            "name": f"Fighter {i}",
            "health": 100,
            "damage": 30,
            "fighter_class": "warrior",
            "special_ability": {
                "name": "Attack",
                "bonus_damage": 10,
                "cooldown": 3
            },
            "terrain_affinity": {
                "forest": 1.0,
                "mountains": 1.0,
                "swamp": 1.0
            }
        }
        await client.post("/fighters", json=fighter_data, headers=headers)
    
    # List fighters
    response = await client.get("/fighters")
    assert response.status_code == 200
    
    data = response.json()
    assert len(data) >= 3


@pytest.mark.asyncio
async def test_list_fighters_with_filters(client, auth_token):
    """Test listing fighters with filters"""
    response = await client.get("/fighters?fighter_class=warrior&min_damage=25")
    assert response.status_code == 200


# ============ Combat Optimization Tests ============

@pytest.mark.asyncio
async def test_optimize_team(client, auth_token):
    """Test team optimization"""
    optimization_request = {
        "fighters": [
            {
                "name": "Warrior",
                "health": 150,
                "damage": 25,
                "fighter_class": "warrior",
                "special_ability": {
                    "name": "Shield Wall",
                    "damage_reduction": 0.3,
                    "cooldown": 5
                },
                "terrain_affinity": {
                    "forest": 1.0,
                    "mountains": 1.3,
                    "swamp": 0.8
                }
            },
            {
                "name": "Mage",
                "health": 60,
                "damage": 45,
                "fighter_class": "mage",
                "special_ability": {
                    "name": "Fireball",
                    "bonus_damage": 25,
                    "cooldown": 3
                },
                "terrain_affinity": {
                    "forest": 1.2,
                    "mountains": 1.0,
                    "swamp": 1.3
                }
            }
        ],
        "config": {
            "terrain": "mountains",
            "basilisk_base_damage": 30,
            "rage_multiplier": 1.05,
            "battle_duration_limit": 50
        },
        "optimization_mode": "balanced"
    }
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = await client.post("/combat/optimize", json=optimization_request, headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    
    assert "optimal_team" in data
    assert "algorithm_result" in data
    assert "ml_predictions" in data
    assert "battle_simulation" in data
    assert "strategy" in data


# ============ Health Check Tests ============

@pytest.mark.asyncio
async def test_health_check(client):
    """Test health check endpoint"""
    response = await client.get("/health")
    assert response.status_code == 200
    
    data = response.json()
    assert "status" in data
    assert "api_status" in data
    assert "database_status" in data


@pytest.mark.asyncio
async def test_root_endpoint(client):
    """Test root endpoint"""
    response = await client.get("/")
    assert response.status_code == 200
    
    data = response.json()
    assert "message" in data
    assert "Basilisk" in data["message"]


# ============ Analytics Tests ============

@pytest.mark.asyncio
async def test_performance_analytics(client):
    """Test performance analytics endpoint"""
    response = await client.get("/analytics/performance?days=30")
    assert response.status_code == 200
    
    data = response.json()
    assert "total_battles" in data
    assert "victory_rate" in data


@pytest.mark.asyncio
async def test_fighter_meta_analysis(client):
    """Test fighter meta analysis"""
    response = await client.get("/analytics/fighter-meta")
    assert response.status_code == 200
    
    data = response.json()
    assert "top_fighters" in data
    assert "best_combinations" in data
    assert "class_win_rates" in data


# ============ Error Handling Tests ============

@pytest.mark.asyncio
async def test_404_not_found(client):
    """Test 404 error"""
    response = await client.get("/nonexistent-endpoint")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_unauthorized_access(client):
    """Test unauthorized access"""
    fighter_data = {
        "name": "Unauthorized Fighter",
        "health": 100,
        "damage": 30,
        "fighter_class": "warrior",
        "special_ability": {"name": "Attack", "cooldown": 3},
        "terrain_affinity": {"forest": 1.0, "mountains": 1.0, "swamp": 1.0}
    }
    
    response = await client.post("/fighters", json=fighter_data)
    assert response.status_code == 403


if __name__ == "__main__":
    pytest.main([__file__, "-v"])