#!/usr/bin/env python
"""
Self-Healing ETL Project Initialization Script
Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import os
import sys
import subprocess
import json
import yaml
from pathlib import Path
from datetime import datetime

class ETLProjectInitializer:
    def __init__(self):
        # This file lives in scripts/; repository root is one level up.
        self.project_root = Path(__file__).resolve().parent.parent
        self.logs_dir = self.project_root / "logs"
        self.models_dir = self.project_root / "ml" / "models"
        self.data_dir = self.project_root / "data"
        self.config_dir = self.project_root / "config"
        
    def print_banner(self):
        """Display project banner"""
        banner = """
        ================================================================
                 Self-Healing ETL Pipeline Initialization             
                      AI-Powered Data Processing System               
                            Version 1.0.0                              
        ================================================================
        """
        print(banner)
        
    def check_python_version(self):
        """Verify Python version compatibility"""
        print("\n[1/8] Checking Python version...")
        version = sys.version_info
        if version.major == 3 and version.minor == 10:
            print(f"  [OK] Python {version.major}.{version.minor}.{version.micro} detected")
            return True
        else:
            print(f"  [ERROR] Python 3.10 required, found {version.major}.{version.minor}")
            return False
            
    def setup_virtual_environment(self):
        """Setup or verify virtual environment"""
        print("\n[2/8] Setting up virtual environment...")
        venv_path = self.project_root / "etl_venv_310"
        
        if venv_path.exists():
            print(f"  [OK] Virtual environment already exists at {venv_path}")
        else:
            print(f"  --> Creating new virtual environment...")
            subprocess.run([sys.executable, "-m", "venv", str(venv_path)], check=True)
            print(f"  [OK] Virtual environment created")
            
        # Provide activation instructions
        if os.name == 'nt':  # Windows
            activate_cmd = f"{venv_path}\\Scripts\\activate"
        else:  # Unix/MacOS
            activate_cmd = f"source {venv_path}/bin/activate"
            
        print(f"  [INFO] To activate: {activate_cmd}")
        return venv_path
        
    def create_directories(self):
        """Create necessary project directories"""
        print("\n[3/8] Creating project directories...")
        
        directories = [
            self.logs_dir,
            self.logs_dir / "pipeline",
            self.logs_dir / "errors",
            self.logs_dir / "metrics",
            self.models_dir,
            self.data_dir / "temp",
            self.data_dir / "cache",
            self.project_root / "exports",
            self.project_root / "backups",
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            print(f"  [OK] {directory.relative_to(self.project_root)}")
            
    def initialize_config(self):
        """Initialize configuration files"""
        print("\n[4/8] Initializing configuration...")
        
        # Create main config if not exists
        main_config_path = self.config_dir / "settings.yaml"
        if not main_config_path.exists():
            config = {
                "project": {
                    "name": "Self-Healing ETL Pipeline",
                    "version": "1.0.0",
                    "environment": "development",
                    "created": datetime.now().isoformat()
                },
                "pipeline": {
                    "batch_size": 1000,
                    "max_retries": 3,
                    "timeout_seconds": 300,
                    "enable_self_healing": True
                },
                "monitoring": {
                    "enable_metrics": True,
                    "log_level": "INFO",
                    "alert_threshold": 0.85
                },
                "ml": {
                    "anomaly_detection": True,
                    "schema_drift_detection": True,
                    "auto_recovery": True
                }
            }
            
            with open(main_config_path, 'w') as f:
                yaml.dump(config, f, default_flow_style=False)
            print(f"  [OK] Created settings.yaml")
        else:
            print(f"  [OK] settings.yaml already exists")
            
    def setup_database(self):
        """Initialize database connections"""
        print("\n[5/8] Setting up database...")
        
        # Create SQLite database for MLflow if not exists
        mlflow_db = self.project_root / "mlflow.db"
        if mlflow_db.exists():
            print(f"  [OK] MLflow database exists")
        else:
            print(f"  --> Creating MLflow database...")
            # Database will be created when MLflow is first run
            print(f"  [OK] MLflow database prepared")
            
    def initialize_models(self):
        """Check and initialize ML models"""
        print("\n[6/8] Checking ML models...")
        
        model_files = [
            "schema_drift_detector.pkl",
            "tabular_isolation_forest.pkl",
            "lstm_autoencoder.h5"
        ]
        
        for model_file in model_files:
            model_path = self.models_dir / model_file
            if model_path.exists():
                print(f"  [OK] {model_file} found")
            else:
                print(f"  [WARNING] {model_file} not found - will be created during training")
                
    def setup_monitoring(self):
        """Setup monitoring and alerting"""
        print("\n[7/8] Setting up monitoring...")
        
        # Create Prometheus config if not exists
        prometheus_config = self.project_root / "infrastructure" / "prometheus.yml"
        if not prometheus_config.exists():
            config = {
                "global": {
                    "scrape_interval": "15s",
                    "evaluation_interval": "15s"
                },
                "scrape_configs": [
                    {
                        "job_name": "etl_pipeline",
                        "static_configs": [
                            {"targets": ["localhost:8000"]}
                        ]
                    }
                ]
            }
            
            prometheus_config.parent.mkdir(parents=True, exist_ok=True)
            with open(prometheus_config, 'w') as f:
                yaml.dump(config, f, default_flow_style=False)
            print(f"  [OK] Created Prometheus config")
        else:
            print(f"  [OK] Prometheus config exists")
            
    def create_startup_script(self):
        """Create startup script for the pipeline (only if missing)."""
        print("\n[8/8] Creating startup script...")
        
        startup_script = self.project_root / "scripts" / "start_pipeline.py"
        if startup_script.exists():
            print(f"  [OK] start_pipeline.py already exists at scripts/start_pipeline.py")
            return

        content = '''#!/usr/bin/env python
"""Quick start script for Self-Healing ETL Pipeline"""

import sys
import argparse
from pathlib import Path

# Add project root to path (this file lives in scripts/)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline.orchestrator import PipelineOrchestrator
from dashboard.app import launch_dashboard

def main():
    parser = argparse.ArgumentParser(description="Self-Healing ETL Pipeline")
    parser.add_argument("--mode", choices=["pipeline", "dashboard", "both"], 
                       default="pipeline", help="Run mode")
    parser.add_argument("--config", type=str, 
                       default="config/settings.yaml", help="Config file path")
    
    args = parser.parse_args()
    
    if args.mode in ["pipeline", "both"]:
        print("Starting ETL Pipeline...")
        orchestrator = PipelineOrchestrator(config_path=args.config)
        orchestrator.run()
        
    if args.mode in ["dashboard", "both"]:
        print("Launching Dashboard...")
        launch_dashboard()

if __name__ == "__main__":
    main()
'''
        
        with open(startup_script, 'w') as f:
            f.write(content)
            
        print(f"  [OK] Created scripts/start_pipeline.py")
        
    def display_next_steps(self):
        """Display next steps for the user"""
        print("\n" + "="*60)
        print("INITIALIZATION COMPLETE!")
        print("="*60)
        
        print("\n[NEXT STEPS] Next Steps:")
        print("\n1. Activate the virtual environment:")
        if os.name == 'nt':
            print("   > .\\etl_venv_310\\Scripts\\activate")
        else:
            print("   $ source etl_venv_310/bin/activate")
            
        print("\n2. Install core dependencies:")
        print("   > pip install numpy pandas scikit-learn fastapi uvicorn streamlit")
        
        print("\n3. Run the demo:")
        print("   > python scripts/demo.py")
        
        print("\n4. Start the pipeline:")
        print("   > python scripts/start_pipeline.py --mode pipeline")
        
        print("\n5. Launch the dashboard:")
        print("   > python scripts/start_pipeline.py --mode dashboard")
        
        print("\n[DOCUMENTATION] Documentation:")
        print("   - README.md: Project overview")
        print("   - GETTING_STARTED.md: Quick start guide")
        print("   - docs/: Detailed documentation")
        
        print("\n[TIPS] Tips:")
        print("   - Check logs/ directory for execution logs")
        print("   - Models are stored in ml/models/")
        print("   - Configure settings in config/settings.yaml")
        print("\n")
        
    def run(self):
        """Execute initialization process"""
        self.print_banner()
        
        if not self.check_python_version():
            print("\n[ERROR] Python 3.10 is required. Please install Python 3.10")
            return False
            
        self.setup_virtual_environment()
        self.create_directories()
        self.initialize_config()
        self.setup_database()
        self.initialize_models()
        self.setup_monitoring()
        self.create_startup_script()
        self.display_next_steps()
        
        return True

if __name__ == "__main__":
    initializer = ETLProjectInitializer()
    success = initializer.run()
    sys.exit(0 if success else 1)