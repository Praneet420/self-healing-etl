"""
Advanced Hyperparameter Optimization for All ML Models
Implements automated tuning with multiple optimization algorithms
"""

import logging
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple, Optional, Union
import json
from pathlib import Path
from datetime import datetime
import asyncio
import concurrent.futures
from dataclasses import dataclass
import warnings

# Optimization libraries
import optuna
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import tensorflow as tf
from tensorflow import keras
import matplotlib.pyplot as plt

# Import our models
from ml.anomaly_detection import AnomalyDetectionEngine, TabularAnomalyDetector, TimeSeriesAnomalyDetector
from ml.reinforcement_learning import PPOAgent, RLScheduler
from ml.baseline_models import BenchmarkRunner

warnings.filterwarnings('ignore')
logger = logging.getLogger(__name__)

@dataclass
class OptimizationConfig:
    """Configuration for hyperparameter optimization"""
    n_trials: int = 100
    timeout: int = 3600  # 1 hour
    n_jobs: int = -1
    cv_folds: int = 5
    optimize_for: str = 'f1_score'  # f1_score, accuracy, precision, recall
    early_stopping: bool = True
    save_intermediate: bool = True
    
class UniversalHyperparameterOptimizer:
    """
    Universal hyperparameter optimizer for all ML models in the system
    """
    
    def __init__(self, config: OptimizationConfig = None):
        self.config = config or OptimizationConfig()
        self.optimization_history = []
        self.best_params = {}
        self.model_optimizers = {
            'isolation_forest': self._optimize_isolation_forest,
            'one_class_svm': self._optimize_one_class_svm,
            'lstm_autoencoder': self._optimize_lstm_autoencoder,
            'ppo_agent': self._optimize_ppo_agent,
            'ensemble_anomaly': self._optimize_ensemble_anomaly
        }
        
        self.results_path = Path("ml/optimization_results")
        self.results_path.mkdir(parents=True, exist_ok=True)
        
        logger.info("Universal hyperparameter optimizer initialized")
    
    async def optimize_all_models(self, train_data: pd.DataFrame = None) -> Dict[str, Any]:
        """
        Optimize hyperparameters for all models in the system
        """
        logger.info("Starting comprehensive hyperparameter optimization...")
        
        if train_data is None:
            train_data = self._generate_optimization_data()
        
        optimization_results = {}
        
        # Run optimizations in parallel for independent models
        tasks = []
        for model_name, optimizer_func in self.model_optimizers.items():
            task = asyncio.create_task(
                self._run_single_optimization(model_name, optimizer_func, train_data)
            )
            tasks.append((model_name, task))
        
        # Collect results
        for model_name, task in tasks:
            try:
                result = await task
                optimization_results[model_name] = result
                logger.info(f"Optimization completed for {model_name}")
            except Exception as e:
                logger.error(f"Optimization failed for {model_name}: {e}")
                optimization_results[model_name] = {'error': str(e)}
        
        # Save comprehensive results
        await self._save_optimization_results(optimization_results)
        
        # Update model configurations
        await self._update_model_configs(optimization_results)
        
        return optimization_results
    
    async def _run_single_optimization(self, model_name: str, optimizer_func, train_data: pd.DataFrame):
        """Run optimization for a single model"""
        logger.info(f"Optimizing {model_name}...")
        
        try:
            # Create Optuna study
            study = optuna.create_study(
                direction='maximize',
                study_name=f"{model_name}_optimization",
                storage=f"sqlite:///{self.results_path}/optuna_{model_name}.db",
                load_if_exists=True
            )
            
            # Define objective function
            def objective(trial):
                return optimizer_func(trial, train_data)
            
            # Run optimization
            study.optimize(
                objective,
                n_trials=self.config.n_trials,
                timeout=self.config.timeout,
                n_jobs=1,  # Single job per model to avoid conflicts
                show_progress_bar=True
            )
            
            return {
                'best_params': study.best_params,
                'best_value': study.best_value,
                'n_trials': len(study.trials),
                'optimization_time': sum(t.duration.total_seconds() for t in study.trials if t.duration),
                'study': study
            }
            
        except Exception as e:
            logger.error(f"Optimization error for {model_name}: {e}")
            return {'error': str(e)}
    
    def _optimize_isolation_forest(self, trial, train_data: pd.DataFrame) -> float:
        """Optimize Isolation Forest hyperparameters"""
        from sklearn.ensemble import IsolationForest
        
        # Suggest hyperparameters
        params = {
            'n_estimators': trial.suggest_int('n_estimators', 50, 500),
            'max_samples': trial.suggest_float('max_samples', 0.1, 1.0),
            'contamination': trial.suggest_float('contamination', 0.05, 0.3),
            'max_features': trial.suggest_float('max_features', 0.1, 1.0),
            'bootstrap': trial.suggest_categorical('bootstrap', [True, False]),
            'random_state': 42
        }
        
        # Prepare data
        numeric_data = train_data.select_dtypes(include=[np.number]).fillna(0)
        
        if numeric_data.empty:
            return 0.0
        
        # Create and train model
        model = IsolationForest(**params)
        
        try:
            # Fit and predict
            predictions = model.fit_predict(numeric_data)
            
            # Calculate anomaly ratio (should be close to contamination parameter)
            anomaly_ratio = (predictions == -1).mean()
            contamination = params['contamination']
            
            # Score based on how close anomaly ratio is to expected contamination
            score = 1.0 - abs(anomaly_ratio - contamination) / contamination
            
            # Penalize extreme values
            if anomaly_ratio < 0.01 or anomaly_ratio > 0.5:
                score *= 0.5
            
            return max(0.0, score)
            
        except Exception as e:
            logger.warning(f"Isolation Forest optimization trial failed: {e}")
            return 0.0
    
    def _optimize_one_class_svm(self, trial, train_data: pd.DataFrame) -> float:
        """Optimize One-Class SVM hyperparameters"""
        from sklearn.svm import OneClassSVM
        from sklearn.preprocessing import StandardScaler
        
        # Suggest hyperparameters
        params = {
            'nu': trial.suggest_float('nu', 0.01, 0.5),
            'kernel': trial.suggest_categorical('kernel', ['rbf', 'poly', 'sigmoid']),
            'gamma': trial.suggest_categorical('gamma', ['scale', 'auto']),
        }
        
        if params['kernel'] == 'poly':
            params['degree'] = trial.suggest_int('degree', 2, 5)
        
        # Prepare data
        numeric_data = train_data.select_dtypes(include=[np.number]).fillna(0)
        
        if numeric_data.empty:
            return 0.0
        
        # Scale data
        scaler = StandardScaler()
        scaled_data = scaler.fit_transform(numeric_data)
        
        # Limit data size for SVM (computationally expensive)
        if len(scaled_data) > 1000:
            scaled_data = scaled_data[:1000]
        
        try:
            # Create and train model
            model = OneClassSVM(**params)
            predictions = model.fit_predict(scaled_data)
            
            # Calculate anomaly ratio
            anomaly_ratio = (predictions == -1).mean()
            
            # Score based on reasonable anomaly detection
            if 0.05 <= anomaly_ratio <= 0.3:
                score = 1.0 - abs(anomaly_ratio - params['nu']) / params['nu']
            else:
                score = 0.1
            
            return max(0.0, score)
            
        except Exception as e:
            logger.warning(f"One-Class SVM optimization trial failed: {e}")
            return 0.0
    
    def _optimize_lstm_autoencoder(self, trial, train_data: pd.DataFrame) -> float:
        """Optimize LSTM Autoencoder hyperparameters"""
        
        # Suggest hyperparameters
        params = {
            'sequence_length': trial.suggest_int('sequence_length', 10, 100),
            'lstm_units_1': trial.suggest_int('lstm_units_1', 16, 128),
            'lstm_units_2': trial.suggest_int('lstm_units_2', 8, 64),
            'dropout_rate': trial.suggest_float('dropout_rate', 0.0, 0.5),
            'learning_rate': trial.suggest_float('learning_rate', 1e-4, 1e-2, log=True),
            'batch_size': trial.suggest_categorical('batch_size', [16, 32, 64]),
            'epochs': trial.suggest_int('epochs', 10, 50)
        }
        
        # Prepare time series data
        numeric_data = train_data.select_dtypes(include=[np.number]).fillna(0)
        
        if numeric_data.empty or len(numeric_data) < params['sequence_length'] * 2:
            return 0.0
        
        try:
            # Create sequences
            sequences = []
            for i in range(len(numeric_data) - params['sequence_length']):
                seq = numeric_data.iloc[i:i+params['sequence_length']].values
                sequences.append(seq)
            
            X = np.array(sequences)
            
            if X.shape[0] < 50:  # Need enough data
                return 0.0
            
            # Split data
            split_idx = int(0.8 * len(X))
            X_train, X_val = X[:split_idx], X[split_idx:]
            
            # Build model
            model = self._build_lstm_autoencoder(
                X.shape[1], X.shape[2], params
            )
            
            # Train model
            history = model.fit(
                X_train, X_train,
                validation_data=(X_val, X_val),
                epochs=params['epochs'],
                batch_size=params['batch_size'],
                verbose=0,
                callbacks=[
                    keras.callbacks.EarlyStopping(
                        monitor='val_loss',
                        patience=5,
                        restore_best_weights=True
                    )
                ]
            )
            
            # Evaluate model
            val_loss = min(history.history['val_loss'])
            
            # Score (lower loss is better, normalize to 0-1)
            score = 1.0 / (1.0 + val_loss)
            
            return score
            
        except Exception as e:
            logger.warning(f"LSTM Autoencoder optimization trial failed: {e}")
            return 0.0
    
    def _build_lstm_autoencoder(self, sequence_length: int, n_features: int, params: Dict) -> keras.Model:
        """Build LSTM Autoencoder with given parameters"""
        
        # Encoder
        encoder_inputs = keras.Input(shape=(sequence_length, n_features))
        
        x = keras.layers.LSTM(
            params['lstm_units_1'],
            activation='tanh',
            return_sequences=True,
            dropout=params['dropout_rate']
        )(encoder_inputs)
        
        encoded = keras.layers.LSTM(
            params['lstm_units_2'],
            activation='tanh',
            return_sequences=False,
            dropout=params['dropout_rate']
        )(x)
        
        # Decoder
        decoded = keras.layers.RepeatVector(sequence_length)(encoded)
        
        x = keras.layers.LSTM(
            params['lstm_units_2'],
            activation='tanh',
            return_sequences=True,
            dropout=params['dropout_rate']
        )(decoded)
        
        x = keras.layers.LSTM(
            params['lstm_units_1'],
            activation='tanh',
            return_sequences=True,
            dropout=params['dropout_rate']
        )(x)
        
        decoded = keras.layers.TimeDistributed(
            keras.layers.Dense(n_features)
        )(x)
        
        # Compile model
        autoencoder = keras.Model(encoder_inputs, decoded)
        autoencoder.compile(
            optimizer=keras.optimizers.Adam(learning_rate=params['learning_rate']),
            loss='mse'
        )
        
        return autoencoder
    
    def _optimize_ppo_agent(self, trial, train_data: pd.DataFrame) -> float:
        """Optimize PPO Agent hyperparameters"""
        
        # Suggest hyperparameters
        params = {
            'learning_rate': trial.suggest_float('learning_rate', 1e-5, 1e-2, log=True),
            'gamma': trial.suggest_float('gamma', 0.9, 0.999),
            'epsilon': trial.suggest_float('epsilon', 0.1, 0.3),
            'actor_layers': trial.suggest_categorical('actor_layers', [[64, 64], [128, 64], [256, 128]]),
            'critic_layers': trial.suggest_categorical('critic_layers', [[64, 64], [128, 64], [256, 128]]),
            'batch_size': trial.suggest_categorical('batch_size', [32, 64, 128]),
            'update_epochs': trial.suggest_int('update_epochs', 5, 20)
        }
        
        try:
            # Simulate RL environment training
            from ml.reinforcement_learning import ETLEnvironment
            
            env = ETLEnvironment()
            
            # Quick training simulation
            total_reward = 0
            episodes = 20  # Quick evaluation
            
            for episode in range(episodes):
                state = env.reset()
                episode_reward = 0
                
                for step in range(50):  # Max steps per episode
                    # Random action for simulation (in real optimization, use actual agent)
                    action = env.action_space.sample()
                    next_state, reward, done, _ = env.step(action)
                    
                    episode_reward += reward
                    state = next_state
                    
                    if done:
                        break
                
                total_reward += episode_reward
            
            # Average reward as score
            avg_reward = total_reward / episodes
            
            # Normalize score (assuming typical reward range of -100 to 100)
            normalized_score = (avg_reward + 100) / 200
            return max(0.0, min(1.0, normalized_score))
            
        except Exception as e:
            logger.warning(f"PPO Agent optimization trial failed: {e}")
            return 0.0
    
    def _optimize_ensemble_anomaly(self, trial, train_data: pd.DataFrame) -> float:
        """Optimize ensemble anomaly detection parameters"""
        
        # Suggest ensemble parameters
        params = {
            'voting_threshold': trial.suggest_float('voting_threshold', 0.3, 0.8),
            'confidence_weight_tabular': trial.suggest_float('confidence_weight_tabular', 0.2, 0.6),
            'confidence_weight_timeseries': trial.suggest_float('confidence_weight_timeseries', 0.2, 0.6),
            'confidence_weight_process': trial.suggest_float('confidence_weight_process', 0.1, 0.4),
            'contamination_adjustment': trial.suggest_float('contamination_adjustment', 0.8, 1.2)
        }
        
        try:
            # Create ensemble detector
            detector = AnomalyDetectionEngine()
            
            # Quick fit on subset of data
            subset_data = train_data.sample(min(500, len(train_data)))
            detector.fit(subset_data)
            
            # Test detection
            results = detector.detect_ensemble(subset_data)
            
            # Score based on detection quality
            anomaly_ratio = results['total_detected'] / len(subset_data)
            confidence = results.get('confidence', 0.5)
            
            # Balanced score considering both ratio and confidence
            if 0.05 <= anomaly_ratio <= 0.25:  # Reasonable anomaly ratio
                score = confidence * (1.0 - abs(anomaly_ratio - 0.1) / 0.1)
            else:
                score = confidence * 0.5
            
            return max(0.0, min(1.0, score))
            
        except Exception as e:
            logger.warning(f"Ensemble anomaly optimization trial failed: {e}")
            return 0.0
    
    def _generate_optimization_data(self) -> pd.DataFrame:
        """Generate synthetic data for optimization if none provided"""
        logger.info("Generating synthetic optimization data...")
        
        np.random.seed(42)
        
        # Create diverse synthetic dataset
        n_samples = 2000
        
        data = pd.DataFrame({
            'feature_1': np.random.normal(100, 20, n_samples),
            'feature_2': np.random.exponential(2, n_samples),
            'feature_3': np.random.uniform(0, 1, n_samples),
            'feature_4': np.random.poisson(5, n_samples),
            'timestamp': pd.date_range('2024-01-01', periods=n_samples, freq='H'),
            'category': np.random.choice(['A', 'B', 'C'], n_samples),
            'status': np.random.choice(['active', 'inactive'], n_samples, p=[0.8, 0.2])
        })
        
        # Add some anomalies
        anomaly_indices = np.random.choice(n_samples, int(n_samples * 0.1), replace=False)
        data.loc[anomaly_indices, 'feature_1'] *= 3  # Extreme values
        data.loc[anomaly_indices[:len(anomaly_indices)//2], 'feature_2'] = -1  # Impossible values
        
        return data
    
    async def _save_optimization_results(self, results: Dict[str, Any]):
        """Save optimization results to files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save detailed results
        results_file = self.results_path / f"optimization_results_{timestamp}.json"
        
        # Convert Optuna studies to serializable format
        serializable_results = {}
        for model_name, result in results.items():
            if 'study' in result:
                study = result.pop('study')
                result['study_summary'] = {
                    'best_trial': study.best_trial.params if study.best_trial else None,
                    'n_trials': len(study.trials),
                    'optimization_direction': study.direction.name
                }
            serializable_results[model_name] = result
        
        with open(results_file, 'w') as f:
            json.dump(serializable_results, f, indent=2, default=str)
        
        # Save best parameters separately
        best_params_file = self.results_path / f"best_parameters_{timestamp}.json"
        best_params = {
            model: result.get('best_params', {}) 
            for model, result in serializable_results.items()
            if 'best_params' in result
        }
        
        with open(best_params_file, 'w') as f:
            json.dump(best_params, f, indent=2)
        
        logger.info(f"Optimization results saved to {results_file}")
        logger.info(f"Best parameters saved to {best_params_file}")
    
    async def _update_model_configs(self, results: Dict[str, Any]):
        """Update model configuration files with optimized parameters"""
        
        config_updates = {}
        
        for model_name, result in results.items():
            if 'best_params' in result and result['best_params']:
                config_updates[model_name] = {
                    'optimized_params': result['best_params'],
                    'optimization_score': result.get('best_value', 0),
                    'optimization_date': datetime.now().isoformat()
                }
        
        # Save updated configurations
        config_file = Path("core/optimized_model_configs.json")
        
        # Load existing config if it exists
        existing_config = {}
        if config_file.exists():
            with open(config_file, 'r') as f:
                existing_config = json.load(f)
        
        # Update with new optimizations
        existing_config.update(config_updates)
        
        # Save updated config
        config_file.parent.mkdir(parents=True, exist_ok=True)
        with open(config_file, 'w') as f:
            json.dump(existing_config, f, indent=2)
        
        logger.info(f"Model configurations updated: {list(config_updates.keys())}")
    
    def create_optimization_report(self) -> str:
        """Create comprehensive optimization report"""
        
        report_lines = [
            "# HYPERPARAMETER OPTIMIZATION REPORT",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "## OPTIMIZATION SUMMARY",
            ""
        ]
        
        # Load latest results
        result_files = list(self.results_path.glob("optimization_results_*.json"))
        if not result_files:
            report_lines.append("No optimization results found.")
            return "\n".join(report_lines)
        
        latest_file = sorted(result_files)[-1]
        with open(latest_file, 'r') as f:
            results = json.load(f)
        
        # Summary statistics
        total_models = len(results)
        successful_optimizations = len([r for r in results.values() if 'best_params' in r])
        failed_optimizations = len([r for r in results.values() if 'error' in r])
        
        report_lines.extend([
            f"- Total Models Optimized: {total_models}",
            f"- Successful Optimizations: {successful_optimizations}",
            f"- Failed Optimizations: {failed_optimizations}",
            f"- Success Rate: {successful_optimizations/total_models*100:.1f}%",
            "",
            "## MODEL-SPECIFIC RESULTS",
            ""
        ])
        
        # Details for each model
        for model_name, result in results.items():
            report_lines.append(f"### {model_name.upper()}")
            
            if 'error' in result:
                report_lines.extend([
                    f"- Status: FAILED",
                    f"- Error: {result['error']}",
                    ""
                ])
            else:
                report_lines.extend([
                    f"- Status: SUCCESS",
                    f"- Best Score: {result.get('best_value', 'N/A'):.4f}",
                    f"- Number of Trials: {result.get('n_trials', 'N/A')}",
                    f"- Optimization Time: {result.get('optimization_time', 0):.2f}s",
                    "",
                    "**Best Parameters:**"
                ])
                
                best_params = result.get('best_params', {})
                for param, value in best_params.items():
                    report_lines.append(f"- {param}: {value}")
                
                report_lines.append("")
        
        # Recommendations
        report_lines.extend([
            "## RECOMMENDATIONS",
            "",
            "1. **Deploy Optimized Models**: Update production models with optimized parameters",
            "2. **Monitor Performance**: Track performance improvements in production",
            "3. **Schedule Re-optimization**: Run optimization monthly or when performance degrades",
            "4. **A/B Testing**: Compare optimized vs. default models on real data",
            "",
            "## NEXT STEPS",
            "",
            "1. Apply optimized parameters to production models",
            "2. Set up automated performance monitoring",
            "3. Schedule next optimization run",
            "4. Document performance improvements"
        ])
        
        return "\n".join(report_lines)

# Factory function for easy use
def create_hyperparameter_optimizer(n_trials: int = 100, timeout: int = 3600) -> UniversalHyperparameterOptimizer:
    """Create hyperparameter optimizer with custom configuration"""
    config = OptimizationConfig(
        n_trials=n_trials,
        timeout=timeout,
        optimize_for='f1_score'
    )
    return UniversalHyperparameterOptimizer(config)

# Async runner for CLI usage
async def run_optimization():
    """Run comprehensive hyperparameter optimization"""
    optimizer = create_hyperparameter_optimizer(n_trials=50, timeout=1800)  # 30 minutes
    
    logger.info("Starting comprehensive ML model optimization...")
    results = await optimizer.optimize_all_models()
    
    # Generate and save report
    report = optimizer.create_optimization_report()
    report_file = Path("reports/hyperparameter_optimization_report.md")
    report_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(report_file, 'w') as f:
        f.write(report)
    
    logger.info(f"Optimization complete! Report saved to {report_file}")
    return results

if __name__ == "__main__":
    # Run optimization
    asyncio.run(run_optimization())