"""
Machine Learning Models for Combat Prediction
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, mean_squared_error
import xgboost as xgb
import joblib
from typing import Dict, List, Tuple, Any
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class CombatPredictionModel:
    """Ensemble ML model for combat outcome prediction"""
    
    def __init__(self, model_path: str = "./data/models/"):
        self.model_path = Path(model_path)
        self.model_path.mkdir(parents=True, exist_ok=True)
        
        # Classification models
        self.rf_classifier = None
        self.xgb_classifier = None
        self.scaler_classifier = StandardScaler()
        
        # Regression models
        self.damage_regressor = None
        self.duration_regressor = None
        self.scaler_regressor = StandardScaler()
        
        # Feature names
        self.feature_columns = []
        self.trained = False
    
    def prepare_features(self, df: pd.DataFrame) -> Tuple[np.ndarray, List[str]]:
        """Prepare features for model training"""
        feature_cols = [
            'team_size', 'total_health', 'total_damage_stat', 'avg_damage',
            'basilisk_base_damage', 'rage_multiplier', 'battle_duration_limit',
            'terrain_bonus', 'synergy_multiplier', 'diversity_score',
            'has_warrior', 'has_mage', 'has_ranger',
            'warrior_count', 'mage_count', 'ranger_count',
            'combat_effectiveness', 'team_balance', 'threat_level',
            'damage_health_ratio', 'terrain_encoded'
        ]
        
        # Filter to existing columns
        feature_cols = [col for col in feature_cols if col in df.columns]
        
        X = df[feature_cols].values
        return X, feature_cols
    
    def train_classification_models(self, X_train: np.ndarray, y_train: np.ndarray,
                                   X_val: np.ndarray, y_val: np.ndarray) -> Dict:
        """Train ensemble classification models for victory prediction"""
        logger.info("Training classification models...")
        
        # Scale features
        X_train_scaled = self.scaler_classifier.fit_transform(X_train)
        X_val_scaled = self.scaler_classifier.transform(X_val)
        
        # Random Forest
        logger.info("Training Random Forest Classifier...")
        self.rf_classifier = RandomForestClassifier(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        self.rf_classifier.fit(X_train_scaled, y_train)
        rf_pred = self.rf_classifier.predict(X_val_scaled)
        rf_accuracy = accuracy_score(y_val, rf_pred)
        
        # XGBoost
        logger.info("Training XGBoost Classifier...")
        self.xgb_classifier = xgb.XGBClassifier(
            n_estimators=200,
            max_depth=10,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            n_jobs=-1
        )
        self.xgb_classifier.fit(X_train_scaled, y_train)
        xgb_pred = self.xgb_classifier.predict(X_val_scaled)
        xgb_accuracy = accuracy_score(y_val, xgb_pred)
        
        # Ensemble prediction
        ensemble_pred = ((rf_pred + xgb_pred) / 2).round()
        ensemble_accuracy = accuracy_score(y_val, ensemble_pred)
        
        metrics = {
            'rf_accuracy': rf_accuracy,
            'xgb_accuracy': xgb_accuracy,
            'ensemble_accuracy': ensemble_accuracy,
            'precision': precision_score(y_val, ensemble_pred, zero_division=0),
            'recall': recall_score(y_val, ensemble_pred, zero_division=0),
            'f1_score': f1_score(y_val, ensemble_pred, zero_division=0)
        }
        
        logger.info(f"Classification Metrics: {metrics}")
        return metrics
    
    def train_regression_models(self, X_train: np.ndarray, y_damage_train: np.ndarray,
                                y_duration_train: np.ndarray, X_val: np.ndarray,
                                y_damage_val: np.ndarray, y_duration_val: np.ndarray) -> Dict:
        """Train regression models for damage and duration prediction"""
        logger.info("Training regression models...")
        
        # Scale features
        X_train_scaled = self.scaler_regressor.fit_transform(X_train)
        X_val_scaled = self.scaler_regressor.transform(X_val)
        
        # Damage Regressor
        logger.info("Training Damage Regressor...")
        self.damage_regressor = GradientBoostingRegressor(
            n_estimators=200,
            max_depth=10,
            learning_rate=0.1,
            subsample=0.8,
            random_state=42
        )
        self.damage_regressor.fit(X_train_scaled, y_damage_train)
        damage_pred = self.damage_regressor.predict(X_val_scaled)
        damage_rmse = np.sqrt(mean_squared_error(y_damage_val, damage_pred))
        damage_mae = np.mean(np.abs(y_damage_val - damage_pred))
        
        # Duration Regressor
        logger.info("Training Duration Regressor...")
        self.duration_regressor = GradientBoostingRegressor(
            n_estimators=150,
            max_depth=8,
            learning_rate=0.1,
            subsample=0.8,
            random_state=42
        )
        self.duration_regressor.fit(X_train_scaled, y_duration_train)
        duration_pred = self.duration_regressor.predict(X_val_scaled)
        duration_rmse = np.sqrt(mean_squared_error(y_duration_val, duration_pred))
        duration_mae = np.mean(np.abs(y_duration_val - duration_pred))
        
        metrics = {
            'damage_rmse': damage_rmse,
            'damage_mae': damage_mae,
            'duration_rmse': duration_rmse,
            'duration_mae': duration_mae
        }
        
        logger.info(f"Regression Metrics: {metrics}")
        return metrics
    
    def train(self, battle_data: pd.DataFrame) -> Dict:
        """Train all models on battle data"""
        logger.info("Starting model training...")
        
        # Prepare features
        X, self.feature_columns = self.prepare_features(battle_data)
        y_victory = battle_data['victory'].values
        y_damage = battle_data['actual_damage'].values
        y_duration = battle_data['actual_duration'].values
        
        # Train/validation split
        X_train, X_val, y_vic_train, y_vic_val = train_test_split(
            X, y_victory, test_size=0.2, random_state=42, stratify=y_victory
        )
        
        _, _, y_dam_train, y_dam_val = train_test_split(
            X, y_damage, test_size=0.2, random_state=42
        )
        
        _, _, y_dur_train, y_dur_val = train_test_split(
            X, y_duration, test_size=0.2, random_state=42
        )
        
        # Train classification models
        classification_metrics = self.train_classification_models(
            X_train, y_vic_train, X_val, y_vic_val
        )
        
        # Train regression models
        regression_metrics = self.train_regression_models(
            X_train, y_dam_train, y_dur_train,
            X_val, y_dam_val, y_dur_val
        )
        
        self.trained = True
        
        # Combine metrics
        all_metrics = {
            **classification_metrics,
            **regression_metrics,
            'training_samples': len(X_train),
            'validation_samples': len(X_val)
        }
        
        logger.info("Model training complete!")
        return all_metrics
    
    def predict_battle_outcome(self, features: Dict) -> Dict:
        """Predict battle outcome using ensemble models"""
        if not self.trained:
            raise ValueError("Models not trained. Call train() first.")
        
        # Prepare feature vector
        feature_vector = np.array([[
            features.get(col, 0) for col in self.feature_columns
        ]])
        
        # Scale features for classification
        X_scaled_class = self.scaler_classifier.transform(feature_vector)
        
        # Get predictions from both classifiers
        rf_prob = self.rf_classifier.predict_proba(X_scaled_class)[0][1]
        xgb_prob = self.xgb_classifier.predict_proba(X_scaled_class)[0][1]
        
        # Ensemble probability
        victory_probability = (rf_prob + xgb_prob) / 2
        
        # Scale features for regression
        X_scaled_reg = self.scaler_regressor.transform(feature_vector)
        
        # Predict damage and duration
        expected_damage = self.damage_regressor.predict(X_scaled_reg)[0]
        expected_duration = self.duration_regressor.predict(X_scaled_reg)[0]
        
        # Calculate confidence scores
        confidence_scores = {
            'rf_confidence': float(max(rf_prob, 1 - rf_prob)),
            'xgb_confidence': float(max(xgb_prob, 1 - xgb_prob)),
            'ensemble_confidence': float(max(victory_probability, 1 - victory_probability))
        }
        
        # Identify risk factors
        risk_factors = []
        if features.get('threat_level', 0) > 2.0:
            risk_factors.append("high_basilisk_threat")
        if features.get('total_health', 0) < 200:
            risk_factors.append("low_team_health")
        if features.get('synergy_multiplier', 1.0) < 1.1:
            risk_factors.append("poor_team_synergy")
        if victory_probability < 0.6:
            risk_factors.append("low_victory_probability")
        
        return {
            'victory_probability': float(victory_probability),
            'expected_damage': float(max(0, expected_damage)),
            'battle_duration': float(max(1, expected_duration)),
            'confidence_scores': confidence_scores,
            'risk_factors': risk_factors
        }
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance from trained models"""
        if not self.trained:
            return {}
        
        # Get importance from Random Forest
        rf_importance = dict(zip(
            self.feature_columns,
            self.rf_classifier.feature_importances_
        ))
        
        # Get importance from XGBoost
        xgb_importance = dict(zip(
            self.feature_columns,
            self.xgb_classifier.feature_importances_
        ))
        
        # Average importance
        avg_importance = {
            col: (rf_importance[col] + xgb_importance[col]) / 2
            for col in self.feature_columns
        }
        
        # Sort by importance
        sorted_importance = dict(
            sorted(avg_importance.items(), key=lambda x: x[1], reverse=True)
        )
        
        return sorted_importance
    
    def save_models(self, version: str = "1.0"):
        """Save trained models to disk"""
        if not self.trained:
            raise ValueError("No trained models to save")
        
        logger.info(f"Saving models version {version}...")
        
        # Save classification models
        joblib.dump(self.rf_classifier, 
                   self.model_path / f"rf_classifier_v{version}.pkl")
        joblib.dump(self.xgb_classifier, 
                   self.model_path / f"xgb_classifier_v{version}.pkl")
        joblib.dump(self.scaler_classifier, 
                   self.model_path / f"scaler_classifier_v{version}.pkl")
        
        # Save regression models
        joblib.dump(self.damage_regressor, 
                   self.model_path / f"damage_regressor_v{version}.pkl")
        joblib.dump(self.duration_regressor, 
                   self.model_path / f"duration_regressor_v{version}.pkl")
        joblib.dump(self.scaler_regressor, 
                   self.model_path / f"scaler_regressor_v{version}.pkl")
        
        # Save feature columns
        joblib.dump(self.feature_columns, 
                   self.model_path / f"feature_columns_v{version}.pkl")
        
        logger.info(f"Models saved to {self.model_path}")
    
    def load_models(self, version: str = "1.0"):
        """Load trained models from disk"""
        logger.info(f"Loading models version {version}...")
        
        try:
            # Load classification models
            self.rf_classifier = joblib.load(
                self.model_path / f"rf_classifier_v{version}.pkl")
            self.xgb_classifier = joblib.load(
                self.model_path / f"xgb_classifier_v{version}.pkl")
            self.scaler_classifier = joblib.load(
                self.model_path / f"scaler_classifier_v{version}.pkl")
            
            # Load regression models
            self.damage_regressor = joblib.load(
                self.model_path / f"damage_regressor_v{version}.pkl")
            self.duration_regressor = joblib.load(
                self.model_path / f"duration_regressor_v{version}.pkl")
            self.scaler_regressor = joblib.load(
                self.model_path / f"scaler_regressor_v{version}.pkl")
            
            # Load feature columns
            self.feature_columns = joblib.load(
                self.model_path / f"feature_columns_v{version}.pkl")
            
            self.trained = True
            logger.info("Models loaded successfully")
            
        except FileNotFoundError as e:
            logger.error(f"Model files not found: {e}")
            raise


class BattleRecommendationEngine:
    """Recommendation system for fighter selection"""
    
    def __init__(self, prediction_model: CombatPredictionModel):
        self.prediction_model = prediction_model
    
    def recommend_teams(self, available_fighters: List[Dict], 
                       config: Dict, top_k: int = 5) -> List[Dict]:
        """
        Recommend top-k team combinations based on ML predictions
        """
        from itertools import combinations
        
        recommendations = []
        
        # Try different team sizes
        for team_size in range(2, min(6, len(available_fighters) + 1)):
            # Limit combinations for performance
            max_combinations = 100
            all_combos = list(combinations(available_fighters, team_size))
            
            if len(all_combos) > max_combinations:
                # Sample randomly
                import random
                all_combos = random.sample(all_combos, max_combinations)
            
            for team in all_combos:
                # Calculate features for this team
                features = self._calculate_team_features(team, config)
                
                # Get ML prediction
                prediction = self.prediction_model.predict_battle_outcome(features)
                
                recommendations.append({
                    'team': [f['fighter_id'] for f in team],
                    'victory_probability': prediction['victory_probability'],
                    'expected_damage': prediction['expected_damage'],
                    'battle_duration': prediction['battle_duration'],
                    'confidence': prediction['confidence_scores']['ensemble_confidence'],
                    'risk_factors': prediction['risk_factors']
                })
        
        # Sort by victory probability and expected damage
        recommendations.sort(
            key=lambda x: (x['victory_probability'], x['expected_damage']),
            reverse=True
        )
        
        return recommendations[:top_k]
    
    def _calculate_team_features(self, team: List[Dict], config: Dict) -> Dict:
        """Calculate features for a team"""
        team_size = len(team)
        total_health = sum(f['health'] for f in team)
        total_damage = sum(f['damage'] for f in team)
        
        # Class counts
        class_counts = {'warrior': 0, 'mage': 0, 'ranger': 0}
        for f in team:
            class_counts[f['fighter_class']] += 1
        
        # Terrain bonus (simplified)
        terrain_bonus = sum(
            f['terrain_affinity'].get(config['terrain'], 1.0) 
            for f in team
        ) / team_size
        
        # Synergy multiplier (simplified)
        synergy_multiplier = 1.0
        if class_counts['warrior'] > 0 and class_counts['mage'] > 0:
            synergy_multiplier += 0.15
        if class_counts['warrior'] > 0 and class_counts['ranger'] > 0:
            synergy_multiplier += 0.10
        if class_counts['mage'] > 0 and class_counts['ranger'] > 0:
            synergy_multiplier += 0.12
        
        # Diversity score
        diversity_score = len([v for v in class_counts.values() if v > 0]) / 3.0
        
        # Combat effectiveness
        combat_effectiveness = (total_health * total_damage * 
                               terrain_bonus * synergy_multiplier) / 10000
        
        # Team balance
        team_balance = (class_counts['warrior'] * 0.3 + 
                       class_counts['mage'] * 0.4 + 
                       class_counts['ranger'] * 0.3) / team_size
        
        # Threat level
        threat_level = (config['basilisk_base_damage'] * 
                       (config['rage_multiplier'] ** 10) * 
                       config['battle_duration_limit']) / 1000
        
        # Terrain encoding
        terrain_encoding = {'forest': 0, 'mountains': 1, 'swamp': 2}
        
        return {
            'team_size': team_size,
            'total_health': total_health,
            'total_damage_stat': total_damage,
            'avg_damage': total_damage / team_size,
            'basilisk_base_damage': config['basilisk_base_damage'],
            'rage_multiplier': config['rage_multiplier'],
            'battle_duration_limit': config['battle_duration_limit'],
            'terrain_bonus': terrain_bonus,
            'synergy_multiplier': synergy_multiplier,
            'diversity_score': diversity_score,
            'has_warrior': int(class_counts['warrior'] > 0),
            'has_mage': int(class_counts['mage'] > 0),
            'has_ranger': int(class_counts['ranger'] > 0),
            'warrior_count': class_counts['warrior'],
            'mage_count': class_counts['mage'],
            'ranger_count': class_counts['ranger'],
            'combat_effectiveness': combat_effectiveness,
            'team_balance': team_balance,
            'threat_level': threat_level,
            'damage_health_ratio': total_damage / total_health,
            'terrain_encoded': terrain_encoding.get(config['terrain'], 0)
        }