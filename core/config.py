"""
Configuration Management for Self-Healing ETL Pipeline
Implements centralized configuration with environment-aware settings
"""

import os
import yaml
import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, Any, Optional
import multiprocessing

@dataclass
class SystemConfig:
    """System-wide configuration with resource management"""
    
    # Core settings
    project_root: Path = field(default_factory=lambda: Path(__file__).parent.parent)
    environment: str = "development"
    debug_mode: bool = True
    
    # Resource management
    max_workers: int = field(default_factory=lambda: min(4, multiprocessing.cpu_count() - 1))
    memory_limit_gb: float = 4.0
    batch_size: int = 1000
    chunk_size: int = 10000
    
    # ML Model settings
    model_version: str = "2.0.0"
    auto_retrain: bool = True
    retrain_threshold: float = 0.85
    model_improvement_interval: int = 3600  # seconds
    
    # Anomaly detection thresholds
    anomaly_contamination: float = 0.1
    anomaly_sensitivity: float = 0.95
    time_series_window: int = 100
    
    # Schema drift settings
    schema_drift_threshold: float = 0.3
    auto_correct_schema: bool = True
    llm_correction_enabled: bool = True
    
    # Reinforcement learning
    rl_enabled: bool = True
    rl_learning_rate: float = 0.0003
    rl_discount_factor: float = 0.99
    rl_update_frequency: int = 100
    
    # Compliance settings
    compliance_enabled: bool = True
    gdpr_masking: bool = True
    audit_logging: bool = True
    encryption_enabled: bool = True
    
    # Monitoring
    metrics_enabled: bool = True
    log_level: str = "INFO"
    performance_tracking: bool = True
    alert_threshold: float = 0.9
    
    # Paths
    data_path: Path = field(default_factory=lambda: Path("data"))
    models_path: Path = field(default_factory=lambda: Path("ml/models"))
    logs_path: Path = field(default_factory=lambda: Path("logs"))
    cache_path: Path = field(default_factory=lambda: Path("data/cache"))
    
    def __post_init__(self):
        """Create necessary directories"""
        for path in [self.data_path, self.models_path, self.logs_path, self.cache_path]:
            path.mkdir(parents=True, exist_ok=True)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            k: str(v) if isinstance(v, Path) else v 
            for k, v in self.__dict__.items()
        }
    
    def save(self, path: Optional[Path] = None):
        """Save configuration to file"""
        path = path or self.project_root / "config" / "system_config.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w') as f:
            yaml.dump(self.to_dict(), f, default_flow_style=False)
    
    @classmethod
    def load(cls, path: Optional[Path] = None) -> 'SystemConfig':
        """Load configuration from file"""
        path = path or Path("config/system_config.yaml")
        if path.exists():
            with open(path, 'r') as f:
                data = yaml.safe_load(f)
                return cls(**data)
        return cls()

# Global configuration instance
config = SystemConfig()

class ConfigManager:
    """Advanced configuration management with hot-reload capability"""
    
    def __init__(self):
        self.config = SystemConfig()
        self.watchers = []
        
    def update(self, **kwargs):
        """Update configuration dynamically"""
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        self.notify_watchers()
    
    def register_watcher(self, callback):
        """Register callback for config changes"""
        self.watchers.append(callback)
    
    def notify_watchers(self):
        """Notify all watchers of config change"""
        for watcher in self.watchers:
            watcher(self.config)
    
    def optimize_for_environment(self):
        """Auto-optimize settings based on system resources"""
        import psutil
        
        # Adjust based on available memory
        available_memory = psutil.virtual_memory().available / (1024**3)  # GB
        self.config.memory_limit_gb = min(self.config.memory_limit_gb, available_memory * 0.6)
        
        # Adjust workers based on CPU
        cpu_count = multiprocessing.cpu_count()
        self.config.max_workers = max(1, min(cpu_count - 1, 8))
        
        # Adjust batch sizes
        if available_memory < 4:
            self.config.batch_size = 500
            self.config.chunk_size = 5000
        elif available_memory > 16:
            self.config.batch_size = 5000
            self.config.chunk_size = 50000
    
    def get_model_config(self) -> Dict[str, Any]:
        """Get ML model specific configuration"""
        return {
            "version": self.config.model_version,
            "auto_retrain": self.config.auto_retrain,
            "anomaly": {
                "contamination": self.config.anomaly_contamination,
                "sensitivity": self.config.anomaly_sensitivity,
                "window": self.config.time_series_window
            },
            "schema": {
                "threshold": self.config.schema_drift_threshold,
                "auto_correct": self.config.auto_correct_schema
            },
            "rl": {
                "enabled": self.config.rl_enabled,
                "lr": self.config.rl_learning_rate,
                "gamma": self.config.rl_discount_factor
            }
        }

# Initialize global config manager
config_manager = ConfigManager()
config_manager.optimize_for_environment()