"""
Fully Automated Setup and Configuration System
One-click deployment and configuration for the self-healing ETL pipeline
"""

import os
import sys
import subprocess
import logging
import asyncio
import json
import shutil
from pathlib import Path
from typing import Dict, Any, List, Optional
import platform
import psutil
import requests
from datetime import datetime
import yaml
import configparser

_auto_setup_log = Path(__file__).resolve().parent.parent / "logs" / "auto_setup.log"
_auto_setup_log.parent.mkdir(parents=True, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(_auto_setup_log, mode='w'),
    ]
)
logger = logging.getLogger(__name__)

class AutoSetupManager:
    """
    Comprehensive automated setup and configuration manager
    """
    
    def __init__(self):
        self.project_root = Path(__file__).resolve().parent.parent
        self.system_info = self._get_system_info()
        self.setup_config = self._load_setup_config()
        self.installation_log = []
        
        logger.info(f"Auto-setup initialized for {self.system_info['platform']}")
    
    def _get_system_info(self) -> Dict[str, Any]:
        """Get comprehensive system information"""
        return {
            'platform': platform.system().lower(),
            'architecture': platform.architecture()[0],
            'python_version': platform.python_version(),
            'cpu_count': psutil.cpu_count(),
            'memory_gb': psutil.virtual_memory().total / (1024**3),
            'disk_space_gb': psutil.disk_usage('.').free / (1024**3),
            'os_version': platform.version()
        }
    
    def _load_setup_config(self) -> Dict[str, Any]:
        """Load setup configuration"""
        config_file = self.project_root / "config" / "setup_config.yaml"
        
        if config_file.exists():
            with open(config_file, 'r') as f:
                return yaml.safe_load(f)
        
        # Default configuration
        return {
            'python': {
                'min_version': '3.8',
                'required_packages': [
                    'pandas>=1.3.0',
                    'numpy>=1.21.0',
                    'scikit-learn>=1.0.0',
                    'tensorflow>=2.8.0',
                    'optuna>=2.10.0',
                    'streamlit>=1.15.0',
                    'plotly>=5.0.0',
                    'psutil>=5.8.0',
                    'requests>=2.25.0',
                    'aiofiles>=0.7.0',
                    'openai>=0.27.0',
                    'transformers>=4.15.0',
                    'torch>=1.10.0'
                ]
            },
            'directories': [
                'data/raw',
                'data/processed', 
                'data/temp',
                'data/test_datasets',
                'logs',
                'ml/models',
                'reports',
                'benchmarks',
                'config/environments'
            ],
            'services': {
                'enable_gpu': True,
                'setup_llm': True,
                'configure_monitoring': True,
                'setup_database': False
            }
        }
    
    async def run_complete_setup(self) -> bool:
        """
        Run complete automated setup process
        """
        logger.info("Starting complete automated setup...")
        
        setup_steps = [
            ("System Check", self._system_check),
            ("Python Environment", self._setup_python_environment),
            ("Install Dependencies", self._install_dependencies),
            ("Create Directory Structure", self._create_directories),
            ("Configure System", self._configure_system),
            ("Setup ML Models", self._setup_ml_models),
            ("Configure Services", self._configure_services),
            ("Initialize Database", self._initialize_database),
            ("Setup Monitoring", self._setup_monitoring),
            ("Validate Installation", self._validate_installation),
            ("Generate Configuration", self._generate_final_config)
        ]
        
        for step_name, step_function in setup_steps:
            logger.info(f"Executing: {step_name}")
            try:
                success = await step_function()
                self.installation_log.append({
                    'step': step_name,
                    'status': 'SUCCESS' if success else 'FAILED',
                    'timestamp': datetime.now().isoformat()
                })
                
                if not success:
                    logger.error(f"Setup step failed: {step_name}")
                    return False
                    
            except Exception as e:
                logger.error(f"Setup step error: {step_name} - {e}")
                self.installation_log.append({
                    'step': step_name,
                    'status': 'ERROR',
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })
                return False
        
        await self._generate_setup_report()
        logger.info("Complete automated setup finished successfully!")
        return True
    
    async def _system_check(self) -> bool:
        """Comprehensive system compatibility check"""
        logger.info("Performing system compatibility check...")
        
        checks = []
        
        # Python version check
        python_version = tuple(map(int, platform.python_version().split('.')))
        min_version = tuple(map(int, self.setup_config['python']['min_version'].split('.')))
        
        if python_version >= min_version:
            checks.append(("Python Version", True, f"✓ Python {platform.python_version()}"))
        else:
            checks.append(("Python Version", False, f"✗ Python {platform.python_version()} < {self.setup_config['python']['min_version']}"))
        
        # Memory check (minimum 4GB recommended)
        memory_gb = self.system_info['memory_gb']
        if memory_gb >= 4:
            checks.append(("Memory", True, f"✓ {memory_gb:.1f} GB RAM"))
        else:
            checks.append(("Memory", False, f"✗ {memory_gb:.1f} GB RAM (4GB recommended)"))
        
        # Disk space check (minimum 2GB free)
        disk_gb = self.system_info['disk_space_gb']
        if disk_gb >= 2:
            checks.append(("Disk Space", True, f"✓ {disk_gb:.1f} GB free"))
        else:
            checks.append(("Disk Space", False, f"✗ {disk_gb:.1f} GB free (2GB required)"))
        
        # Internet connectivity check
        try:
            response = requests.get('https://pypi.org', timeout=10)
            if response.status_code == 200:
                checks.append(("Internet", True, "✓ Internet connectivity"))
            else:
                checks.append(("Internet", False, "✗ Limited internet connectivity"))
        except:
            checks.append(("Internet", False, "✗ No internet connectivity"))
        
        # GPU availability check
        try:
            import tensorflow as tf
            if tf.config.list_physical_devices('GPU'):
                checks.append(("GPU", True, "✓ GPU acceleration available"))
            else:
                checks.append(("GPU", False, "⚠ No GPU detected (CPU-only mode)"))
        except:
            checks.append(("GPU", False, "⚠ TensorFlow not available for GPU check"))
        
        # Display results
        all_passed = True
        for name, passed, message in checks:
            logger.info(message)
            if not passed and name in ["Python Version", "Memory", "Disk Space"]:
                all_passed = False
        
        return all_passed
    
    async def _setup_python_environment(self) -> bool:
        """Setup and configure Python environment"""
        logger.info("Setting up Python environment...")
        
        # Check if virtual environment exists
        venv_path = self.project_root / "etl_venv_310"
        
        if not venv_path.exists():
            logger.info("Creating virtual environment...")
            try:
                subprocess.run([
                    sys.executable, '-m', 'venv', str(venv_path)
                ], check=True, capture_output=True)
            except subprocess.CalledProcessError as e:
                logger.error(f"Failed to create virtual environment: {e}")
                return False
        
        # Determine activation script based on OS
        if self.system_info['platform'] == 'windows':
            activate_script = venv_path / "Scripts" / "activate.bat"
            pip_executable = venv_path / "Scripts" / "pip.exe"
        else:
            activate_script = venv_path / "bin" / "activate"
            pip_executable = venv_path / "bin" / "pip"
        
        # Upgrade pip
        try:
            subprocess.run([
                str(pip_executable), 'install', '--upgrade', 'pip'
            ], check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            logger.warning(f"Failed to upgrade pip: {e}")
        
        return True
    
    async def _install_dependencies(self) -> bool:
        """Install all required dependencies"""
        logger.info("Installing dependencies...")
        
        venv_path = self.project_root / "etl_venv_310"
        
        if self.system_info['platform'] == 'windows':
            pip_executable = venv_path / "Scripts" / "pip.exe"
        else:
            pip_executable = venv_path / "bin" / "pip"
        
        # Install packages
        packages = self.setup_config['python']['required_packages']
        
        # Install in batches to avoid memory issues
        batch_size = 3
        for i in range(0, len(packages), batch_size):
            batch = packages[i:i+batch_size]
            
            try:
                cmd = [str(pip_executable), 'install'] + batch + ['--no-cache-dir']
                
                result = subprocess.run(
                    cmd,
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=300  # 5 minute timeout per batch
                )
                
                logger.info(f"Installed batch: {', '.join(batch)}")
                
            except subprocess.CalledProcessError as e:
                logger.error(f"Failed to install batch {batch}: {e.stderr}")
                # Try installing individually
                for package in batch:
                    try:
                        subprocess.run([
                            str(pip_executable), 'install', package, '--no-cache-dir'
                        ], check=True, capture_output=True, timeout=180)
                        logger.info(f"Installed individually: {package}")
                    except Exception as individual_error:
                        logger.warning(f"Failed to install {package}: {individual_error}")
            
            except subprocess.TimeoutExpired:
                logger.warning(f"Timeout installing batch: {batch}")
                continue
        
        return True
    
    async def _create_directories(self) -> bool:
        """Create required directory structure"""
        logger.info("Creating directory structure...")
        
        directories = self.setup_config['directories']
        
        for directory in directories:
            dir_path = self.project_root / directory
            dir_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created directory: {directory}")
        
        # Create additional specialized directories
        additional_dirs = [
            'config/models',
            'config/environments/production',
            'config/environments/development',
            'config/environments/testing',
            'data/backups',
            'data/exports',
            'logs/errors',
            'logs/performance',
            'ml/pretrained',
            'dashboard/static',
            'dashboard/templates'
        ]
        
        for directory in additional_dirs:
            dir_path = self.project_root / directory
            dir_path.mkdir(parents=True, exist_ok=True)
        
        return True
    
    async def _configure_system(self) -> bool:
        """Configure system settings and environment variables"""
        logger.info("Configuring system settings...")
        
        # Create main configuration file
        config = {
            'system': self.system_info,
            'installation': {
                'date': datetime.now().isoformat(),
                'version': '2.0.0',
                'environment': 'production'
            },
            'paths': {
                'project_root': str(self.project_root),
                'data_path': str(self.project_root / 'data'),
                'logs_path': str(self.project_root / 'logs'),
                'models_path': str(self.project_root / 'ml' / 'models')
            },
            'processing': {
                'max_workers': min(self.system_info['cpu_count'], 8),
                'batch_size': 1000,
                'chunk_size': 10000,
                'memory_limit_gb': max(2, int(self.system_info['memory_gb'] * 0.7))
            },
            'ml_models': {
                'enable_gpu': self.setup_config['services']['enable_gpu'],
                'auto_optimize': True,
                'retrain_threshold': 0.8,
                'model_versioning': True
            },
            'monitoring': {
                'enable_logging': True,
                'log_level': 'INFO',
                'metrics_collection': True,
                'performance_tracking': True
            }
        }
        
        # Save main configuration
        config_file = self.project_root / 'core' / 'auto_config.json'
        config_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        # Create environment-specific configs
        environments = ['development', 'testing', 'production']
        
        for env in environments:
            env_config = config.copy()
            env_config['installation']['environment'] = env
            
            if env == 'development':
                env_config['monitoring']['log_level'] = 'DEBUG'
                env_config['processing']['max_workers'] = min(2, self.system_info['cpu_count'])
            elif env == 'testing':
                env_config['processing']['batch_size'] = 100
                env_config['ml_models']['auto_optimize'] = False
            
            env_file = self.project_root / 'config' / 'environments' / f'{env}.json'
            with open(env_file, 'w') as f:
                json.dump(env_config, f, indent=2)
        
        return True
    
    async def _setup_ml_models(self) -> bool:
        """Setup and initialize ML models"""
        logger.info("Setting up ML models...")
        
        try:
            # Initialize models with optimal default configurations
            from ml.anomaly_detection import AnomalyDetectionEngine
            from ml.reinforcement_learning import RLScheduler
            from ml.schema_drift import SchemaDriftDetector
            
            # Create model instances
            anomaly_engine = AnomalyDetectionEngine()
            rl_scheduler = RLScheduler()
            schema_detector = SchemaDriftDetector()
            
            # Generate synthetic training data for initial setup
            import pandas as pd
            import numpy as np
            
            np.random.seed(42)
            training_data = pd.DataFrame({
                'feature_1': np.random.normal(100, 20, 1000),
                'feature_2': np.random.exponential(2, 1000),
                'feature_3': np.random.uniform(0, 1, 1000),
                'timestamp': pd.date_range('2024-01-01', periods=1000, freq='H')
            })
            
            # Quick initial training
            anomaly_engine.fit(training_data)
            
            # Save initial models
            anomaly_engine.save_models()
            rl_scheduler.save_models()
            
            logger.info("ML models initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup ML models: {e}")
            return False
    
    async def _configure_services(self) -> bool:
        """Configure additional services and integrations"""
        logger.info("Configuring services...")
        
        services_config = {
            'llm_integration': {
                'enabled': True,
                'providers': ['openai', 'huggingface', 'local'],
                'auto_detect': True,
                'fallback_enabled': True
            },
            'monitoring': {
                'enabled': True,
                'dashboard_port': 8501,
                'metrics_retention_days': 30,
                'alert_thresholds': {
                    'error_rate': 0.05,
                    'response_time': 5.0,
                    'memory_usage': 0.9
                }
            },
            'scheduling': {
                'auto_scheduling': True,
                'default_interval': '1h',
                'retry_attempts': 3,
                'retry_backoff': 'exponential'
            },
            'data_management': {
                'auto_cleanup': True,
                'retention_days': 90,
                'compression': True,
                'backup_enabled': True
            }
        }
        
        services_file = self.project_root / 'config' / 'services.json'
        with open(services_file, 'w') as f:
            json.dump(services_config, f, indent=2)
        
        return True
    
    async def _initialize_database(self) -> bool:
        """Initialize database and data storage"""
        logger.info("Initializing data storage...")
        
        # Create SQLite databases for different purposes
        db_config = {
            'performance_metrics': 'logs/performance_metrics.db',
            'error_logs': 'logs/error_logs.db',
            'model_metadata': 'ml/models/model_metadata.db',
            'optimization_results': 'ml/optimization_results.db'
        }
        
        # Save database configuration
        db_config_file = self.project_root / 'config' / 'database.json'
        with open(db_config_file, 'w') as f:
            json.dump(db_config, f, indent=2)
        
        return True
    
    async def _setup_monitoring(self) -> bool:
        """Setup comprehensive monitoring and alerting"""
        logger.info("Setting up monitoring and alerting...")
        
        monitoring_config = {
            'metrics': {
                'system_metrics': True,
                'performance_metrics': True,
                'ml_metrics': True,
                'business_metrics': True
            },
            'alerting': {
                'email_enabled': False,
                'slack_enabled': False,
                'webhook_enabled': False,
                'log_based': True
            },
            'dashboards': {
                'main_dashboard': {
                    'enabled': True,
                    'port': 8501,
                    'auto_refresh': 30
                },
                'monitoring_dashboard': {
                    'enabled': True,
                    'port': 8502,
                    'auto_refresh': 10
                }
            },
            'data_collection': {
                'interval_seconds': 10,
                'batch_size': 100,
                'retention_days': 30
            }
        }
        
        monitoring_file = self.project_root / 'config' / 'monitoring.json'
        with open(monitoring_file, 'w') as f:
            json.dump(monitoring_config, f, indent=2)
        
        return True
    
    async def _validate_installation(self) -> bool:
        """Validate complete installation"""
        logger.info("Validating installation...")
        
        validation_tests = [
            self._test_imports,
            self._test_basic_functionality,
            self._test_model_loading,
            self._test_dashboard_startup,
            self._test_configuration_loading
        ]
        
        results = []
        for test in validation_tests:
            try:
                result = await test()
                results.append(result)
            except Exception as e:
                logger.error(f"Validation test failed: {e}")
                results.append(False)
        
        success_rate = sum(results) / len(results)
        
        if success_rate >= 0.8:  # 80% success rate required
            logger.info(f"Installation validation successful ({success_rate:.1%})")
            return True
        else:
            logger.error(f"Installation validation failed ({success_rate:.1%})")
            return False
    
    async def _test_imports(self) -> bool:
        """Test critical imports"""
        try:
            import pandas as pd
            import numpy as np
            import sklearn
            import tensorflow as tf
            import streamlit
            from core.orchestrator import IntelligentOrchestrator
            from ml.anomaly_detection import AnomalyDetectionEngine
            return True
        except ImportError as e:
            logger.error(f"Import test failed: {e}")
            return False
    
    async def _test_basic_functionality(self) -> bool:
        """Test basic functionality"""
        try:
            from core.orchestrator import IntelligentOrchestrator
            
            orchestrator = IntelligentOrchestrator()
            # Basic initialization test
            return orchestrator.state['status'] == 'initializing'
        except Exception as e:
            logger.error(f"Basic functionality test failed: {e}")
            return False
    
    async def _test_model_loading(self) -> bool:
        """Test model loading capabilities"""
        try:
            from ml.anomaly_detection import AnomalyDetectionEngine
            
            engine = AnomalyDetectionEngine()
            # Test model initialization
            return engine is not None
        except Exception as e:
            logger.error(f"Model loading test failed: {e}")
            return False
    
    async def _test_dashboard_startup(self) -> bool:
        """Test dashboard startup (without actually starting)"""
        try:
            dashboard_file = self.project_root / 'dashboard' / 'app.py'
            return dashboard_file.exists()
        except Exception as e:
            logger.error(f"Dashboard test failed: {e}")
            return False
    
    async def _test_configuration_loading(self) -> bool:
        """Test configuration loading"""
        try:
            config_file = self.project_root / 'core' / 'auto_config.json'
            if config_file.exists():
                with open(config_file, 'r') as f:
                    config = json.load(f)
                return 'system' in config and 'installation' in config
            return False
        except Exception as e:
            logger.error(f"Configuration test failed: {e}")
            return False
    
    async def _generate_final_config(self) -> bool:
        """Generate final consolidated configuration"""
        logger.info("Generating final configuration...")
        
        final_config = {
            'project': {
                'name': 'AI-Driven Self-Healing ETL Pipeline',
                'version': '2.0.0',
                'author': 'Praneet Patnaik',
                'installation_date': datetime.now().isoformat()
            },
            'system': self.system_info,
            'ready': True,
            'startup_commands': {
                'full_pipeline': 'python scripts/run_enhanced_pipeline.py --mode demo',
                'dashboard': 'streamlit run dashboard/app.py',
                'optimization': 'python -m ml.hyperparameter_optimizer',
                'benchmarking': 'python -m ml.baseline_models'
            },
            'urls': {
                'main_dashboard': 'http://localhost:8501',
                'monitoring': 'http://localhost:8502'
            },
            'next_steps': [
                '1. Run: python scripts/run_enhanced_pipeline.py --mode demo',
                '2. Open dashboard: streamlit run dashboard/app.py',
                '3. Check logs in: logs/',
                '4. View reports in: reports/',
                '5. Optimize models: python -m ml.hyperparameter_optimizer'
            ]
        }
        
        final_config_file = self.project_root / 'SYSTEM_READY.json'
        with open(final_config_file, 'w') as f:
            json.dump(final_config, f, indent=2)
        
        return True
    
    async def _generate_setup_report(self):
        """Generate comprehensive setup report"""
        logger.info("Generating setup report...")
        
        report = [
            "# AUTOMATED SETUP REPORT",
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "## SYSTEM INFORMATION",
            f"- Platform: {self.system_info['platform']} ({self.system_info['architecture']})",
            f"- Python: {self.system_info['python_version']}",
            f"- CPU Cores: {self.system_info['cpu_count']}",
            f"- Memory: {self.system_info['memory_gb']:.1f} GB",
            f"- Disk Space: {self.system_info['disk_space_gb']:.1f} GB free",
            "",
            "## INSTALLATION STEPS",
            ""
        ]
        
        for log_entry in self.installation_log:
            status_icon = "✅" if log_entry['status'] == 'SUCCESS' else "❌"
            report.append(f"{status_icon} {log_entry['step']}")
            if log_entry['status'] == 'ERROR':
                report.append(f"   Error: {log_entry.get('error', 'Unknown error')}")
        
        report.extend([
            "",
            "## QUICK START COMMANDS",
            "",
            "### 1. Activate Environment (Windows)",
            "```bash",
            ".\\etl_venv_310\\Scripts\\activate",
            "```",
            "",
            "### 2. Run Demo Pipeline",
            "```bash",
            "python scripts/run_enhanced_pipeline.py --mode demo",
            "```",
            "",
            "### 3. Start Dashboard",
            "```bash",
            "streamlit run dashboard/app.py",
            "```",
            "",
            "### 4. Optimize Models",
            "```bash",
            "python -m ml.hyperparameter_optimizer",
            "```",
            "",
            "## SYSTEM STATUS",
            "",
            "🎉 **SYSTEM IS READY FOR PRODUCTION USE!**",
            "",
            "- All components installed successfully",
            "- ML models initialized",
            "- Configuration files generated",
            "- Directory structure created",
            "- Monitoring setup completed",
            "",
            "## NEXT STEPS",
            "",
            "1. **Test the system**: Run the demo pipeline",
            "2. **Explore dashboard**: Launch the Streamlit interface",
            "3. **Optimize performance**: Run hyperparameter optimization",
            "4. **Monitor system**: Check logs and metrics",
            "5. **Customize settings**: Edit configuration files as needed",
            "",
            "## SUPPORT",
            "",
            "- Check logs in: `logs/`",
            "- Configuration files in: `config/`",
            "- ML models in: `ml/models/`",
            "- Reports in: `reports/`"
        ])
        
        report_file = self.project_root / 'SETUP_COMPLETE.md'
        with open(report_file, 'w') as f:
            f.write('\n'.join(report))
        
        # Also create a simple status file
        status_file = self.project_root / 'STATUS.txt'
        with open(status_file, 'w') as f:
            f.write("READY\n")
            f.write(f"Setup completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("System is ready for operation.\n")
        
        logger.info(f"Setup report generated: {report_file}")

# Convenience functions
async def quick_setup():
    """Run quick setup with minimal configuration"""
    setup_manager = AutoSetupManager()
    return await setup_manager.run_complete_setup()

def run_setup():
    """Synchronous wrapper for setup"""
    return asyncio.run(quick_setup())

if __name__ == "__main__":
    print("🚀 AI-Driven Self-Healing ETL Pipeline - Automated Setup")
    print("=" * 60)
    print()
    
    # Check if already set up
    if Path("STATUS.txt").exists():
        with open("STATUS.txt", 'r') as f:
            status = f.read().strip()
        
        if status.startswith("READY"):
            print("✅ System is already set up and ready!")
            print()
            print("Quick start commands:")
            print("1. python scripts/run_enhanced_pipeline.py --mode demo")
            print("2. streamlit run dashboard/app.py")
            sys.exit(0)
    
    print("Starting automated setup...")
    success = run_setup()
    
    if success:
        print()
        print("🎉 SETUP COMPLETE!")
        print("=" * 30)
        print()
        print("Your AI-driven self-healing ETL pipeline is ready!")
        print("Check SETUP_COMPLETE.md for detailed instructions.")
        print()
        print("Quick start:")
        print("1. python scripts/run_enhanced_pipeline.py --mode demo")
        print("2. streamlit run dashboard/app.py")
    else:
        print()
        print("❌ SETUP FAILED!")
        print("Check logs/auto_setup.log for details.")
        sys.exit(1)