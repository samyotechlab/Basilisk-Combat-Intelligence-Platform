"""
Core Combat Optimization Algorithm
Advanced algorithms for finding optimal fighter teams
"""
from typing import List, Dict, Tuple, Set
from dataclasses import dataclass
import heapq
import time
from itertools import combinations
import logging

logger = logging.getLogger(__name__)


@dataclass
class Fighter:
    """Fighter data class"""
    fighter_id: int
    name: str
    health: int
    damage: int
    fighter_class: str
    special_ability: dict
    terrain_affinity: dict


@dataclass
class BattleConfig:
    """Battle configuration"""
    terrain: str
    basilisk_base_damage: int
    rage_multiplier: float
    battle_duration_limit: int


class CombatOptimizer:
    """Advanced combat optimization engine"""
    
    # Synergy bonuses between fighter classes
    SYNERGY_BONUSES = {
        ('warrior', 'mage'): {'name': 'Protected Casting', 'bonus': 15.0},
        ('warrior', 'ranger'): {'name': 'Frontline Support', 'bonus': 10.0},
        ('mage', 'ranger'): {'name': 'Coordinated Strike', 'bonus': 12.0},
        ('warrior', 'mage', 'ranger'): {'name': 'Balanced Formation', 'bonus': 20.0},
    }
    
    # Class effectiveness multipliers
    CLASS_MULTIPLIERS = {
        'warrior': {'survivability': 1.3, 'damage': 0.9},
        'mage': {'survivability': 0.7, 'damage': 1.4},
        'ranger': {'survivability': 1.0, 'damage': 1.1},
    }
    
    def __init__(self):
        self.memo_cache = {}
    
    def calculate_synergy_bonus(self, team: List[Fighter]) -> Dict[str, float]:
        """Calculate synergy bonuses for a team"""
        synergies = {}
        total_bonus = 0.0
        
        # Get fighter classes
        classes = tuple(sorted(set(f.fighter_class for f in team)))
        
        # Check for exact match
        if classes in self.SYNERGY_BONUSES:
            bonus_info = self.SYNERGY_BONUSES[classes]
            synergies[bonus_info['name']] = bonus_info['bonus']
            total_bonus += bonus_info['bonus']
        
        # Check for pair combinations
        class_list = [f.fighter_class for f in team]
        for pair in combinations(set(class_list), 2):
            pair_key = tuple(sorted(pair))
            if pair_key in self.SYNERGY_BONUSES:
                bonus_info = self.SYNERGY_BONUSES[pair_key]
                if bonus_info['name'] not in synergies:
                    synergies[bonus_info['name']] = bonus_info['bonus'] * 0.5
                    total_bonus += bonus_info['bonus'] * 0.5
        
        return synergies
    
    def calculate_terrain_bonus(self, fighter: Fighter, terrain: str) -> float:
        """Calculate terrain affinity bonus"""
        return fighter.terrain_affinity.get(terrain, 1.0)
    
    def simulate_battle(self, team: List[Fighter], config: BattleConfig) -> Dict:
        """
        Simulate complete battle with turn-by-turn mechanics
        """
        # Initialize battle state
        fighter_states = {
            f.fighter_id: {
                'health': f.health,
                'damage': f.damage,
                'ability_cooldown': 0,
                'total_damage_dealt': 0.0
            }
            for f in team
        }
        
        # Calculate synergies
        synergy_bonuses = self.calculate_synergy_bonus(team)
        synergy_total = sum(synergy_bonuses.values())
        
        # Battle simulation
        turn = 0
        total_damage = 0.0
        ability_usage = {}
        
        while turn < config.battle_duration_limit:
            turn += 1
            
            # Calculate current basilisk damage (with rage)
            basilisk_damage = config.basilisk_base_damage * (config.rage_multiplier ** turn)
            
            # Process each fighter's turn
            for fighter in team:
                if fighter_states[fighter.fighter_id]['health'] <= 0:
                    continue
                
                # Calculate base damage with terrain bonus
                terrain_multiplier = self.calculate_terrain_bonus(fighter, config.terrain)
                class_multiplier = self.CLASS_MULTIPLIERS[fighter.fighter_class]['damage']
                
                base_damage = fighter.damage * terrain_multiplier * class_multiplier
                
                # Check if special ability is available
                if fighter_states[fighter.fighter_id]['ability_cooldown'] == 0:
                    ability = fighter.special_ability
                    ability_name = ability.get('name', 'Unknown')
                    
                    # Apply ability damage
                    if 'bonus_damage' in ability:
                        base_damage += ability['bonus_damage']
                    elif 'damage' in ability:
                        base_damage += ability['damage']
                    
                    # Track ability usage
                    ability_usage[ability_name] = ability_usage.get(ability_name, 0) + 1
                    
                    # Set cooldown
                    fighter_states[fighter.fighter_id]['ability_cooldown'] = ability['cooldown']
                else:
                    fighter_states[fighter.fighter_id]['ability_cooldown'] -= 1
                
                # Apply damage
                turn_damage = base_damage
                fighter_states[fighter.fighter_id]['total_damage_dealt'] += turn_damage
                total_damage += turn_damage
                
                # Fighter takes damage from basilisk
                survivability = self.CLASS_MULTIPLIERS[fighter.fighter_class]['survivability']
                damage_taken = basilisk_damage / survivability
                
                # Apply damage reduction if applicable
                if fighter_states[fighter.fighter_id]['ability_cooldown'] > 0:
                    ability = fighter.special_ability
                    if 'damage_reduction' in ability:
                        damage_taken *= (1 - ability['damage_reduction'])
                
                fighter_states[fighter.fighter_id]['health'] -= damage_taken
            
            # Check if team is defeated
            if all(state['health'] <= 0 for state in fighter_states.values()):
                break
        
        # Calculate final metrics
        alive_fighters = sum(1 for state in fighter_states.values() if state['health'] > 0)
        survival_probability = alive_fighters / len(team)
        
        # Add synergy bonus to total damage
        total_damage += synergy_total * turn
        
        damage_breakdown = {
            f"fighter_{f.fighter_id}": fighter_states[f.fighter_id]['total_damage_dealt']
            for f in team
        }
        damage_breakdown['synergy_bonus'] = synergy_total * turn
        
        return {
            'duration': turn,
            'total_damage': total_damage,
            'damage_breakdown': damage_breakdown,
            'synergy_bonuses': synergy_bonuses,
            'survival_probability': survival_probability,
            'special_abilities_used': ability_usage,
            'outcome': 'victory' if survival_probability > 0.3 else 'defeat'
        }
    
    def optimize_team_dp(self, fighters: List[Fighter], config: BattleConfig, 
                         min_size: int = 2, max_size: int = 5) -> Dict:
        """
        Dynamic Programming approach for optimal team selection
        """
        start_time = time.time()
        
        # For smaller sets, use exhaustive search
        if len(fighters) <= 20:
            return self._exhaustive_search(fighters, config, min_size, max_size, start_time)
        
        # For larger sets, use heuristic approach
        return self._heuristic_search(fighters, config, min_size, max_size, start_time)
    
    def _exhaustive_search(self, fighters: List[Fighter], config: BattleConfig,
                          min_size: int, max_size: int, start_time: float) -> Dict:
        """Exhaustive search for optimal team"""
        best_team = None
        best_damage = 0.0
        best_simulation = None
        nodes_explored = 0
        
        # Try all combinations of team sizes
        for team_size in range(min_size, max_size + 1):
            for team_combo in combinations(fighters, team_size):
                nodes_explored += 1
                team = list(team_combo)
                
                # Simulate battle
                simulation = self.simulate_battle(team, config)
                
                if simulation['total_damage'] > best_damage:
                    best_damage = simulation['total_damage']
                    best_team = team
                    best_simulation = simulation
        
        computation_time = (time.time() - start_time) * 1000
        
        return {
            'team': [f.fighter_id for f in best_team],
            'fighters': best_team,
            'total_damage': best_damage,
            'simulation': best_simulation,
            'computation_time_ms': computation_time,
            'algorithm_used': 'exhaustive_search',
            'nodes_explored': nodes_explored
        }
    
    def _heuristic_search(self, fighters: List[Fighter], config: BattleConfig,
                         min_size: int, max_size: int, start_time: float) -> Dict:
        """Heuristic-based search for large fighter pools"""
        nodes_explored = 0
        
        # Score each fighter
        fighter_scores = []
        for fighter in fighters:
            terrain_bonus = self.calculate_terrain_bonus(fighter, config.terrain)
            class_mult = self.CLASS_MULTIPLIERS[fighter.fighter_class]['damage']
            score = fighter.damage * terrain_bonus * class_mult
            fighter_scores.append((score, fighter))
            nodes_explored += 1
        
        # Sort by score
        fighter_scores.sort(reverse=True, key=lambda x: x[0])
        
        # Build team greedily with class diversity
        best_team = None
        best_damage = 0.0
        best_simulation = None
        
        # Try different team compositions
        for team_size in range(min_size, max_size + 1):
            # Greedy selection with diversity
            team = []
            class_counts = {'warrior': 0, 'mage': 0, 'ranger': 0}
            
            for score, fighter in fighter_scores:
                if len(team) >= team_size:
                    break
                
                # Prefer class diversity
                if class_counts[fighter.fighter_class] < team_size // 2 + 1:
                    team.append(fighter)
                    class_counts[fighter.fighter_class] += 1
            
            # Fill remaining slots
            for score, fighter in fighter_scores:
                if len(team) >= team_size:
                    break
                if fighter not in team:
                    team.append(fighter)
            
            nodes_explored += 1
            simulation = self.simulate_battle(team, config)
            
            if simulation['total_damage'] > best_damage:
                best_damage = simulation['total_damage']
                best_team = team
                best_simulation = simulation
        
        computation_time = (time.time() - start_time) * 1000
        
        return {
            'team': [f.fighter_id for f in best_team],
            'fighters': best_team,
            'total_damage': best_damage,
            'simulation': best_simulation,
            'computation_time_ms': computation_time,
            'algorithm_used': 'heuristic_greedy_search',
            'nodes_explored': nodes_explored
        }
    
    def get_optimal_team(self, fighters: List[Fighter], config: BattleConfig) -> Dict:
        """Main entry point for team optimization"""
        result = self.optimize_team_dp(fighters, config)
        
        # Generate strategy explanation
        strategy = self._generate_strategy(result['fighters'], config, result['simulation'])
        result['strategy'] = strategy
        
        # Generate alternative teams
        result['alternative_teams'] = self._generate_alternatives(fighters, config, result['team'])
        
        # Generate tactical insights
        result['tactical_insights'] = self._generate_insights(result['fighters'], config, result['simulation'])
        
        return result
    
    def _generate_strategy(self, team: List[Fighter], config: BattleConfig, simulation: Dict) -> str:
        """Generate human-readable strategy explanation"""
        class_distribution = {}
        for fighter in team:
            class_distribution[fighter.fighter_class] = class_distribution.get(fighter.fighter_class, 0) + 1
        
        strategy_parts = []
        
        # Team composition
        comp_desc = ", ".join([f"{count} {cls}" for cls, count in class_distribution.items()])
        strategy_parts.append(f"Team composition: {comp_desc}.")
        
        # Terrain advantage
        terrain_advantage = any(
            self.calculate_terrain_bonus(f, config.terrain) > 1.1 
            for f in team
        )
        if terrain_advantage:
            strategy_parts.append(f"Excellent terrain synergy with {config.terrain}.")
        
        # Synergies
        if simulation['synergy_bonuses']:
            synergy_names = list(simulation['synergy_bonuses'].keys())
            strategy_parts.append(f"Synergies active: {', '.join(synergy_names)}.")
        
        # Survival strategy
        if simulation['survival_probability'] > 0.7:
            strategy_parts.append("High survival probability through balanced damage and defense.")
        else:
            strategy_parts.append("Aggressive damage-focused strategy - maximize DPS quickly.")
        
        return " ".join(strategy_parts)
    
    def _generate_alternatives(self, all_fighters: List[Fighter], 
                               config: BattleConfig, best_team: List[int]) -> List[Dict]:
        """Generate alternative team suggestions"""
        alternatives = []
        remaining_fighters = [f for f in all_fighters if f.fighter_id not in best_team]
        
        if len(remaining_fighters) < 2:
            return alternatives
        
        # Try a few alternative combinations
        for team_size in [2, 3, 4]:
            if len(remaining_fighters) < team_size:
                continue
            
            # Take top fighters by damage
            sorted_fighters = sorted(remaining_fighters, 
                                   key=lambda f: f.damage * self.calculate_terrain_bonus(f, config.terrain),
                                   reverse=True)
            alt_team = sorted_fighters[:team_size]
            
            sim = self.simulate_battle(alt_team, config)
            
            alternatives.append({
                'team': [f.fighter_id for f in alt_team],
                'total_damage': sim['total_damage'],
                'victory_probability': sim['survival_probability']
            })
            
            if len(alternatives) >= 3:
                break
        
        return alternatives
    
    def _generate_insights(self, team: List[Fighter], 
                          config: BattleConfig, simulation: Dict) -> List[str]:
        """Generate tactical insights"""
        insights = []
        
        # Check for glass cannons
        mages = [f for f in team if f.fighter_class == 'mage']
        if mages and any(m.health < 60 for m in mages):
            insights.append("Protect low-health mages - they're critical for damage output")
        
        # Check for rage danger
        if config.rage_multiplier > 1.05:
            insights.append("High rage scaling - prioritize quick damage in early turns")
        
        # Terrain insights
        terrain_multipliers = [self.calculate_terrain_bonus(f, config.terrain) for f in team]
        if sum(terrain_multipliers) / len(terrain_multipliers) > 1.1:
            insights.append(f"Leverage {config.terrain} terrain bonuses for maximum damage")
        
        # Ability coordination
        if simulation['special_abilities_used']:
            insights.append("Coordinate special abilities for maximum impact windows")
        
        # Survival warning
        if simulation['survival_probability'] < 0.5:
            insights.append("Low survival probability - consider more defensive composition")
        
        return insights[:5]  # Return top 5 insights