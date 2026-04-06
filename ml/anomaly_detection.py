"""
Advanced Anomaly Detection Engine for Self-Healing ETL Pipeline
Implements ensemble-based detection with multiple algorithms
Based on thesis requirements for multimodal anomaly detection
"""

import logging
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime, timedelta
import joblib
import json
from pathlib import Path
import warnings
from sklearn.ensemble import IsolationForest
from sklearn.svm import OneClassSVM
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.covariance import EllipticEnvelope
from sklearn.neighbors import LocalOutlierFactor
import tensorflow as tf
from tensorflow import keras
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings('ignore')
logger = logging.getLogger(__name__)

class TabularAnomalyDetector:
    """
    Advanced tabular data anomaly detection using ensemble methods
    Combines multiple algorithms for robust detection
    """
    
    def __init__(self, contamination: float = 0.1):
        self.contamination = contamination
        self.models = {}
        self.scalers = {}
        self.is_fitted = False
        self.feature_importance = {}
        
        # Initialize multiple detectors
        self._init_detectors()
        
    def _init_detectors(self):
        """Initialize ensemble of anomaly detection algorithms"""
        self.models = {
            'isolation_forest': IsolationForest(
                contamination=self.contamination,
                random_state=42,
                n_estimators=100,
                n_jobs=-1
            ),
            'one_class_svm': OneClassSVM(
                nu=self.contamination,
                kernel='rbf',
                gamma='scale'
            ),
            'elliptic_envelope': EllipticEnvelope(
                contamination=self.contamination,
                random_state=42
            ),
            'local_outlier_factor': LocalOutlierFactor(
                n_neighbors=20,
                contamination=self.contamination,
                n_jobs=-1
            )
        }
        
        self.scalers = {
            'standard': StandardScaler(),
            'robust': StandardScaler()  # Can be replaced with RobustScaler
        }
    
    def fit(self, data: pd.DataFrame, update_existing: bool = False):
        """
        Fit anomaly detection models on training data
        
        Args:
            data: Training DataFrame
            update_existing: Whether to update existing models or retrain
        """
        logger.info("Training tabular anomaly detection models...")
        
        # Prepare data
        numeric_data = self._prepare_features(data)
        
        if numeric_data.empty:
            logger.warning("No numeric features found for anomaly detection")
            return
        
        # Scale features
        X_scaled = self.scalers['standard'].fit_transform(numeric_data.fillna(0))
        
        # Train each model
        for name, model in self.models.items():
            try:
                if name == 'local_outlier_factor':
                    # LOF doesn't have fit method, only fit_predict
                    model.fit(X_scaled)
                    self.models[name] = model
                else:
                    self.models[name] = model.fit(X_scaled)
                    
                logger.info(f"Trained {name} successfully")
                
            except Exception as e:
                logger.error(f"Failed to train {name}: {e}")
        
        # Calculate feature importance (using Isolation Forest)
        if 'isolation_forest' in self.models:
            try:
                # Feature importance approximation
                if_model = self.models['isolation_forest']
                # Use path lengths as proxy for importance
                path_lengths = if_model.decision_function(X_scaled)
                feature_scores = np.abs(np.corrcoef(X_scaled.T, path_lengths)[:-1, -1])
                
                self.feature_importance = dict(zip(
                    numeric_data.columns, 
                    feature_scores
                ))
            except Exception as e:
                logger.warning(f"Could not calculate feature importance: {e}")
        
        self.is_fitted = True
        logger.info("Tabular anomaly detection training completed")
    
    def detect(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Detect anomalies using ensemble approach
        
        Returns:
            Dictionary with detection results and confidence scores
        """
        if not self.is_fitted:
            logger.warning("Models not fitted, performing quick fit...")
            self.fit(data.sample(min(1000, len(data))))
        
        # Prepare features
        numeric_data = self._prepare_features(data)
        
        if numeric_data.empty:
            return {
                "detected": False,
                "count": 0,
                "indices": [],
                "confidence_scores": [],
                "method": "no_numeric_features"
            }
        
        # Scale features
        X_scaled = self.scalers['standard'].transform(numeric_data.fillna(0))
        
        # Get predictions from each model
        predictions = {}
        confidence_scores = {}
        
        for name, model in self.models.items():
            try:
                if name == 'local_outlier_factor':
                    pred = model.fit_predict(X_scaled)
                    scores = model.negative_outlier_factor_
                else:
                    pred = model.predict(X_scaled)
                    scores = model.decision_function(X_scaled) if hasattr(model, 'decision_function') else pred
                
                predictions[name] = pred
                confidence_scores[name] = scores
                
            except Exception as e:
                logger.error(f"Prediction failed for {name}: {e}")
        
        # Ensemble voting
        ensemble_predictions = self._ensemble_vote(predictions)
        ensemble_scores = self._combine_scores(confidence_scores)
        
        # Find anomalies
        anomaly_indices = np.where(ensemble_predictions == -1)[0].tolist()
        
        return {
            "detected": len(anomaly_indices) > 0,
            "count": len(anomaly_indices),
            "indices": anomaly_indices,
            "confidence_scores": ensemble_scores.tolist() if isinstance(ensemble_scores, np.ndarray) else [],
            "individual_predictions": {k: v.tolist() for k, v in predictions.items()},
            "method": "ensemble_tabular",
            "feature_importance": self.feature_importance
        }
    
    def _prepare_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Prepare numeric features for anomaly detection"""
        numeric_data = data.select_dtypes(include=[np.number])
        
        # Remove columns with all same values
        for col in numeric_data.columns:
            if numeric_data[col].nunique() <= 1:
                numeric_data = numeric_data.drop(columns=[col])
        
        return numeric_data
    
    def _ensemble_vote(self, predictions: Dict[str, np.ndarray]) -> np.ndarray:
        """Combine predictions using majority voting"""
        if not predictions:
            return np.array([])
        
        # Stack predictions
        pred_matrix = np.column_stack(list(predictions.values()))
        
        # Majority vote (-1 for anomaly, 1 for normal)
        ensemble_pred = np.apply_along_axis(
            lambda x: -1 if np.sum(x == -1) > len(x) / 2 else 1,
            axis=1,
            arr=pred_matrix
        )
        
        return ensemble_pred
    
    def _combine_scores(self, scores: Dict[str, np.ndarray]) -> np.ndarray:
        """Combine confidence scores from multiple models"""
        if not scores:
            return np.array([])
        
        # Normalize scores to [0, 1]
        normalized_scores = {}
        for name, score in scores.items():
            min_score, max_score = np.min(score), np.max(score)
            if max_score > min_score:
                normalized_scores[name] = (score - min_score) / (max_score - min_score)
            else:
                normalized_scores[name] = np.ones_like(score) * 0.5
        
        # Average normalized scores
        score_matrix = np.column_stack(list(normalized_scores.values()))
        return np.mean(score_matrix, axis=1)

class TimeSeriesAnomalyDetector:
    """
    Time series anomaly detection using LSTM Autoencoders and statistical methods
    """
    
    def __init__(self, sequence_length: int = 50, threshold_percentile: float = 95):
        self.sequence_length = sequence_length
        self.threshold_percentile = threshold_percentile
        self.autoencoder = None
        self.scaler = StandardScaler()
        self.threshold = None
        self.is_fitted = False
        
    def _build_autoencoder(self, n_features: int) -> keras.Model:
        """Build LSTM Autoencoder model"""
        # Encoder
        encoder_inputs = keras.Input(shape=(self.sequence_length, n_features))
        encoded = keras.layers.LSTM(64, activation='tanh', return_sequences=True)(encoder_inputs)
        encoded = keras.layers.LSTM(32, activation='tanh', return_sequences=False)(encoded)
        encoded = keras.layers.RepeatVector(self.sequence_length)(encoded)
        
        # Decoder
        decoded = keras.layers.LSTM(32, activation='tanh', return_sequences=True)(encoded)
        decoded = keras.layers.LSTM(64, activation='tanh', return_sequences=True)(decoded)
        decoded = keras.layers.TimeDistributed(keras.layers.Dense(n_features))(decoded)
        
        autoencoder = keras.Model(encoder_inputs, decoded)
        autoencoder.compile(optimizer='adam', loss='mse')
        
        return autoencoder
    
    def _create_sequences(self, data: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Create sequences for time series modeling"""
        sequences = []
        targets = []
        
        for i in range(len(data) - self.sequence_length):
            seq = data[i:(i + self.sequence_length)]
            target = data[i:(i + self.sequence_length)]  # Autoencoder target
            sequences.append(seq)
            targets.append(target)
        
        return np.array(sequences), np.array(targets)
    
    def fit(self, data: pd.DataFrame, time_column: str = None):
        """
        Fit time series anomaly detection model
        
        Args:
            data: Time series DataFrame
            time_column: Name of time column (auto-detected if None)
        """
        logger.info("Training time series anomaly detection...")
        
        # Prepare time series data
        if time_column is None:
            # Try to find time column
            time_columns = data.select_dtypes(include=['datetime64', 'object']).columns
            for col in time_columns:
                try:
                    pd.to_datetime(data[col])
                    time_column = col
                    break
                except:
                    continue
        
        # Sort by time if time column found
        if time_column and time_column in data.columns:
            data = data.sort_values(time_column)
        
        # Get numeric data
        numeric_data = data.select_dtypes(include=[np.number])
        
        if numeric_data.empty:
            logger.warning("No numeric data for time series anomaly detection")
            return
        
        # Scale data
        scaled_data = self.scaler.fit_transform(numeric_data.fillna(method='ffill').fillna(0))
        
        # Create sequences
        X_train, y_train = self._create_sequences(scaled_data)
        
        if len(X_train) < 10:
            logger.warning("Not enough data for time series modeling")
            return
        
        # Build and train autoencoder
        self.autoencoder = self._build_autoencoder(scaled_data.shape[1])
        
        # Train with early stopping
        early_stopping = keras.callbacks.EarlyStopping(
            monitor='loss',
            patience=10,
            restore_best_weights=True
        )
        
        history = self.autoencoder.fit(
            X_train, y_train,
            epochs=50,
            batch_size=32,
            validation_split=0.1,
            callbacks=[early_stopping],
            verbose=0
        )
        
        # Calculate reconstruction threshold
        train_predictions = self.autoencoder.predict(X_train, verbose=0)
        train_mse = np.mean(np.square(X_train - train_predictions), axis=(1, 2))
        self.threshold = np.percentile(train_mse, self.threshold_percentile)
        
        self.is_fitted = True
        logger.info(f"Time series model trained with threshold: {self.threshold:.4f}")
    
    def detect(self, data: pd.DataFrame, time_column: str = None) -> Dict[str, Any]:
        """
        Detect time series anomalies
        """
        if not self.is_fitted:
            logger.warning("Model not fitted, performing quick fit...")
            self.fit(data)
            
            if not self.is_fitted:
                return {
                    "detected": False,
                    "count": 0,
                    "indices": [],
                    "method": "time_series_not_fitted"
                }
        
        # Prepare data
        if time_column and time_column in data.columns:
            data = data.sort_values(time_column)
        
        numeric_data = data.select_dtypes(include=[np.number])
        
        if numeric_data.empty:
            return {
                "detected": False,
                "count": 0,
                "indices": [],
                "method": "no_numeric_features"
            }
        
        # Scale data
        scaled_data = self.scaler.transform(numeric_data.fillna(method='ffill').fillna(0))
        
        # Create sequences
        X_test, _ = self._create_sequences(scaled_data)
        
        if len(X_test) == 0:
            return {
                "detected": False,
                "count": 0,
                "indices": [],
                "method": "insufficient_data"
            }
        
        # Predict and calculate reconstruction error
        predictions = self.autoencoder.predict(X_test, verbose=0)
        mse = np.mean(np.square(X_test - predictions), axis=(1, 2))
        
        # Find anomalies
        anomaly_mask = mse > self.threshold
        anomaly_indices = np.where(anomaly_mask)[0]
        
        # Adjust indices for sequence offset
        adjusted_indices = anomaly_indices + self.sequence_length
        
        return {
            "detected": len(anomaly_indices) > 0,
            "count": len(anomaly_indices),
            "indices": adjusted_indices.tolist(),
            "reconstruction_errors": mse.tolist(),
            "threshold": self.threshold,
            "method": "lstm_autoencoder"
        }

class ProcessAnomalyDetector:
    """
    Process and workflow anomaly detection for ETL pipeline execution logs
    """
    
    def __init__(self):
        self.normal_patterns = []
        self.execution_history = []
        self.pattern_encoder = None
        self.threshold = 0.8
        
    def fit(self, execution_logs: List[Dict[str, Any]]):
        """
        Learn normal execution patterns from historical logs
        """
        logger.info("Learning normal execution patterns...")
        
        self.execution_history = execution_logs
        
        # Extract execution patterns
        patterns = []
        for log in execution_logs:
            pattern = self._extract_pattern(log)
            if pattern:
                patterns.append(pattern)
        
        self.normal_patterns = patterns
        logger.info(f"Learned {len(self.normal_patterns)} normal patterns")
    
    def detect(self, current_execution: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect anomalous execution patterns
        """
        current_pattern = self._extract_pattern(current_execution)
        
        if not current_pattern or not self.normal_patterns:
            return {
                "detected": False,
                "count": 0,
                "method": "process_pattern_insufficient_data"
            }
        
        # Calculate similarity to normal patterns
        similarities = []
        for normal_pattern in self.normal_patterns:
            similarity = self._calculate_similarity(current_pattern, normal_pattern)
            similarities.append(similarity)
        
        max_similarity = max(similarities) if similarities else 0
        
        is_anomaly = max_similarity < self.threshold
        
        return {
            "detected": is_anomaly,
            "count": 1 if is_anomaly else 0,
            "similarity_score": max_similarity,
            "threshold": self.threshold,
            "method": "process_pattern_matching"
        }
    
    def _extract_pattern(self, execution_log: Dict[str, Any]) -> Dict[str, Any]:
        """Extract key patterns from execution log"""
        return {
            "execution_time": execution_log.get("execution_time", 0),
            "status": execution_log.get("status", "unknown"),
            "data_size": execution_log.get("data_processed", 0),
            "anomalies_found": execution_log.get("anomalies_detected", 0),
            "hour_of_day": datetime.now().hour,
            "pipeline_type": execution_log.get("pipeline_type", "default")
        }
    
    def _calculate_similarity(self, pattern1: Dict, pattern2: Dict) -> float:
        """Calculate similarity between execution patterns"""
        similarity_score = 0
        total_weight = 0
        
        weights = {
            "execution_time": 0.3,
            "status": 0.4,
            "data_size": 0.2,
            "anomalies_found": 0.1
        }
        
        for key, weight in weights.items():
            if key in pattern1 and key in pattern2:
                if key == "status":
                    score = 1.0 if pattern1[key] == pattern2[key] else 0.0
                else:
                    val1, val2 = pattern1[key], pattern2[key]
                    if val1 == 0 and val2 == 0:
                        score = 1.0
                    elif val1 == 0 or val2 == 0:
                        score = 0.0
                    else:
                        score = min(val1, val2) / max(val1, val2)
                
                similarity_score += score * weight
                total_weight += weight
        
        return similarity_score / total_weight if total_weight > 0 else 0

class AnomalyDetectionEngine:
    """
    Main anomaly detection engine combining all detection methods
    Implements ensemble approach from thesis methodology
    """
    
    def __init__(self):
        self.tabular_detector = TabularAnomalyDetector()
        self.timeseries_detector = TimeSeriesAnomalyDetector()
        self.process_detector = ProcessAnomalyDetector()
        
        self.models_path = Path("ml/models")
        self.models_path.mkdir(parents=True, exist_ok=True)
        
        self.performance_history = []
        
        logger.info("Initialized multi-modal anomaly detection engine")
    
    def fit(self, data: pd.DataFrame, execution_logs: List[Dict] = None):
        """
        Train all anomaly detection models
        """
        logger.info("Training ensemble anomaly detection models...")
        
        # Train tabular detector
        self.tabular_detector.fit(data)
        
        # Train time series detector if temporal data available
        time_columns = data.select_dtypes(include=['datetime64', 'object']).columns
        if len(time_columns) > 0:
            self.timeseries_detector.fit(data, time_columns[0])
        
        # Train process detector if logs available
        if execution_logs:
            self.process_detector.fit(execution_logs)
        
        # Save models
        self.save_models()
        
        logger.info("Ensemble anomaly detection training completed")
    
    def detect_ensemble(self, data: pd.DataFrame, execution_context: Dict = None) -> Dict[str, Any]:
        """
        Perform comprehensive anomaly detection using all methods
        """
        results = {
            "timestamp": datetime.now().isoformat(),
            "total_detected": 0,
            "methods_used": [],
            "combined_anomalies": set(),
            "detailed_results": {}
        }
        
        # Tabular anomaly detection
        try:
            tabular_result = self.tabular_detector.detect(data)
            results["detailed_results"]["tabular"] = tabular_result
            results["methods_used"].append("tabular")
            
            if tabular_result["detected"]:
                results["combined_anomalies"].update(tabular_result["indices"])
        except Exception as e:
            logger.error(f"Tabular detection failed: {e}")
        
        # Time series anomaly detection
        try:
            ts_result = self.timeseries_detector.detect(data)
            results["detailed_results"]["timeseries"] = ts_result
            results["methods_used"].append("timeseries")
            
            if ts_result["detected"]:
                results["combined_anomalies"].update(ts_result["indices"])
        except Exception as e:
            logger.error(f"Time series detection failed: {e}")
        
        # Process anomaly detection
        if execution_context:
            try:
                process_result = self.process_detector.detect(execution_context)
                results["detailed_results"]["process"] = process_result
                results["methods_used"].append("process")
            except Exception as e:
                logger.error(f"Process detection failed: {e}")
        
        # Combine results
        results["combined_anomalies"] = list(results["combined_anomalies"])
        results["total_detected"] = len(results["combined_anomalies"])
        results["detected"] = results["total_detected"] > 0
        
        # Calculate confidence scores
        results["confidence"] = self._calculate_ensemble_confidence(results["detailed_results"])
        
        # Log performance
        self._log_performance(results)
        
        return results
    
    def remove_anomalies(self, data: pd.DataFrame, anomaly_indices: List[int]) -> pd.DataFrame:
        """Remove identified anomalies from dataset"""
        clean_data = data.drop(index=anomaly_indices)
        logger.info(f"Removed {len(anomaly_indices)} anomalous records")
        return clean_data.reset_index(drop=True)
    
    def impute_anomalies(self, data: pd.DataFrame, anomaly_indices: List[int]) -> pd.DataFrame:
        """Impute anomalous values using statistical methods"""
        imputed_data = data.copy()
        
        for idx in anomaly_indices:
            if idx < len(imputed_data):
                # Simple imputation with median for numeric columns
                for col in imputed_data.select_dtypes(include=[np.number]).columns:
                    median_val = imputed_data[col].median()
                    imputed_data.loc[idx, col] = median_val
        
        logger.info(f"Imputed {len(anomaly_indices)} anomalous records")
        return imputed_data
    
    def transform_anomalies(self, data: pd.DataFrame, anomaly_indices: List[int]) -> pd.DataFrame:
        """Transform anomalous values using domain knowledge"""
        transformed_data = data.copy()
        
        # Apply transformations (e.g., cap outliers)
        for col in transformed_data.select_dtypes(include=[np.number]).columns:
            q99 = transformed_data[col].quantile(0.99)
            q01 = transformed_data[col].quantile(0.01)
            
            for idx in anomaly_indices:
                if idx < len(transformed_data):
                    val = transformed_data.loc[idx, col]
                    if val > q99:
                        transformed_data.loc[idx, col] = q99
                    elif val < q01:
                        transformed_data.loc[idx, col] = q01
        
        logger.info(f"Transformed {len(anomaly_indices)} anomalous records")
        return transformed_data
    
    def save_models(self):
        """Save trained models to disk"""
        try:
            # Save tabular model
            if self.tabular_detector.is_fitted:
                joblib.dump(
                    self.tabular_detector,
                    self.models_path / "tabular_anomaly_detector.pkl"
                )
            
            # Save time series model
            if self.timeseries_detector.is_fitted and self.timeseries_detector.autoencoder:
                self.timeseries_detector.autoencoder.save(
                    self.models_path / "ts_anomaly_autoencoder.h5"
                )
                joblib.dump(
                    self.timeseries_detector.scaler,
                    self.models_path / "ts_anomaly_scaler.pkl"
                )
            
            logger.info("Anomaly detection models saved successfully")
            
        except Exception as e:
            logger.error(f"Failed to save models: {e}")
    
    def load_models(self):
        """Load pre-trained models from disk"""
        try:
            # Load tabular model
            tabular_path = self.models_path / "tabular_anomaly_detector.pkl"
            if tabular_path.exists():
                self.tabular_detector = joblib.load(tabular_path)
            
            # Load time series model
            ts_model_path = self.models_path / "ts_anomaly_autoencoder.h5"
            ts_scaler_path = self.models_path / "ts_anomaly_scaler.pkl"
            
            if ts_model_path.exists() and ts_scaler_path.exists():
                self.timeseries_detector.autoencoder = keras.models.load_model(ts_model_path)
                self.timeseries_detector.scaler = joblib.load(ts_scaler_path)
                self.timeseries_detector.is_fitted = True
            
            logger.info("Anomaly detection models loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load models: {e}")
    
    def _calculate_ensemble_confidence(self, detailed_results: Dict) -> float:
        """Calculate overall confidence in anomaly detection"""
        confidences = []
        
        for method, result in detailed_results.items():
            if method == "tabular" and "confidence_scores" in result:
                if result["confidence_scores"]:
                    confidences.append(np.mean(result["confidence_scores"]))
            elif method == "timeseries" and "reconstruction_errors" in result:
                if result["reconstruction_errors"]:
                    # Normalize reconstruction errors to confidence
                    errors = np.array(result["reconstruction_errors"])
                    if len(errors) > 0:
                        normalized = 1 - (errors / np.max(errors)) if np.max(errors) > 0 else np.ones_like(errors)
                        confidences.append(np.mean(normalized))
            elif method == "process" and "similarity_score" in result:
                confidences.append(1 - result["similarity_score"])
        
        return np.mean(confidences) if confidences else 0.5
    
    def _log_performance(self, results: Dict):
        """Log performance metrics for continuous improvement"""
        self.performance_history.append({
            "timestamp": results["timestamp"],
            "total_detected": results["total_detected"],
            "methods_used": len(results["methods_used"]),
            "confidence": results.get("confidence", 0)
        })
        
        # Keep only recent history
        if len(self.performance_history) > 1000:
            self.performance_history = self.performance_history[-1000:]
        
        # Save performance log
        log_file = Path("logs/anomaly_detection_performance.json")
        log_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(log_file, 'a') as f:
            json.dump(self.performance_history[-1], f)
            f.write('\n')

def create_synthetic_anomaly_data():
    """Create synthetic data with known anomalies for testing"""
    np.random.seed(42)
    
    # Generate normal data
    normal_data = pd.DataFrame({
        'feature1': np.random.normal(100, 15, 1000),
        'feature2': np.random.normal(50, 10, 1000),
        'feature3': np.random.exponential(2, 1000),
        'timestamp': pd.date_range('2024-01-01', periods=1000, freq='H')
    })
    
    # Inject anomalies
    anomaly_indices = np.random.choice(1000, 50, replace=False)
    
    # Extreme values
    normal_data.loc[anomaly_indices[:25], 'feature1'] = np.random.normal(200, 5, 25)
    
    # Contextual anomalies (wrong values at wrong times)
    normal_data.loc[anomaly_indices[25:], 'feature2'] = np.random.normal(0, 5, 25)
    
    return normal_data, anomaly_indices.tolist()

if __name__ == "__main__":
    # Test the anomaly detection engine
    logger.basicConfig(level=logging.INFO)
    
    # Create test data
    test_data, true_anomalies = create_synthetic_anomaly_data()
    
    # Initialize and train engine
    engine = AnomalyDetectionEngine()
    engine.fit(test_data)
    
    # Test detection
    results = engine.detect_ensemble(test_data)
    
    print(f"\nAnomaly Detection Results:")
    print(f"Total anomalies detected: {results['total_detected']}")
    print(f"Methods used: {results['methods_used']}")
    print(f"Confidence: {results['confidence']:.3f}")
    print(f"True anomalies: {len(true_anomalies)}")
    
    # Calculate detection accuracy
    detected_set = set(results['combined_anomalies'])
    true_set = set(true_anomalies)
    
    true_positives = len(detected_set & true_set)
    false_positives = len(detected_set - true_set)
    false_negatives = len(true_set - detected_set)
    
    precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
    recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
    
    print(f"\nPerformance Metrics:")
    print(f"Precision: {precision:.3f}")
    print(f"Recall: {recall:.3f}")
    print(f"F1-Score: {2 * precision * recall / (precision + recall):.3f}" if (precision + recall) > 0 else "F1-Score: 0.000")