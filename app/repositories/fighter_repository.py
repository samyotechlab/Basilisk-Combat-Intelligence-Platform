"""
Fighter Repository - Database operations for fighters
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, and_, or_, func
from sqlalchemy.orm import joinedload
from typing import List, Optional, Dict, Any
from app.models.database_models import Fighter, FighterPerformance
from app.models.pydantic_models import FighterCreate, FighterUpdate
import logging

logger = logging.getLogger(__name__)


class FighterRepository:
    """Repository for Fighter database operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_fighter(self, fighter: FighterCreate, created_by: Optional[int] = None) -> Fighter:
        """Create a new fighter"""
        db_fighter = Fighter(
            name=fighter.name,
            health=fighter.health,
            damage=fighter.damage,
            fighter_class=fighter.fighter_class,
            special_ability=fighter.special_ability.dict(),
            terrain_affinity=fighter.terrain_affinity.dict(),
            created_by=created_by,
            is_active=True
        )
        
        self.db.add(db_fighter)
        await self.db.commit()
        await self.db.refresh(db_fighter)
        
        # Initialize performance record
        performance = FighterPerformance(
            fighter_id=db_fighter.id,
            total_battles=0,
            victories=0,
            total_damage=0.0,
            avg_damage_per_battle=0.0
        )
        self.db.add(performance)
        await self.db.commit()
        
        logger.info(f"Created fighter: {db_fighter.name} (ID: {db_fighter.id})")
        return db_fighter
    
    async def get_fighter_by_id(self, fighter_id: int) -> Optional[Fighter]:
        """Get fighter by ID"""
        result = await self.db.execute(
            select(Fighter).where(Fighter.id == fighter_id, Fighter.is_active == True)
        )
        return result.scalar_one_or_none()
    
    async def get_fighters_by_ids(self, fighter_ids: List[int]) -> List[Fighter]:
        """Get multiple fighters by IDs"""
        result = await self.db.execute(
            select(Fighter).where(
                Fighter.id.in_(fighter_ids),
                Fighter.is_active == True
            )
        )
        return list(result.scalars().all())
    
    async def get_fighters_by_class(self, fighter_class: str, 
                                   limit: int = 50, offset: int = 0) -> List[Fighter]:
        """Get fighters filtered by class"""
        result = await self.db.execute(
            select(Fighter).where(
                Fighter.fighter_class == fighter_class,
                Fighter.is_active == True
            ).limit(limit).offset(offset)
        )
        return list(result.scalars().all())
    
    async def get_all_fighters(self, limit: int = 100, offset: int = 0,
                              fighter_class: Optional[str] = None,
                              min_damage: Optional[int] = None,
                              min_health: Optional[int] = None) -> List[Fighter]:
        """Get all fighters with optional filtering"""
        query = select(Fighter).where(Fighter.is_active == True)
        
        if fighter_class:
            query = query.where(Fighter.fighter_class == fighter_class)
        if min_damage is not None:
            query = query.where(Fighter.damage >= min_damage)
        if min_health is not None:
            query = query.where(Fighter.health >= min_health)
        
        query = query.limit(limit).offset(offset)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def update_fighter(self, fighter_id: int, updates: FighterUpdate) -> Optional[Fighter]:
        """Update fighter details"""
        update_data = updates.dict(exclude_unset=True)
        
        if not update_data:
            return await self.get_fighter_by_id(fighter_id)
        
        await self.db.execute(
            update(Fighter).where(Fighter.id == fighter_id).values(**update_data)
        )
        await self.db.commit()
        
        logger.info(f"Updated fighter ID: {fighter_id}")
        return await self.get_fighter_by_id(fighter_id)
    
    async def delete_fighter(self, fighter_id: int) -> bool:
        """Soft delete a fighter"""
        result = await self.db.execute(
            update(Fighter).where(Fighter.id == fighter_id).values(is_active=False)
        )
        await self.db.commit()
        
        return result.rowcount > 0
    
    async def get_fighter_with_performance(self, fighter_id: int) -> Optional[Dict]:
        """Get fighter with performance statistics"""
        # Get fighter
        fighter = await self.get_fighter_by_id(fighter_id)
        if not fighter:
            return None
        
        # Get performance
        result = await self.db.execute(
            select(FighterPerformance).where(FighterPerformance.fighter_id == fighter_id)
        )
        performance = result.scalar_one_or_none()
        
        fighter_dict = {
            'id': fighter.id,
            'name': fighter.name,
            'health': fighter.health,
            'damage': fighter.damage,
            'fighter_class': fighter.fighter_class,
            'special_ability': fighter.special_ability,
            'terrain_affinity': fighter.terrain_affinity,
            'is_active': fighter.is_active,
            'created_at': fighter.created_at
        }
        
        if performance:
            fighter_dict.update({
                'total_battles': performance.total_battles,
                'victories': performance.victories,
                'win_rate': performance.victories / performance.total_battles if performance.total_battles > 0 else 0,
                'avg_damage': performance.avg_damage_per_battle,
                'best_terrain': performance.best_terrain
            })
        else:
            fighter_dict.update({
                'total_battles': 0,
                'victories': 0,
                'win_rate': 0,
                'avg_damage': 0,
                'best_terrain': None
            })
        
        return fighter_dict
    
    async def update_fighter_performance(self, fighter_id: int, 
                                        battle_result: Dict) -> None:
        """Update fighter performance after a battle"""
        # Get current performance
        result = await self.db.execute(
            select(FighterPerformance).where(FighterPerformance.fighter_id == fighter_id)
        )
        performance = result.scalar_one_or_none()
        
        if not performance:
            # Create if doesn't exist
            performance = FighterPerformance(fighter_id=fighter_id)
            self.db.add(performance)
        
        # Update statistics
        performance.total_battles += 1
        if battle_result.get('outcome') == 'victory':
            performance.victories += 1
        
        damage_dealt = battle_result.get('damage_dealt', 0)
        performance.total_damage += damage_dealt
        performance.avg_damage_per_battle = performance.total_damage / performance.total_battles
        
        # Update best terrain
        terrain = battle_result.get('terrain')
        if terrain and (not performance.best_terrain or 
                       battle_result.get('outcome') == 'victory'):
            performance.best_terrain = terrain
        
        await self.db.commit()
        logger.info(f"Updated performance for fighter ID: {fighter_id}")
    
    async def get_top_fighters(self, limit: int = 10, 
                              metric: str = 'win_rate') -> List[Dict]:
        """Get top performing fighters"""
        query = (
            select(Fighter, FighterPerformance)
            .join(FighterPerformance, Fighter.id == FighterPerformance.fighter_id)
            .where(Fighter.is_active == True)
            .where(FighterPerformance.total_battles >= 5)
        )
        
        if metric == 'win_rate':
            # Sort by victories / total_battles
            query = query.order_by(
                (FighterPerformance.victories / FighterPerformance.total_battles).desc()
            )
        elif metric == 'avg_damage':
            query = query.order_by(FighterPerformance.avg_damage_per_battle.desc())
        elif metric == 'total_battles':
            query = query.order_by(FighterPerformance.total_battles.desc())
        
        query = query.limit(limit)
        
        result = await self.db.execute(query)
        fighters_with_perf = result.all()
        
        top_fighters = []
        for fighter, performance in fighters_with_perf:
            top_fighters.append({
                'id': fighter.id,
                'name': fighter.name,
                'fighter_class': fighter.fighter_class,
                'damage': fighter.damage,
                'health': fighter.health,
                'total_battles': performance.total_battles,
                'victories': performance.victories,
                'win_rate': performance.victories / performance.total_battles,
                'avg_damage': performance.avg_damage_per_battle
            })
        
        return top_fighters
    
    async def search_fighters(self, search_term: str, limit: int = 20) -> List[Fighter]:
        """Search fighters by name"""
        result = await self.db.execute(
            select(Fighter).where(
                and_(
                    Fighter.is_active == True,
                    Fighter.name.ilike(f"%{search_term}%")
                )
            ).limit(limit)
        )
        return list(result.scalars().all())