"""
Machine Learning Data Generation
Synthetic battle data for training ML models
"""
import pandas as pd
import numpy as np
from typing import List, Dict
import random
import logging

logger = logging.getLogger(__name__)


class BattleDataGenerator:
    """Generate synthetic battle data for ML training"""
    
    FIGHTER_CLASSES = ['warrior', 'mage', 'ranger']
    TERRAINS = ['forest', 'mountains', 'swamp']
    
    # Ability templates
    ABILITIES = {
        'warrior': [
            {'name': 'Shield Wall', 'damage_reduction': 0.3, 'cooldown': 5},
            {'name': 'Berserker Rage', 'bonus_damage': 15, 'cooldown': 4},
            {'name': 'Taunt', 'damage_reduction': 0.2, 'cooldown': 3}
        ],
        'mage': [
            {'name': 'Fireball', 'bonus_damage': 25, 'cooldown': 3},
            {'name': 'Lightning Strike', 'bonus_damage': 30, 'cooldown': 4},
            {'name': 'Arcane Blast', 'bonus_damage': 20, 'cooldown': 2}
        ],
        'ranger': [
            {'name': 'Rapid Shot', 'bonus_damage': 18, 'cooldown': 3},
            {'name': 'Trap', 'bonus_damage': 22, 'cooldown': 4},
            {'name': 'Poison Arrow', 'bonus_damage': 15, 'cooldown': 2}
        ]
    }
    
    def generate_fighter(self, fighter_id: int) -> Dict:
        """Generate a single fighter with random stats"""
        fighter_class = random.choice(self.FIGHTER_CLASSES)
        
        # Class-based stat distributions
        if fighter_class == 'warrior':
            health = random.randint(80, 150)
            damage = random.randint(15, 30)
        elif fighter_class == 'mage':
            health = random.randint(40, 70)
            damage = random.randint(30, 50)
        else:  # ranger
            health = random.randint(60, 90)
            damage = random.randint(20, 35)
        
        # Random terrain affinities
        terrain_affinity = {
            'forest': round(random.uniform(0.8, 1.3), 2),
            'mountains': round(random.uniform(0.8, 1.3), 2),
            'swamp': round(random.uniform(0.8, 1.3), 2)
        }
        
        # Random special ability
        special_ability = random.choice(self.ABILITIES[fighter_class])
        
        return {
            'fighter_id': fighter_id,
            'health': health,
            'damage': damage,
            'fighter_class': fighter_class,
            'special_ability': special_ability,
            'terrain_affinity': terrain_affinity
        }
    
    def generate_battle_config(self) -> Dict:
        """Generate random battle configuration"""
        return {
            'terrain': random.choice(self.TERRAINS),
            'basilisk_base_damage': random.randint(20, 40),
            'rage_multiplier': round(random.uniform(1.02, 1.10), 3),
            'battle_duration_limit': random.randint(30, 70)
        }
    
    def simulate_battle_outcome(self, fighters: List[Dict], config: Dict) -> Dict:
        """
        Simplified battle simulation for generating training data
        Uses heuristics to determine realistic outcomes
        """
        team_size = len(fighters)
        
        # Calculate team strength
        total_health = sum(f['health'] for f in fighters)
        total_damage = sum(f['damage'] for f in fighters)
        
        # Calculate terrain bonuses
        terrain_bonus = sum(
            f['terrain_affinity'][config['terrain']] for f in fighters
        ) / team_size
        
        # Calculate class balance (diversity bonus)
        class_counts = {}
        for f in fighters:
            class_counts[f['fighter_class']] = class_counts.get(f['fighter_class'], 0) + 1
        diversity_bonus = len(class_counts) / 3.0  # Max 3 classes
        
        # Calculate synergy score
        has_warrior = any(f['fighter_class'] == 'warrior' for f in fighters)
        has_mage = any(f['fighter_class'] == 'mage' for f in fighters)
        has_ranger = any(f['fighter_class'] == 'ranger' for f in fighters)
        
        synergy_multiplier = 1.0
        if has_warrior and has_mage:
            synergy_multiplier += 0.15
        if has_warrior and has_ranger:
            synergy_multiplier += 0.10
        if has_mage and has_ranger:
            synergy_multiplier += 0.12
        if has_warrior and has_mage and has_ranger:
            synergy_multiplier += 0.05
        
        # Calculate expected damage
        base_damage = total_damage * terrain_bonus * synergy_multiplier * diversity_bonus
        
        # Simulate turns
        expected_duration = min(config['battle_duration_limit'], 
                               int(total_health / (config['basilisk_base_damage'] * 0.8)))
        
        # Add randomness
        duration = int(expected_duration * random.uniform(0.8, 1.2))
        duration = max(10, min(duration, config['battle_duration_limit']))
        
        total_damage_dealt = base_damage * duration * random.uniform(0.85, 1.15)
        
        # Determine outcome based on multiple factors
        survival_score = (total_health / 100) * (1 / config['basilisk_base_damage']) * synergy_multiplier
        victory_threshold = 0.5 + (diversity_bonus * 0.2)
        
        if survival_score > victory_threshold and total_damage_dealt > 1000:
            outcome = 'victory'
        elif duration >= config['battle_duration_limit']:
            outcome = 'timeout'
        else:
            outcome = 'defeat'
        
        return {
            'outcome': outcome,
            'total_damage': round(total_damage_dealt, 2),
            'battle_duration': duration,
            'team_size': team_size,
            'total_health': total_health,
            'avg_damage': total_damage / team_size,
            'terrain_bonus': terrain_bonus,
            'synergy_multiplier': synergy_multiplier,
            'diversity_score': diversity_bonus,
            'class_distribution': class_counts,
            'has_warrior': int(has_warrior),
            'has_mage': int(has_mage),
            'has_ranger': int(has_ranger)
        }
    
    def generate_battle_data(self, num_battles: int = 10000) -> pd.DataFrame:
        """
        Generate comprehensive synthetic battle dataset
        """
        logger.info(f"Generating {num_battles} synthetic battles...")
        
        battles = []
        fighter_pool_size = 100
        
        # Generate fighter pool
        fighter_pool = [self.generate_fighter(i) for i in range(fighter_pool_size)]
        
        for battle_id in range(num_battles):
            if battle_id % 1000 == 0:
                logger.info(f"Generated {battle_id}/{num_battles} battles")
            
            # Random team size
            team_size = random.randint(2, 5)
            
            # Select random fighters
            team = random.sample(fighter_pool, team_size)
            
            # Generate battle config
            config = self.generate_battle_config()
            
            # Simulate outcome
            outcome = self.simulate_battle_outcome(team, config)
            
            # Create battle record
            battle_record = {
                'battle_id': battle_id,
                'team_size': outcome['team_size'],
                'total_health': outcome['total_health'],
                'total_damage_stat': sum(f['damage'] for f in team),
                'avg_damage': outcome['avg_damage'],
                'terrain': config['terrain'],
                'basilisk_base_damage': config['basilisk_base_damage'],
                'rage_multiplier': config['rage_multiplier'],
                'battle_duration_limit': config['battle_duration_limit'],
                'terrain_bonus': outcome['terrain_bonus'],
                'synergy_multiplier': outcome['synergy_multiplier'],
                'diversity_score': outcome['diversity_score'],
                'has_warrior': outcome['has_warrior'],
                'has_mage': outcome['has_mage'],
                'has_ranger': outcome['has_ranger'],
                'warrior_count': outcome['class_distribution'].get('warrior', 0),
                'mage_count': outcome['class_distribution'].get('mage', 0),
                'ranger_count': outcome['class_distribution'].get('ranger', 0),
                'actual_damage': outcome['total_damage'],
                'actual_duration': outcome['battle_duration'],
                'outcome': outcome['outcome'],
                'victory': 1 if outcome['outcome'] == 'victory' else 0
            }
            
            battles.append(battle_record)
        
        df = pd.DataFrame(battles)
        logger.info(f"Generated {len(df)} battles successfully")
        logger.info(f"Victory rate: {df['victory'].mean():.2%}")
        
        return df
    
    def create_features(self, battle_data: pd.DataFrame) -> pd.DataFrame:
        """
        Engineer advanced features from battle data
        """
        logger.info("Creating engineered features...")
        
        df = battle_data.copy()
        
        # Combat effectiveness score
        df['combat_effectiveness'] = (
            df['total_health'] * df['total_damage_stat'] * 
            df['terrain_bonus'] * df['synergy_multiplier']
        ) / 10000
        
        # Team balance score
        df['team_balance'] = (
            df['warrior_count'] * 0.3 + 
            df['mage_count'] * 0.4 + 
            df['ranger_count'] * 0.3
        ) / df['team_size']
        
        # Threat level
        df['threat_level'] = (
            df['basilisk_base_damage'] * 
            (df['rage_multiplier'] ** 10) * 
            df['battle_duration_limit']
        ) / 1000
        
        # Damage per health ratio
        df['damage_health_ratio'] = df['total_damage_stat'] / df['total_health']
        
        # Terrain match score
        terrain_encoding = {'forest': 0, 'mountains': 1, 'swamp': 2}
        df['terrain_encoded'] = df['terrain'].map(terrain_encoding)
        
        # Synergy strength categories
        df['synergy_category'] = pd.cut(
            df['synergy_multiplier'], 
            bins=[0, 1.1, 1.2, 2.0], 
            labels=['low', 'medium', 'high']
        )
        
        # Expected damage (heuristic)
        df['expected_damage_heuristic'] = (
            df['total_damage_stat'] * df['terrain_bonus'] * 
            df['synergy_multiplier'] * df['actual_duration']
        )
        
        logger.info("Feature engineering complete")
        
        return df