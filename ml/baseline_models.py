"""
Baseline Models for Comparison and Validation
Implements traditional ETL monitoring and recovery mechanisms for benchmarking
against the AI-powered self-healing system

Based on thesis requirements for performance comparison
"""

import logging
import time
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod
import json
from pathlib import Path
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

class BaselineETLSystem(ABC):
    """Abstract base class for traditional ETL systems"""
    
    @abstractmethod
    def process_data(self, data_source: str) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def detect_anomalies(self, data: pd.DataFrame) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def handle_schema_drift(self, data: pd.DataFrame) -> pd.DataFrame:
        pass

class TraditionalETL(BaselineETLSystem):
    """
    Traditional ETL system with rule-based monitoring
    Represents common industry practices without AI enhancement
    """
    
    def __init__(self):
        self.name = "Traditional ETL"
        self.version = "1.0.0"
        self.failures = 0
        self.manual_interventions = 0
        
        # Simple rule-based thresholds
        self.anomaly_threshold = 3.0  # Standard deviations
        self.null_threshold = 0.1     # 10% null values trigger warning
        self.performance_log = []
        
        logger.info(f"Initialized {self.name} v{self.version}")
    
    def process_data(self, data_source: str) -> Dict[str, Any]:
        """Traditional ETL processing pipeline"""
        start_time = time.time()
        pipeline_id = f"traditional_{int(time.time())}"
        
        try:
            # Step 1: Basic data loading
            data = self._load_data(data_source)
            
            # Step 2: Simple validation
            validation_result = self._validate_data(data)
            if not validation_result["valid"]:
                self.failures += 1
                return {
                    "pipeline_id": pipeline_id,
                    "status": "failed",
                    "error": validation_result["error"],
                    "execution_time": time.time() - start_time,
                    "manual_intervention_required": True
                }
            
            # Step 3: Basic anomaly detection
            anomalies = self.detect_anomalies(data)
            if anomalies["count"] > 10:  # Hard threshold
                logger.warning(f"High anomaly count: {anomalies['count']}")
                self.manual_interventions += 1
            
            # Step 4: Schema validation
            if not self._validate_schema(data):
                processed_data = self.handle_schema_drift(data)
                if processed_data is None:
                    self.failures += 1
                    self.manual_interventions += 1
                    return {
                        "pipeline_id": pipeline_id,
                        "status": "failed",
                        "error": "Schema validation failed - manual intervention required",
                        "execution_time": time.time() - start_time,
                        "manual_intervention_required": True
                    }
            else:
                processed_data = data
            
            # Step 5: Basic processing
            result_data = self._apply_basic_transformations(processed_data)
            
            execution_time = time.time() - start_time
            result = {
                "pipeline_id": pipeline_id,
                "status": "success",
                "execution_time": execution_time,
                "data_processed": len(result_data),
                "anomalies_detected": anomalies["count"],
                "manual_intervention_required": False
            }
            
            self._log_performance(result)
            return result
            
        except Exception as e:
            self.failures += 1
            self.manual_interventions += 1
            logger.error(f"Traditional ETL failed: {str(e)}")
            
            return {
                "pipeline_id": pipeline_id,
                "status": "failed",
                "error": str(e),
                "execution_time": time.time() - start_time,
                "manual_intervention_required": True
            }
    
    def detect_anomalies(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Simple statistical anomaly detection"""
        anomalies = []
        
        # Check for statistical outliers (Z-score > threshold)
        numeric_columns = data.select_dtypes(include=[np.number]).columns
        
        for col in numeric_columns:
            if data[col].std() > 0:  # Avoid division by zero
                z_scores = np.abs((data[col] - data[col].mean()) / data[col].std())
                outliers = data[z_scores > self.anomaly_threshold].index.tolist()
                anomalies.extend(outliers)
        
        return {
            "detected": len(anomalies) > 0,
            "count": len(anomalies),
            "indices": list(set(anomalies)),
            "method": "z_score",
            "threshold": self.anomaly_threshold
        }
    
    def handle_schema_drift(self, data: pd.DataFrame) -> Optional[pd.DataFrame]:
        """Basic schema drift handling - often requires manual intervention"""
        expected_columns = ["timestamp", "user_id", "amount", "status"]
        
        if not all(col in data.columns for col in expected_columns):
            logger.error("Schema mismatch - manual intervention required")
            return None  # Requires manual fix
        
        # Try simple column ordering
        try:
            return data[expected_columns + [col for col in data.columns if col not in expected_columns]]
        except KeyError:
            return None
    
    def _load_data(self, data_source: str) -> pd.DataFrame:
        """Basic data loading without fault tolerance"""
        return pd.read_csv(data_source)
    
    def _validate_data(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Basic data validation"""
        if data.empty:
            return {"valid": False, "error": "Empty dataset"}
        
        null_percentage = data.isnull().sum().sum() / (data.shape[0] * data.shape[1])
        if null_percentage > self.null_threshold:
            return {"valid": False, "error": f"Too many null values: {null_percentage:.2%}"}
        
        return {"valid": True}
    
    def _validate_schema(self, data: pd.DataFrame) -> bool:
        """Basic schema validation"""
        expected_columns = ["timestamp", "user_id", "amount", "status"]
        return all(col in data.columns for col in expected_columns)
    
    def _apply_basic_transformations(self, data: pd.DataFrame) -> pd.DataFrame:
        """Apply basic transformations"""
        # Simple transformations
        processed = data.copy()
        
        # Fill null values with default
        processed = processed.fillna(0)
        
        # Basic type conversions
        if 'amount' in processed.columns:
            processed['amount'] = pd.to_numeric(processed['amount'], errors='coerce')
        
        return processed
    
    def _log_performance(self, result: Dict[str, Any]):
        """Log performance metrics"""
        self.performance_log.append({
            "timestamp": datetime.now().isoformat(),
            "system": self.name,
            **result
        })

class CloudBasedETL(BaselineETLSystem):
    """
    Simulated cloud-based ETL system (AWS Glue, Azure Data Factory style)
    Represents managed ETL services with some automation but high cost
    """
    
    def __init__(self):
        self.name = "Cloud-Based ETL"
        self.version = "1.0.0"
        self.cost_per_execution = 0.50  # Simulated cost in USD
        self.total_cost = 0.0
        self.automatic_scaling = True
        self.performance_log = []
        
        logger.info(f"Initialized {self.name} v{self.version}")
    
    def process_data(self, data_source: str) -> Dict[str, Any]:
        """Cloud-based ETL processing with managed services"""
        start_time = time.time()
        pipeline_id = f"cloud_{int(time.time())}"
        
        # Simulate cloud processing cost
        self.total_cost += self.cost_per_execution
        
        try:
            # Cloud services provide better fault tolerance
            data = pd.read_csv(data_source)
            
            # Managed anomaly detection (basic)
            anomalies = self.detect_anomalies(data)
            
            # Automatic scaling simulation
            processing_time = max(0.1, len(data) / 10000)  # Scale with data size
            time.sleep(processing_time)  # Simulate processing
            
            # Cloud schema evolution (limited)
            if not self._cloud_schema_validation(data):
                data = self.handle_schema_drift(data)
            
            execution_time = time.time() - start_time
            result = {
                "pipeline_id": pipeline_id,
                "status": "success",
                "execution_time": execution_time,
                "data_processed": len(data),
                "anomalies_detected": anomalies["count"],
                "cost_incurred": self.cost_per_execution,
                "auto_scaled": self.automatic_scaling
            }
            
            self._log_performance(result)
            return result
            
        except Exception as e:
            logger.error(f"Cloud ETL failed: {str(e)}")
            return {
                "pipeline_id": pipeline_id,
                "status": "failed",
                "error": str(e),
                "execution_time": time.time() - start_time,
                "cost_incurred": self.cost_per_execution
            }
    
    def detect_anomalies(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Cloud-managed anomaly detection with ML services"""
        # Simulated cloud ML service for anomaly detection
        from sklearn.ensemble import IsolationForest
        
        numeric_data = data.select_dtypes(include=[np.number])
        if numeric_data.empty:
            return {"detected": False, "count": 0, "method": "cloud_ml"}
        
        try:
            iso_forest = IsolationForest(contamination=0.1, random_state=42)
            anomaly_labels = iso_forest.fit_predict(numeric_data.fillna(0))
            anomaly_count = sum(1 for label in anomaly_labels if label == -1)
            
            return {
                "detected": anomaly_count > 0,
                "count": anomaly_count,
                "method": "cloud_ml_isolation_forest"
            }
        except Exception as e:
            logger.warning(f"Cloud anomaly detection failed: {e}")
            return {"detected": False, "count": 0, "method": "fallback"}
    
    def handle_schema_drift(self, data: pd.DataFrame) -> pd.DataFrame:
        """Cloud-managed schema evolution (limited flexibility)"""
        # Cloud services have some schema evolution capabilities
        # but still limited compared to full AI-driven approach
        
        # Basic column renaming inference
        column_mapping = {
            "user_id": ["userid", "user", "id"],
            "amount": ["value", "amt", "price"],
            "timestamp": ["time", "date", "created_at"]
        }
        
        for target_col, possible_names in column_mapping.items():
            if target_col not in data.columns:
                for possible in possible_names:
                    if possible in data.columns:
                        data = data.rename(columns={possible: target_col})
                        logger.info(f"Auto-renamed column: {possible} -> {target_col}")
                        break
        
        return data
    
    def _cloud_schema_validation(self, data: pd.DataFrame) -> bool:
        """Cloud schema validation"""
        required_patterns = ["id", "amount", "time"]
        columns_lower = [col.lower() for col in data.columns]
        return any(pattern in " ".join(columns_lower) for pattern in required_patterns)
    
    def _log_performance(self, result: Dict[str, Any]):
        """Log performance with cost tracking"""
        self.performance_log.append({
            "timestamp": datetime.now().isoformat(),
            "system": self.name,
            "total_cost": self.total_cost,
            **result
        })

class BenchmarkRunner:
    """
    Comprehensive benchmarking system for comparing ETL approaches
    Implements evaluation framework from thesis methodology
    """
    
    def __init__(self):
        self.systems = {
            "traditional": TraditionalETL(),
            "cloud": CloudBasedETL()
        }
        self.benchmark_results = []
        self.test_datasets = []
    
    def add_system(self, name: str, system: BaselineETLSystem):
        """Add a new system for benchmarking"""
        self.systems[name] = system
    
    def add_test_dataset(self, name: str, path: str, fault_types: List[str] = None):
        """Add test dataset with optional fault injection"""
        self.test_datasets.append({
            "name": name,
            "path": path,
            "fault_types": fault_types or []
        })
    
    def run_benchmark(self, iterations: int = 5) -> Dict[str, Any]:
        """Run comprehensive benchmark comparing all systems"""
        logger.info(f"Starting benchmark with {len(self.systems)} systems and {len(self.test_datasets)} datasets")
        
        results = {}
        
        for system_name, system in self.systems.items():
            logger.info(f"Benchmarking {system_name}...")
            
            system_results = {
                "executions": [],
                "metrics": {
                    "avg_execution_time": 0,
                    "success_rate": 0,
                    "manual_intervention_rate": 0,
                    "fault_recovery_rate": 0,
                    "total_cost": getattr(system, 'total_cost', 0),
                    "anomaly_detection_accuracy": 0
                }
            }
            
            total_executions = 0
            successful_executions = 0
            manual_interventions = 0
            total_time = 0
            
            for dataset in self.test_datasets:
                for iteration in range(iterations):
                    try:
                        # Inject faults if specified
                        test_data_path = self._prepare_test_data(dataset, iteration)
                        
                        # Execute pipeline
                        result = system.process_data(test_data_path)
                        
                        system_results["executions"].append(result)
                        total_executions += 1
                        total_time += result.get("execution_time", 0)
                        
                        if result["status"] == "success":
                            successful_executions += 1
                        
                        if result.get("manual_intervention_required", False):
                            manual_interventions += 1
                            
                    except Exception as e:
                        logger.error(f"Benchmark execution failed: {e}")
                        total_executions += 1
            
            # Calculate metrics
            if total_executions > 0:
                system_results["metrics"]["avg_execution_time"] = total_time / total_executions
                system_results["metrics"]["success_rate"] = successful_executions / total_executions
                system_results["metrics"]["manual_intervention_rate"] = manual_interventions / total_executions
            
            results[system_name] = system_results
        
        # Generate comparison report
        comparison_report = self._generate_comparison_report(results)
        
        # Save results
        self._save_benchmark_results(results, comparison_report)
        
        return {
            "results": results,
            "comparison": comparison_report,
            "timestamp": datetime.now().isoformat()
        }
    
    def inject_faults(self, data: pd.DataFrame, fault_types: List[str]) -> pd.DataFrame:
        """Inject various types of faults for testing"""
        faulty_data = data.copy()
        
        for fault_type in fault_types:
            if fault_type == "missing_columns":
                # Remove random columns
                cols_to_remove = np.random.choice(faulty_data.columns, 
                                                size=min(2, len(faulty_data.columns)//2), 
                                                replace=False)
                faulty_data = faulty_data.drop(columns=cols_to_remove)
                
            elif fault_type == "null_values":
                # Inject null values
                mask = np.random.random(faulty_data.shape) < 0.3
                faulty_data = faulty_data.mask(mask)
                
            elif fault_type == "type_mismatch":
                # Change column types
                for col in faulty_data.select_dtypes(include=[np.number]).columns[:2]:
                    faulty_data[col] = faulty_data[col].astype(str)
                    
            elif fault_type == "duplicate_rows":
                # Add duplicate rows
                duplicate_rows = faulty_data.sample(n=min(100, len(faulty_data)//10))
                faulty_data = pd.concat([faulty_data, duplicate_rows], ignore_index=True)
                
            elif fault_type == "outliers":
                # Inject statistical outliers
                numeric_cols = faulty_data.select_dtypes(include=[np.number]).columns
                for col in numeric_cols[:2]:
                    outlier_indices = np.random.choice(len(faulty_data), size=20, replace=False)
                    faulty_data.loc[outlier_indices, col] = faulty_data[col].max() * 10
        
        return faulty_data
    
    def _prepare_test_data(self, dataset: Dict, iteration: int) -> str:
        """Prepare test data with fault injection"""
        # Load original data
        original_data = pd.read_csv(dataset["path"])
        
        # Inject faults if specified
        if dataset["fault_types"]:
            test_data = self.inject_faults(original_data, dataset["fault_types"])
        else:
            test_data = original_data
        
        # Save to temporary file
        temp_path = f"data/temp/test_{dataset['name']}_{iteration}.csv"
        Path(temp_path).parent.mkdir(parents=True, exist_ok=True)
        test_data.to_csv(temp_path, index=False)
        
        return temp_path
    
    def _generate_comparison_report(self, results: Dict) -> Dict:
        """Generate comparative analysis report"""
        comparison = {}
        
        # Compare key metrics across systems
        metrics = ["avg_execution_time", "success_rate", "manual_intervention_rate", "total_cost"]
        
        for metric in metrics:
            comparison[metric] = {}
            values = {}
            
            for system_name, system_results in results.items():
                values[system_name] = system_results["metrics"].get(metric, 0)
            
            # Find best performer
            if metric in ["avg_execution_time", "manual_intervention_rate", "total_cost"]:
                best_system = min(values.keys(), key=lambda k: values[k])
            else:
                best_system = max(values.keys(), key=lambda k: values[k])
            
            comparison[metric] = {
                "values": values,
                "best_performer": best_system,
                "improvement_needed": {
                    system: abs(values[best_system] - value) / max(values[best_system], 0.001)
                    for system, value in values.items()
                }
            }
        
        return comparison
    
    def _save_benchmark_results(self, results: Dict, comparison: Dict):
        """Save benchmark results to files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save detailed results
        results_file = Path(f"benchmarks/detailed_results_{timestamp}.json")
        results_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        # Save comparison report
        comparison_file = Path(f"benchmarks/comparison_report_{timestamp}.json")
        with open(comparison_file, 'w') as f:
            json.dump(comparison, f, indent=2, default=str)
        
        logger.info(f"Benchmark results saved to {results_file} and {comparison_file}")

def create_test_datasets():
    """Create test datasets with various fault scenarios"""
    
    # Create base dataset
    np.random.seed(42)
    base_data = pd.DataFrame({
        "timestamp": pd.date_range("2024-01-01", periods=1000, freq="H"),
        "user_id": np.random.randint(1000, 9999, 1000),
        "amount": np.random.exponential(100, 1000),
        "status": np.random.choice(["completed", "pending", "failed"], 1000, p=[0.8, 0.15, 0.05]),
        "category": np.random.choice(["purchase", "transfer", "refund"], 1000)
    })
    
    # Save datasets with different fault patterns
    datasets = [
        ("clean_data", base_data, []),
        ("schema_drift", base_data, ["missing_columns"]),
        ("data_quality_issues", base_data, ["null_values", "duplicate_rows"]),
        ("type_issues", base_data, ["type_mismatch"]),
        ("outlier_heavy", base_data, ["outliers"]),
        ("multi_fault", base_data, ["missing_columns", "null_values", "outliers"])
    ]
    
    for name, data, faults in datasets:
        path = f"data/test_datasets/{name}.csv"
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        data.to_csv(path, index=False)
        
        logger.info(f"Created test dataset: {path} with faults: {faults}")

if __name__ == "__main__":
    # Create test datasets
    create_test_datasets()
    
    # Initialize benchmark runner
    benchmark = BenchmarkRunner()
    
    # Add test datasets
    test_datasets = [
        ("clean_data", "data/test_datasets/clean_data.csv", []),
        ("schema_drift", "data/test_datasets/schema_drift.csv", ["missing_columns"]),
        ("data_quality", "data/test_datasets/data_quality_issues.csv", ["null_values"]),
        ("multi_fault", "data/test_datasets/multi_fault.csv", ["missing_columns", "null_values"])
    ]
    
    for name, path, faults in test_datasets:
        benchmark.add_test_dataset(name, path, faults)
    
    # Run benchmark
    results = benchmark.run_benchmark(iterations=3)
    
    print("\nBenchmark Complete!")
    print(f"Results saved with {len(results['results'])} systems compared")
    
    # Print summary
    for system, result in results["results"].items():
        metrics = result["metrics"]
        print(f"\n{system.upper()}:")
        print(f"  Success Rate: {metrics['success_rate']:.1%}")
        print(f"  Avg Execution Time: {metrics['avg_execution_time']:.2f}s")
        print(f"  Manual Interventions: {metrics['manual_intervention_rate']:.1%}")
        print(f"  Total Cost: ${metrics['total_cost']:.2f}")