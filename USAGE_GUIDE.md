# 🚀 Complete Usage Guide - Basilisk Combat Intelligence Platform

## Table of Contents

1. [Installation Methods](#installation-methods)
2. [Quick Start](#quick-start)
3. [Step-by-Step Setup](#step-by-step-setup)
4. [API Usage Examples](#api-usage-examples)
5. [Advanced Features](#advanced-features)
6. [Troubleshooting](#troubleshooting)

---

## Installation Methods

### Method 1: Docker (Recommended)

The easiest way to get started:

```bash
# Clone repository
git clone <your-repo-url>
cd basilisk-combat-system

# Start all services
docker-compose up -d

# Check logs
docker-compose logs -f api

# Access API
open http://localhost:8000/docs
```

**That's it!** Docker will:
- Set up PostgreSQL database
- Initialize tables and sample data
- Train ML models
- Start the API server

### Method 2: Manual Installation

For development or custom setups:

```bash
# 1. Clone repository
git clone <your-repo-url>
cd basilisk-combat-system

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup PostgreSQL
# Create database manually or use:
createdb basilisk_db

# 5. Configure environment
cp .env.example .env
# Edit .env with your settings

# 6. Initialize database
python scripts/setup_database.py

# 7. Train ML models
python scripts/train_models.py

# 8. Start server
uvicorn app.main:app --reload
```

---

## Quick Start

### 1. Register and Login

```bash
# Register a new user
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "commander1",
    "email": "commander1@example.com",
    "password": "secure_password"
  }'

# Response includes access token
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGci...",
  "token_type": "bearer",
  "user_id": 1,
  "username": "commander1"
}

# Save the token for subsequent requests
export TOKEN="eyJ0eXAiOiJKV1QiLCJhbGci..."
```

### 2. View Available Fighters

```bash
# List all fighters
curl "http://localhost:8000/fighters" | jq

# Filter by class
curl "http://localhost:8000/fighters?fighter_class=warrior" | jq

# Get specific fighter
curl "http://localhost:8000/fighters/1" | jq
```

### 3. Optimize a Team

```bash
curl -X POST "http://localhost:8000/combat/optimize" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "fighters": [
      {
        "name": "Iron Guardian",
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
        "name": "Arcane Destroyer",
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
      },
      {
        "name": "Shadow Hunter",
        "health": 80,
        "damage": 32,
        "fighter_class": "ranger",
        "special_ability": {
          "name": "Rapid Shot",
          "bonus_damage": 18,
          "cooldown": 3
        },
        "terrain_affinity": {
          "forest": 1.4,
          "mountains": 0.9,
          "swamp": 1.1
        }
      }
    ],
    "config": {
      "terrain": "mountains",
      "basilisk_base_damage": 35,
      "rage_multiplier": 1.07,
      "battle_duration_limit": 50
    },
    "optimization_mode": "balanced"
  }' | jq
```

---

## Step-by-Step Setup

### Step 1: Database Setup

```bash
# Option A: Using script
python scripts/setup_database.py

# Option B: Manual PostgreSQL setup
psql -U postgres << EOF
CREATE DATABASE basilisk_db;
CREATE USER basilisk_user WITH PASSWORD 'basilisk_pass';
GRANT ALL PRIVILEGES ON DATABASE basilisk_db TO basilisk_user;
EOF
```

### Step 2: Environment Configuration

Create `.env` file:

```bash
# Database
DATABASE_URL=postgresql+asyncpg://basilisk_user:basilisk_pass@localhost:5432/basilisk_db

# Security (CHANGE THESE!)
SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
ACCESS_TOKEN_EXPIRE_MINUTES=30

# API
API_HOST=0.0.0.0
API_PORT=8000

# ML
MODEL_PATH=./data/models/
ENABLE_MODEL_TRAINING=true

# Logging
LOG_LEVEL=INFO
```

### Step 3: Train ML Models

```bash
python scripts/train_models.py

# Expected output:
# 🐉 Starting ML Model Training...
# 📊 Generated 10000 battles
# 🤖 Training ML models...
# 📈 Classification Accuracy: 0.8923
# 💾 Models saved
# 🎉 Training complete!
```

### Step 4: Start the Server

```bash
# Development mode (with auto-reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## API Usage Examples

### Using cURL

#### Create Fighter
```bash
curl -X POST "http://localhost:8000/fighters" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Crimson Warrior",
    "health": 130,
    "damage": 28,
    "fighter_class": "warrior",
    "special_ability": {
      "name": "Battle Cry",
      "bonus_damage": 12,
      "cooldown": 3
    },
    "terrain_affinity": {
      "forest": 1.1,
      "mountains": 1.2,
      "swamp": 0.9
    }
  }'
```

#### Get Recommendations
```bash
curl "http://localhost:8000/combat/recommendations/1?terrain=forest&difficulty=normal" | jq
```

#### View Analytics
```bash
# Performance analytics
curl "http://localhost:8000/analytics/performance?days=30" | jq

# Fighter meta analysis
curl "http://localhost:8000/analytics/fighter-meta" | jq

# Basilisk intelligence
curl "http://localhost:8000/analytics/basilisk-intelligence" | jq
```

### Using Python

```python
import requests

BASE_URL = "http://localhost:8000"

# Login
login_response = requests.post(
    f"{BASE_URL}/auth/login",
    json={
        "username": "commander",
        "password": "commander123"
    }
)
token = login_response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Get fighters
fighters = requests.get(f"{BASE_URL}/fighters").json()
print(f"Available fighters: {len(fighters)}")

# Optimize team
optimization_request = {
    "fighters": fighters[:5],  # Use first 5 fighters
    "config": {
        "terrain": "forest",
        "basilisk_base_damage": 30,
        "rage_multiplier": 1.05,
        "battle_duration_limit": 50
    },
    "optimization_mode": "damage"
}

result = requests.post(
    f"{BASE_URL}/combat/optimize",
    json=optimization_request,
    headers=headers
).json()

print(f"Optimal team: {result['optimal_team']}")
print(f"Total damage: {result['algorithm_result']['total_damage']}")
print(f"Victory probability: {result['ml_predictions']['victory_probability']}")
```

### Using JavaScript/Node.js

```javascript
const axios = require('axios');

const BASE_URL = 'http://localhost:8000';

async function main() {
  // Login
  const loginResponse = await axios.post(`${BASE_URL}/auth/login`, {
    username: 'commander',
    password: 'commander123'
  });
  
  const token = loginResponse.data.access_token;
  const headers = { Authorization: `Bearer ${token}` };
  
  // Get fighters
  const fighters = await axios.get(`${BASE_URL}/fighters`);
  console.log(`Available fighters: ${fighters.data.length}`);
  
  // Optimize team
  const optimizationRequest = {
    fighters: fighters.data.slice(0, 5),
    config: {
      terrain: 'mountains',
      basilisk_base_damage: 35,
      rage_multiplier: 1.07,
      battle_duration_limit: 50
    },
    optimization_mode: 'balanced'
  };
  
  const result = await axios.post(
    `${BASE_URL}/combat/optimize`,
    optimizationRequest,
    { headers }
  );
  
  console.log('Optimal team:', result.data.optimal_team);
  console.log('Total damage:', result.data.algorithm_result.total_damage);
  console.log('Strategy:', result.data.strategy);
}

main();
```

---

## Advanced Features

### WebSocket Real-time Battle

```javascript
const WebSocket = require('ws');

const ws = new WebSocket('ws://localhost:8000/ws/battle/battle-123');

ws.on('open', () => {
  console.log('Connected to battle simulation');
  
  // Start battle
  ws.send(JSON.stringify({
    command: 'start_battle',
    fighters: [1, 2, 3],
    config: {
      terrain: 'forest',
      basilisk_base_damage: 30,
      rage_multiplier: 1.05,
      battle_duration_limit: 50
    }
  }));
});

ws.on('message', (data) => {
  const message = JSON.parse(data);
  
  if (message.type === 'turn_update') {
    console.log(`Turn ${message.turn}: ${message.damage} damage`);
  } else if (message.type === 'battle_end') {
    console.log(`Battle ended: ${message.outcome}`);
    ws.close();
  }
});
```

### Batch Operations

```python
# Create multiple fighters
fighters_data = [
    {"name": f"Warrior {i}", "health": 120, "damage": 25, ...}
    for i in range(10)
]

for fighter_data in fighters_data:
    response = requests.post(
        f"{BASE_URL}/fighters",
        json=fighter_data,
        headers=headers
    )
    print(f"Created fighter: {response.json()['id']}")
```

### Performance Monitoring

```bash
# Get system metrics
curl "http://localhost:8000/metrics" | jq

# Check health
curl "http://localhost:8000/health" | jq
```

---

## Troubleshooting

### Database Connection Errors

```bash
# Test database connection
psql -U basilisk_user -d basilisk_db -c "SELECT 1;"

# Check PostgreSQL is running
sudo systemctl status postgresql

# Restart PostgreSQL
sudo systemctl restart postgresql
```

### ML Models Not Loading

```bash
# Check if model files exist
ls -la data/models/

# Retrain models
python scripts/train_models.py

# Verify models
python -c "
from app.ml.models.combat_predictor import CombatPredictionModel
model = CombatPredictionModel()
model.load_models('1.0')
print('Models loaded successfully!')
"
```

### API Not Responding

```bash
# Check if port is in use
lsof -i :8000

# Kill process if needed
kill -9 <PID>

# Check logs
tail -f logs/basilisk.log

# Restart with debug mode
LOG_LEVEL=DEBUG uvicorn app.main:app --reload
```

### Rate Limiting Issues

```bash
# Rate limit error means too many requests
# Wait 1 minute or increase limit in .env:
RATE_LIMIT_PER_MINUTE=200
```

### Docker Issues

```bash
# Rebuild containers
docker-compose down -v
docker-compose up --build

# View logs
docker-compose logs -f api

# Enter container
docker-compose exec api bash

# Check database
docker-compose exec postgres psql -U basilisk_user -d basilisk_db
```

---

## Production Deployment

### Using Gunicorn

```bash
# Install gunicorn
pip install gunicorn

# Run with multiple workers
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile logs/access.log \
  --error-logfile logs/error.log
```

### Using Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name basilisk.example.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /ws/ {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

### Environment Variables for Production

```bash
# .env.production
DATABASE_URL=postgresql+asyncpg://user:pass@prod-db:5432/basilisk_db
SECRET_KEY=<strong-random-secret>
ACCESS_TOKEN_EXPIRE_MINUTES=30
LOG_LEVEL=WARNING
API_HOST=0.0.0.0
API_PORT=8000
RATE_LIMIT_PER_MINUTE=100
```

---

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_api_endpoints.py -v

# Run specific test
pytest tests/test_api_endpoints.py::test_optimize_team -v
```

---

## Support and Resources

- **API Documentation**: http://localhost:8000/docs
- **GitHub Issues**: <your-repo-url>/issues
- **Email Support**: support@basilisk-combat.com

---

**Happy Basilisk Hunting! 🐉⚔️**