# Getting Started Guide

This guide will help you get up and running with the AI-Driven Self-Healing ETL Pipeline System in minutes.

## Prerequisites

### System Requirements

- **Operating System**: Windows 10/11, macOS 10.15+, or Linux (Ubuntu 18.04+)
- **Python**: Version 3.10 or higher
- **Memory**: Minimum 8GB RAM (16GB recommended for production)
- **Storage**: Minimum 10GB free disk space
- **Network**: Internet connection for downloading dependencies

### Reproducibility (thesis-oriented)

The thesis experiments target **Python 3.10** on a controlled testbed (see the dissertation for hardware and isolation details). To capture a reproducible snapshot of **this** checkout:

```bash
python --version
# Expect 3.10.x

git rev-parse HEAD
# Record the full hash for your lab notes.

pip install -r requirements.txt
pip freeze > evaluation/artifacts/pip_freeze_snapshot.txt
```

Keep `pip_freeze_snapshot.txt` local or add it to `.gitignore` if it contains machine-specific paths. A minimal pin list already lives in `requirements.txt`; the freeze file is an exact environment capture.

### Optional Dependencies

- **Docker**: For containerized deployment
- **Redis**: For distributed caching (can use Docker)
- **PostgreSQL**: For MLflow backend (can use Docker)

## Installation Steps

### Step 1: Environment Setup

1. **Verify Python Version**
   ```bash
   python --version  # Should show 3.10 or higher
   ```

2. **Clone the Repository**
   ```bash
   git clone https://github.com/Praneet420/self-healing-etl.git
   cd self-healing-etl
   ```

3. **Create Virtual Environment**
   ```bash
   # On Windows
   python -m venv etl_env
   etl_env\Scripts\activate

   # On macOS/Linux
   python -m venv etl_env
   source etl_env/bin/activate
   ```

### Step 2: Install Dependencies

```bash
# Upgrade pip first
pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt

# Verify installation
python -c "import pandas, numpy, sklearn; print('Core dependencies installed successfully')"
```

### Step 3: Configuration

1. **Create Environment File**
   ```bash
   cp .env.example .env  # Copy example environment file
   ```

2. **Edit Configuration** (optional for basic setup)
   ```bash
   # Edit .env file with your preferences
   notepad .env  # Windows
   nano .env     # macOS/Linux
   ```

### Step 4: Initialize System

```bash
# Initialize project with default settings
python scripts/initialize_project.py

# This will:
# - Create necessary directories
# - Initialize database schemas
# - Download required ML models
# - Set up logging configuration
```

### Step 5: Start the System

```bash
# Start the complete system
python run.py

# Or start individual components
python scripts/dashboard_streamlit.py  # Dashboard only
python serving/api_gateway.py  # API only
```

## Verification

### Check System Status

1. **Dashboard Access**
   - Open browser to http://localhost:8501
   - Should see the main dashboard

2. **API Status**
   - Visit http://localhost:8080/health
   - Should return `{"status": "healthy"}`

3. **Metrics Dashboard**
   - Visit http://localhost:8000
   - Should see Prometheus metrics

### Run Sample Pipeline

```bash
# Execute sample pipeline
python scripts/demo.py

# This will:
# - Process sample data
# - Demonstrate AI features
# - Generate sample reports
```

## Quick Configuration

### Basic Settings (`config/settings.yaml`)

```yaml
system:
  environment: "development"  # Change to "production" for prod
  log_level: "INFO"
  debug_mode: true

data_sources:
  default_format: "csv"
  batch_size: 1000
  
ai_features:
  schema_evolution: true
  anomaly_detection: true
  auto_healing: true
```

### Environment Variables (`.env`)

```bash
# Minimal configuration for getting started
LOG_LEVEL=INFO
ENVIRONMENT=development

# Optional: Add API keys for enhanced features
# OPENAI_API_KEY=your_key_here
# SLACK_WEBHOOK_URL=your_webhook_here
```

## Common Use Cases

### 1. Data Processing Pipeline

```python
from core.orchestrator import SelfHealingOrchestrator
from data.ingestion.kafka_pipeline import KafkaPipeline

# Initialize orchestrator
orchestrator = SelfHealingOrchestrator()

# Create simple pipeline
pipeline = orchestrator.create_pipeline(
    name="sample_processing",
    source_config={
        "type": "csv",
        "path": "data/raw/sample_data.csv"
    },
    destination_config={
        "type": "csv",
        "path": "data/processed/output.csv"
    }
)

# Run pipeline
result = orchestrator.run_pipeline("sample_processing")
print(f"Pipeline completed: {result}")
```

### 2. Real-time Monitoring

```python
from enterprise.monitoring.observability import observability

# Access monitoring data
dashboard_data = observability.get_observability_dashboard_data()
print(f"System health: {dashboard_data['system_metrics']}")

# Check active alerts
alerts = observability.alert_manager.get_alert_summary()
print(f"Active alerts: {alerts['active_alerts']}")
```

### 3. AI-Powered Features

```python
from ml.advanced_llm_schema import AdvancedLLMSchemaEngine
from ml.anomaly_detection import AnomalyDetector

# Schema evolution
schema_engine = AdvancedLLMSchemaEngine()
await schema_engine.initialize()

# Anomaly detection
detector = AnomalyDetector()
anomalies = detector.detect(your_data)
```

## Troubleshooting

### Common Issues

**Issue**: `ModuleNotFoundError` when running
**Solution**: Ensure virtual environment is activated and all dependencies installed

**Issue**: Dashboard not loading
**Solution**: Check if port 8501 is available, or change port in config

**Issue**: Memory errors during processing
**Solution**: Reduce batch size in configuration

**Issue**: Permission errors
**Solution**: Ensure proper file permissions and run with appropriate privileges

### Getting Help

1. **Check Logs**: Look in `logs/` directory for error details
2. **System Status**: Visit `/health` endpoint for system diagnostics
3. **Documentation**: Refer to other docs in this directory
4. **Issues**: Create issue on GitHub repository
5. **Email Support**: 11038011@stud.hochschule-heidelberg.de

## Next Steps

Once you have the system running:

1. **Explore the Dashboard**: Familiarize yourself with the web interface
2. **Review Architecture**: Read the [Architecture Guide](architecture.md)
3. **Configure Monitoring**: Set up [Monitoring & Alerting](monitoring.md)
4. **Security Setup**: Configure [Security Features](security.md)
5. **Production Deployment**: Follow [Deployment Guide](deployment.md)

## Advanced Setup

### Using Docker

```bash
# Quick start with Docker
docker build -t self-healing-etl .
docker run -p 8501:8501 -p 8080:8080 self-healing-etl
```

### Using Docker Compose

```bash
# Start full stack (includes Redis, PostgreSQL)
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### Kubernetes Deployment

```bash
# Deploy to Kubernetes cluster
kubectl apply -f k8s/

# Check deployment status
kubectl get pods -l app=self-healing-etl

# Access dashboard
kubectl port-forward svc/etl-dashboard 8501:8501
```

## Performance Optimization

### For Large Datasets

1. **Increase Batch Size**
   ```yaml
   processing:
     batch_size: 10000  # Increase from default 1000
     parallel_workers: 4  # Use multiple CPU cores
   ```

2. **Enable Caching**
   ```yaml
   caching:
     enabled: true
     backend: "redis"
     ttl: 3600  # 1 hour cache
   ```

3. **Use Distributed Processing**
   ```yaml
   distributed:
     enabled: true
     workers: ["worker1:5000", "worker2:5000"]
   ```

### For Production

1. **Database Backend**
   ```yaml
   database:
     url: "postgresql://user:pass@host:5432/etl_db"
     pool_size: 20
     max_overflow: 30
   ```

2. **Monitoring**
   ```yaml
   monitoring:
     prometheus_enabled: true
     jaeger_enabled: true
     log_level: "WARNING"  # Reduce log verbosity
   ```

3. **Security**
   ```yaml
   security:
     authentication: true
     encryption: true
     audit_logging: true
   ```

That's it! You should now have a fully functional AI-Driven Self-Healing ETL system running locally. 

For production deployments and advanced configurations, please refer to the other documentation files in this directory.