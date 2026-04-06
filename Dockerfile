# Multi-stage Docker build for AI-Driven Self-Healing ETL Pipeline
# Enterprise-grade container with optimized layers and security

# Stage 1: Base Python environment with system dependencies
FROM python:3.10-slim as base

# Set environment variables for Python optimization
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    curl \
    wget \
    git \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash etluser
WORKDIR /app
RUN chown etluser:etluser /app

# Stage 2: Dependencies installation
FROM base as dependencies

# Copy requirements first for better layer caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --upgrade pip setuptools wheel && \
    pip install -r requirements.txt && \
    pip install gunicorn supervisor

# Stage 3: Application build
FROM dependencies as application

# Switch to non-root user
USER etluser

# Copy application code
COPY --chown=etluser:etluser . .

# Create necessary directories
RUN mkdir -p logs/{audit,reliability,structured} \
    data/{raw,processed,temp} \
    ml/models \
    exports \
    backups

# Set correct permissions
RUN chmod +x scripts/*.py 2>/dev/null || true

# Stage 4: Production image
FROM application as production

# Environment configuration
ENV ENVIRONMENT=production \
    LOG_LEVEL=INFO \
    WORKERS=4 \
    MAX_WORKERS=8 \
    PROMETHEUS_PORT=8000 \
    DASHBOARD_PORT=8501 \
    API_PORT=8080

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:${API_PORT}/health || exit 1

# Expose ports
EXPOSE ${DASHBOARD_PORT} ${API_PORT} ${PROMETHEUS_PORT}

# Create startup script
RUN echo '#!/bin/bash\n\
set -e\n\
echo "Starting AI-Driven Self-Healing ETL Pipeline..."\n\
echo "Environment: $ENVIRONMENT"\n\
echo "Log Level: $LOG_LEVEL"\n\
echo "Workers: $WORKERS"\n\
\n\
# Initialize system\n\
python scripts/initialize_project.py\n\
\n\
# Start services based on environment\n\
if [ "$ENVIRONMENT" = "production" ]; then\n\
    echo "Starting production services..."\n\
    exec supervisord -c /app/supervisor.conf\n\
else\n\
    echo "Starting development services..."\n\
    exec python run.py\n\
fi' > /app/start.sh

RUN chmod +x /app/start.sh

# Create supervisor configuration for production
RUN echo '[supervisord]\n\
nodaemon=true\n\
user=etluser\n\
logfile=/app/logs/supervisord.log\n\
pidfile=/app/supervisord.pid\n\
\n\
[program:api_gateway]\n\
command=gunicorn --bind 0.0.0.0:%(ENV_API_PORT)s --workers %(ENV_WORKERS)s --worker-class uvicorn.workers.UvicornWorker serving.api_gateway:app\n\
directory=/app\n\
user=etluser\n\
autostart=true\n\
autorestart=true\n\
stdout_logfile=/app/logs/api_gateway.log\n\
stderr_logfile=/app/logs/api_gateway_error.log\n\
\n\
[program:dashboard]\n\
command=streamlit run scripts/dashboard_streamlit.py --server.port %(ENV_DASHBOARD_PORT)s --server.address 0.0.0.0 --server.headless true\n\
directory=/app\n\
user=etluser\n\
autostart=true\n\
autorestart=true\n\
stdout_logfile=/app/logs/dashboard.log\n\
stderr_logfile=/app/logs/dashboard_error.log\n\
\n\
[program:orchestrator]\n\
command=python core/orchestrator.py\n\
directory=/app\n\
user=etluser\n\
autostart=true\n\
autorestart=true\n\
stdout_logfile=/app/logs/orchestrator.log\n\
stderr_logfile=/app/logs/orchestrator_error.log\n\
\n\
[program:reliability_monitor]\n\
command=python -c "import asyncio; from enterprise.reliability.high_availability import reliability_orchestrator; asyncio.run(reliability_orchestrator.start_reliability_monitoring())"\n\
directory=/app\n\
user=etluser\n\
autostart=true\n\
autorestart=true\n\
stdout_logfile=/app/logs/reliability.log\n\
stderr_logfile=/app/logs/reliability_error.log\n\
\n\
[program:observability]\n\
command=python -c "import asyncio; from enterprise.monitoring.observability import observability; asyncio.run(observability.start_monitoring())"\n\
directory=/app\n\
user=etluser\n\
autostart=true\n\
autorestart=true\n\
stdout_logfile=/app/logs/observability.log\n\
stderr_logfile=/app/logs/observability_error.log' > /app/supervisor.conf

# Set default command
CMD ["/app/start.sh"]

# Labels for metadata
LABEL maintainer="Praneet Patnaik <11038011@stud.hochschule-heidelberg.de>" \
      version="1.0.0" \
      description="AI-Driven Self-Healing ETL Pipeline - Enterprise Edition" \
      university="SRH Hochschule Heidelberg" \
      course="Applied Data Science and Analytics"