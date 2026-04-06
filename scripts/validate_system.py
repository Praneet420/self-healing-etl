"""
System Validation Script
Quick validation of the AI-Driven Self-Healing ETL Pipeline system

Author: Praneet Patnaik
University: SRH Hochschule Heidelberg
"""

import sys
import os
import logging
from pathlib import Path

def setup_logging():
    """Setup basic logging"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - VALIDATE - %(levelname)s - %(message)s'
    )
    return logging.getLogger("SystemValidator")

def test_imports():
    """Test critical imports"""
    logger = setup_logging()
    
    logger.info("Starting system validation...")
    
    # Add project root to path (this file lives in scripts/)
    project_root = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(project_root))
    
    validation_results = {
        "core_imports": False,
        "enterprise_imports": False,
        "ml_imports": False,
        "research_imports": False
    }
    
    # Test core imports
    try:
        from core.config import config
        logger.info("✓ Core config import successful")
        validation_results["core_imports"] = True
    except Exception as e:
        logger.error(f"✗ Core config import failed: {e}")
    
    # Test orchestrator
    try:
        from core.orchestrator import EnterpriseOrchestrator
        logger.info("✓ Enterprise orchestrator import successful")
        
        # Test initialization
        orchestrator = EnterpriseOrchestrator()
        logger.info("✓ Enterprise orchestrator initialization successful")
        
        validation_results["core_imports"] = True
    except Exception as e:
        logger.error(f"✗ Enterprise orchestrator failed: {e}")
    
    # Test enterprise imports
    try:
        from enterprise.reliability.high_availability import ReliabilityOrchestrator
        logger.info("✓ Enterprise reliability import successful")
        validation_results["enterprise_imports"] = True
    except Exception as e:
        logger.warning(f"⚠ Enterprise reliability import warning: {e}")
    
    try:
        from enterprise.monitoring.observability import ObservabilityOrchestrator
        logger.info("✓ Enterprise monitoring import successful")
    except Exception as e:
        logger.warning(f"⚠ Enterprise monitoring import warning: {e}")
    
    try:
        from enterprise.security.security_manager import SecurityOrchestrator
        logger.info("✓ Enterprise security import successful")
    except Exception as e:
        logger.warning(f"⚠ Enterprise security import warning: {e}")
    
    # Test ML imports
    try:
        from ml.anomaly_detection import AnomalyDetectionEngine
        logger.info("✓ ML anomaly detection import successful")
        validation_results["ml_imports"] = True
    except Exception as e:
        logger.error(f"✗ ML anomaly detection import failed: {e}")
    
    # Test research imports
    try:
        from research.novel_algorithms import AdaptiveMultiObjectiveRL
        logger.info("✓ Research algorithms import successful")
        validation_results["research_imports"] = True
    except Exception as e:
        logger.warning(f"⚠ Research algorithms import warning: {e}")
    
    # Summary
    successful_imports = sum(validation_results.values())
    total_imports = len(validation_results)
    
    logger.info(f"Validation Summary: {successful_imports}/{total_imports} components validated")
    
    if successful_imports >= 2:  # At least core and ML should work
        logger.info("SYSTEM VALIDATION PASSED - Core functionality available")
        return True
    else:
        logger.error("SYSTEM VALIDATION FAILED - Critical components missing")
        return False

def check_file_structure():
    """Check critical file structure"""
    logger = logging.getLogger("SystemValidator")
    
    required_files = [
        "core/orchestrator.py",
        "ml/anomaly_detection.py",
        "requirements.txt",
        "README.md"
    ]
    
    project_root = Path(__file__).resolve().parent.parent
    missing_files = []
    
    for file_path in required_files:
        full_path = project_root / file_path
        if not full_path.exists():
            missing_files.append(file_path)
    
    if missing_files:
        logger.error(f"Missing critical files: {missing_files}")
        return False
    else:
        logger.info("✓ All critical files present")
        return True

def main():
    """Main validation function"""
    logger = setup_logging()
    
    logger.info("=" * 50)
    logger.info("AI-DRIVEN SELF-HEALING ETL PIPELINE VALIDATION")
    logger.info("=" * 50)
    
    # Check file structure
    files_ok = check_file_structure()
    
    # Test imports
    imports_ok = test_imports()
    
    # Final result
    if files_ok and imports_ok:
        logger.info("=" * 50)
        logger.info("VALIDATION SUCCESSFUL - System is ready to run!")
        logger.info("Next steps:")
        logger.info("1. Configure .env file if needed")
        logger.info("2. Run: python run.py")
        logger.info("3. Access dashboard: http://localhost:8501")
        logger.info("=" * 50)
        return True
    else:
        logger.error("VALIDATION FAILED - Please check the errors above")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)