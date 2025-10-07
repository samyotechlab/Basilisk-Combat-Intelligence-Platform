"""
ML Model Training Script
Generate data and train machine learning models
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.ml.data_generation import BattleDataGenerator
from app.ml.models.combat_predictor import CombatPredictionModel
from app.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Main training function"""
    logger.info("🐉 Starting ML Model Training...")
    
    try:
        # Step 1: Generate training data
        logger.info("\n📊 Step 1: Generating synthetic battle data...")
        data_generator = BattleDataGenerator()
        battle_data = data_generator.generate_battle_data(num_battles=10000)
        
        logger.info(f"Generated {len(battle_data)} battles")
        logger.info(f"Victory rate: {battle_data['victory'].mean():.2%}")
        logger.info(f"Average damage: {battle_data['actual_damage'].mean():.2f}")
        
        # Step 2: Feature engineering
        logger.info("\n🔧 Step 2: Engineering features...")
        battle_data = data_generator.create_features(battle_data)
        logger.info(f"Total features: {len(battle_data.columns)}")
        
        # Save training data
        data_path = Path(settings.model_path).parent / "sample_data"
        data_path.mkdir(parents=True, exist_ok=True)
        battle_data.to_csv(data_path / "training_data.csv", index=False)
        logger.info(f"Saved training data to {data_path / 'training_data.csv'}")
        
        # Step 3: Train models
        logger.info("\n🤖 Step 3: Training ML models...")
        model = CombatPredictionModel(model_path=settings.model_path)
        metrics = model.train(battle_data)
        
        logger.info("\n📈 Training Results:")
        logger.info(f"  Classification Accuracy: {metrics['ensemble_accuracy']:.4f}")
        logger.info(f"  Precision: {metrics['precision']:.4f}")
        logger.info(f"  Recall: {metrics['recall']:.4f}")
        logger.info(f"  F1 Score: {metrics['f1_score']:.4f}")
        logger.info(f"  Damage RMSE: {metrics['damage_rmse']:.2f}")
        logger.info(f"  Duration RMSE: {metrics['duration_rmse']:.2f}")
        
        # Step 4: Save models
        logger.info("\n💾 Step 4: Saving models...")
        model.save_models(version="1.0")
        
        # Step 5: Test prediction
        logger.info("\n🧪 Step 5: Testing prediction...")
        test_features = {
            'team_size': 3,
            'total_health': 250,
            'total_damage_stat': 100,
            'avg_damage': 33.33,
            'basilisk_base_damage': 30,
            'rage_multiplier': 1.05,
            'battle_duration_limit': 50,
            'terrain_bonus': 1.2,
            'synergy_multiplier': 1.15,
            'diversity_score': 1.0,
            'has_warrior': 1,
            'has_mage': 1,
            'has_ranger': 1,
            'warrior_count': 1,
            'mage_count': 1,
            'ranger_count': 1,
            'combat_effectiveness': 0.5,
            'team_balance': 1.0,
            'threat_level': 0.8,
            'damage_health_ratio': 0.4,
            'terrain_encoded': 0
        }
        
        prediction = model.predict_battle_outcome(test_features)
        logger.info(f"  Victory Probability: {prediction['victory_probability']:.2%}")
        logger.info(f"  Expected Damage: {prediction['expected_damage']:.2f}")
        logger.info(f"  Battle Duration: {prediction['battle_duration']:.1f} turns")
        
        # Feature importance
        logger.info("\n🎯 Top 10 Important Features:")
        importance = model.get_feature_importance()
        for i, (feature, score) in enumerate(list(importance.items())[:10], 1):
            logger.info(f"  {i}. {feature}: {score:.4f}")
        
        logger.info("\n🎉 Model training complete!")
        logger.info(f"Models saved to: {settings.model_path}")
        
        # Check if models meet requirements
        if metrics['ensemble_accuracy'] >= 0.85:
            logger.info("✅ Models meet accuracy requirements (>85%)")
        else:
            logger.warning("⚠️  Models below accuracy threshold")
        
    except Exception as e:
        logger.error(f"❌ Training failed: {e}")
        raise


if __name__ == "__main__":
    main()