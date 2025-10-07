"""
Database Setup Script
Initialize database and create sample data
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import create_async_engine
from app.models.database_models import Base, User, Fighter, FighterPerformance
from app.config import settings
from app.auth.security import hash_password
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def create_tables():
    """Create all database tables"""
    logger.info("Creating database tables...")
    
    engine = create_async_engine(settings.database_url, echo=True)
    
    async with engine.begin() as conn:
        # Drop all tables (careful in production!)
        await conn.run_sync(Base.metadata.drop_all)
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
    
    await engine.dispose()
    logger.info("✅ Database tables created successfully")


async def create_sample_users():
    """Create sample users"""
    from app.database import async_session_maker
    
    logger.info("Creating sample users...")
    
    async with async_session_maker() as session:
        # Admin user
        admin = User(
            username="admin",
            email="admin@basilisk.com",
            password_hash=hash_password("admin123"),
            role="admin",
            is_active=True
        )
        session.add(admin)
        
        # Test commander
        commander = User(
            username="commander",
            email="commander@basilisk.com",
            password_hash=hash_password("commander123"),
            role="commander",
            is_active=True
        )
        session.add(commander)
        
        await session.commit()
        logger.info("✅ Sample users created (admin/admin123, commander/commander123)")


async def create_sample_fighters():
    """Create sample fighters"""
    from app.database import async_session_maker
    
    logger.info("Creating sample fighters...")
    
    async with async_session_maker() as session:
        fighters_data = [
            # Warriors
            {
                'name': 'Iron Guardian',
                'health': 150,
                'damage': 25,
                'fighter_class': 'warrior',
                'special_ability': {
                    'name': 'Shield Wall',
                    'damage_reduction': 0.3,
                    'cooldown': 5
                },
                'terrain_affinity': {
                    'forest': 1.0,
                    'mountains': 1.3,
                    'swamp': 0.8
                }
            },
            {
                'name': 'Steel Berserker',
                'health': 120,
                'damage': 30,
                'fighter_class': 'warrior',
                'special_ability': {
                    'name': 'Berserker Rage',
                    'bonus_damage': 15,
                    'cooldown': 4
                },
                'terrain_affinity': {
                    'forest': 1.1,
                    'mountains': 1.2,
                    'swamp': 0.9
                }
            },
            {
                'name': 'Diamond Defender',
                'health': 140,
                'damage': 22,
                'fighter_class': 'warrior',
                'special_ability': {
                    'name': 'Taunt',
                    'damage_reduction': 0.2,
                    'cooldown': 3
                },
                'terrain_affinity': {
                    'forest': 0.9,
                    'mountains': 1.4,
                    'swamp': 0.7
                }
            },
            # Mages
            {
                'name': 'Arcane Destroyer',
                'health': 60,
                'damage': 45,
                'fighter_class': 'mage',
                'special_ability': {
                    'name': 'Fireball',
                    'bonus_damage': 25,
                    'cooldown': 3
                },
                'terrain_affinity': {
                    'forest': 1.2,
                    'mountains': 1.0,
                    'swamp': 1.3
                }
            },
            {
                'name': 'Thunder Sage',
                'health': 55,
                'damage': 48,
                'fighter_class': 'mage',
                'special_ability': {
                    'name': 'Lightning Strike',
                    'bonus_damage': 30,
                    'cooldown': 4
                },
                'terrain_affinity': {
                    'forest': 0.9,
                    'mountains': 1.4,
                    'swamp': 0.8
                }
            },
            {
                'name': 'Frost Wizard',
                'health': 50,
                'damage': 42,
                'fighter_class': 'mage',
                'special_ability': {
                    'name': 'Ice Blast',
                    'bonus_damage': 22,
                    'cooldown': 3
                },
                'terrain_affinity': {
                    'forest': 1.0,
                    'mountains': 1.3,
                    'swamp': 0.9
                }
            },
            # Rangers
            {
                'name': 'Shadow Hunter',
                'health': 80,
                'damage': 32,
                'fighter_class': 'ranger',
                'special_ability': {
                    'name': 'Rapid Shot',
                    'bonus_damage': 18,
                    'cooldown': 3
                },
                'terrain_affinity': {
                    'forest': 1.4,
                    'mountains': 0.9,
                    'swamp': 1.1
                }
            },
            {
                'name': 'Eagle Eye',
                'health': 75,
                'damage': 35,
                'fighter_class': 'ranger',
                'special_ability': {
                    'name': 'Poison Arrow',
                    'bonus_damage': 15,
                    'cooldown': 2
                },
                'terrain_affinity': {
                    'forest': 1.3,
                    'mountains': 1.1,
                    'swamp': 1.0
                }
            },
            {
                'name': 'Forest Stalker',
                'health': 85,
                'damage': 28,
                'fighter_class': 'ranger',
                'special_ability': {
                    'name': 'Trap',
                    'bonus_damage': 22,
                    'cooldown': 4
                },
                'terrain_affinity': {
                    'forest': 1.5,
                    'mountains': 0.8,
                    'swamp': 1.2
                }
            },
            # Additional fighters for variety
            {
                'name': 'Crimson Knight',
                'health': 130,
                'damage': 27,
                'fighter_class': 'warrior',
                'special_ability': {
                    'name': 'Battle Cry',
                    'bonus_damage': 12,
                    'cooldown': 3
                },
                'terrain_affinity': {
                    'forest': 1.1,
                    'mountains': 1.1,
                    'swamp': 1.1
                }
            },
            {
                'name': 'Void Sorcerer',
                'health': 52,
                'damage': 50,
                'fighter_class': 'mage',
                'special_ability': {
                    'name': 'Shadow Bolt',
                    'bonus_damage': 28,
                    'cooldown': 3
                },
                'terrain_affinity': {
                    'forest': 1.1,
                    'mountains': 1.1,
                    'swamp': 1.4
                }
            },
            {
                'name': 'Swift Archer',
                'health': 78,
                'damage': 33,
                'fighter_class': 'ranger',
                'special_ability': {
                    'name': 'Multi-Shot',
                    'bonus_damage': 20,
                    'cooldown': 3
                },
                'terrain_affinity': {
                    'forest': 1.2,
                    'mountains': 1.2,
                    'swamp': 1.0
                }
            }
        ]
        
        for fighter_data in fighters_data:
            fighter = Fighter(**fighter_data, is_active=True)
            session.add(fighter)
            await session.flush()
            
            # Create performance record
            performance = FighterPerformance(
                fighter_id=fighter.id,
                total_battles=0,
                victories=0,
                total_damage=0.0,
                avg_damage_per_battle=0.0
            )
            session.add(performance)
        
        await session.commit()
        logger.info(f"✅ Created {len(fighters_data)} sample fighters")


async def main():
    """Main setup function"""
    logger.info("🐉 Starting Basilisk Database Setup...")
    
    try:
        # Create tables
        await create_tables()
        
        # Create sample data
        await create_sample_users()
        await create_sample_fighters()
        
        logger.info("🎉 Database setup complete!")
        logger.info("\nLogin credentials:")
        logger.info("  Admin: admin / admin123")
        logger.info("  Commander: commander / commander123")
        
    except Exception as e:
        logger.error(f"❌ Setup failed: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())