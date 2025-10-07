"""
Battle Repository - Database operations for battles
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, desc
from typing import List, Optional, Dict
from uuid import UUID
from app.models.database_models import Battle, Fighter
from app.models.pydantic_models import BattleRecord
import logging

logger = logging.getLogger(__name__)


class BattleRepository:
    """Repository for Battle database operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def save_battle(self, battle: BattleRecord) -> UUID:
        """Save a battle record"""
        db_battle = Battle(
            commander_id=battle.commander_id,
            fighter_ids=battle.fighter_ids,
            terrain=battle.terrain,
            basilisk_config=battle.basilisk_config,
            total_damage=battle.total_damage,
            battle_duration=battle.battle_duration,
            outcome=battle.outcome,
            battle_log=battle.battle_log
        )
        
        self.db.add(db_battle)
        await self.db.commit()
        await self.db.refresh(db_battle)
        
        logger.info(f"Saved battle: {db_battle.id}, outcome: {db_battle.outcome}")
        return db_battle.id
    
    async def get_battle_by_id(self, battle_id: UUID) -> Optional[Battle]:
        """Get battle by ID"""
        result = await self.db.execute(
            select(Battle).where(Battle.id == battle_id)
        )
        return result.scalar_one_or_none()
    
    async def get_battle_history(self, commander_id: Optional[int] = None,
                                terrain: Optional[str] = None,
                                outcome: Optional[str] = None,
                                limit: int = 50,
                                offset: int = 0) -> List[Battle]:
        """Get battle history with filtering"""
        query = select(Battle)
        
        filters = []
        if commander_id is not None:
            filters.append(Battle.commander_id == commander_id)
        if terrain:
            filters.append(Battle.terrain == terrain)
        if outcome:
            filters.append(Battle.outcome == outcome)
        
        if filters:
            query = query.where(and_(*filters))
        
        query = query.order_by(desc(Battle.created_at)).limit(limit).offset(offset)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_battle_analytics(self, days: int = 30) -> Dict:
        """Generate comprehensive battle analytics"""
        from datetime import datetime, timedelta
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Total battles
        total_result = await self.db.execute(
            select(func.count(Battle.id)).where(Battle.created_at >= cutoff_date)
        )
        total_battles = total_result.scalar()
        
        # Victory rate
        victory_result = await self.db.execute(
            select(func.count(Battle.id)).where(
                and_(
                    Battle.created_at >= cutoff_date,
                    Battle.outcome == 'victory'
                )
            )
        )
        victories = victory_result.scalar()
        victory_rate = victories / total_battles if total_battles > 0 else 0
        
        # Average damage
        avg_damage_result = await self.db.execute(
            select(func.avg(Battle.total_damage)).where(Battle.created_at >= cutoff_date)
        )
        avg_damage = avg_damage_result.scalar() or 0
        
        # Average duration
        avg_duration_result = await self.db.execute(
            select(func.avg(Battle.battle_duration)).where(Battle.created_at >= cutoff_date)
        )
        avg_duration = avg_duration_result.scalar() or 0
        
        # Terrain distribution
        terrain_result = await self.db.execute(
            select(Battle.terrain, func.count(Battle.id))
            .where(Battle.created_at >= cutoff_date)
            .group_by(Battle.terrain)
        )
        terrain_distribution = dict(terrain_result.all())
        
        # Outcome distribution
        outcome_result = await self.db.execute(
            select(Battle.outcome, func.count(Battle.id))
            .where(Battle.created_at >= cutoff_date)
            .group_by(Battle.outcome)
        )
        outcome_distribution = dict(outcome_result.all())
        
        return {
            'total_battles': total_battles,
            'victories': victories,
            'victory_rate': victory_rate,
            'avg_damage': float(avg_damage),
            'avg_duration': float(avg_duration),
            'terrain_distribution': terrain_distribution,
            'outcome_distribution': outcome_distribution,
            'days_analyzed': days
        }
    
    async def get_user_battle_stats(self, user_id: int) -> Dict:
        """Get detailed battle statistics for a specific user"""
        # Total battles
        total_result = await self.db.execute(
            select(func.count(Battle.id)).where(Battle.commander_id == user_id)
        )
        total_battles = total_result.scalar()
        
        if total_battles == 0:
            return {
                'total_battles': 0,
                'victories': 0,
                'defeats': 0,
                'timeouts': 0,
                'victory_rate': 0,
                'avg_damage': 0,
                'best_terrain': None
            }
        
        # Victories
        victory_result = await self.db.execute(
            select(func.count(Battle.id)).where(
                and_(
                    Battle.commander_id == user_id,
                    Battle.outcome == 'victory'
                )
            )
        )
        victories = victory_result.scalar()
        
        # Defeats
        defeat_result = await self.db.execute(
            select(func.count(Battle.id)).where(
                and_(
                    Battle.commander_id == user_id,
                    Battle.outcome == 'defeat'
                )
            )
        )
        defeats = defeat_result.scalar()
        
        # Timeouts
        timeout_result = await self.db.execute(
            select(func.count(Battle.id)).where(
                and_(
                    Battle.commander_id == user_id,
                    Battle.outcome == 'timeout'
                )
            )
        )
        timeouts = timeout_result.scalar()
        
        # Average damage
        avg_damage_result = await self.db.execute(
            select(func.avg(Battle.total_damage)).where(Battle.commander_id == user_id)
        )
        avg_damage = avg_damage_result.scalar() or 0
        
        # Best terrain (most victories)
        best_terrain_result = await self.db.execute(
            select(Battle.terrain, func.count(Battle.id))
            .where(
                and_(
                    Battle.commander_id == user_id,
                    Battle.outcome == 'victory'
                )
            )
            .group_by(Battle.terrain)
            .order_by(desc(func.count(Battle.id)))
            .limit(1)
        )
        best_terrain_row = best_terrain_result.first()
        best_terrain = best_terrain_row[0] if best_terrain_row else None
        
        return {
            'total_battles': total_battles,
            'victories': victories,
            'defeats': defeats,
            'timeouts': timeouts,
            'victory_rate': victories / total_battles,
            'avg_damage': float(avg_damage),
            'best_terrain': best_terrain
        }
    
    async def get_recent_battles(self, limit: int = 10) -> List[Battle]:
        """Get most recent battles"""
        result = await self.db.execute(
            select(Battle)
            .order_by(desc(Battle.created_at))
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_fighter_battle_history(self, fighter_id: int, 
                                        limit: int = 20) -> List[Battle]:
        """Get battles where a specific fighter participated"""
        result = await self.db.execute(
            select(Battle)
            .where(Battle.fighter_ids.contains([fighter_id]))
            .order_by(desc(Battle.created_at))
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_terrain_win_rates(self) -> Dict[str, float]:
        """Calculate win rates by terrain"""
        terrains = ['forest', 'mountains', 'swamp']
        win_rates = {}
        
        for terrain in terrains:
            # Total battles for terrain
            total_result = await self.db.execute(
                select(func.count(Battle.id)).where(Battle.terrain == terrain)
            )
            total = total_result.scalar()
            
            if total == 0:
                win_rates[terrain] = 0.0
                continue
            
            # Victories for terrain
            victory_result = await self.db.execute(
                select(func.count(Battle.id)).where(
                    and_(
                        Battle.terrain == terrain,
                        Battle.outcome == 'victory'
                    )
                )
            )
            victories = victory_result.scalar()
            
            win_rates[terrain] = victories / total
        
        return win_rates
    
    async def get_highest_damage_battles(self, limit: int = 10) -> List[Battle]:
        """Get battles with highest damage output"""
        result = await self.db.execute(
            select(Battle)
            .order_by(desc(Battle.total_damage))
            .limit(limit)
        )
        return list(result.scalars().all())