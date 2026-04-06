"""
Enterprise Monitoring and Observability System
Comprehensive monitoring, metrics, logging, and alerting

This module provides enterprise-grade observability including:
- Distributed tracing and metrics collection
- Structured logging with correlation IDs
- Real-time alerting and notification system
- Performance monitoring and APM
- Custom dashboards and visualization

Author: Praneet Patnaik
University: SRH Hochschule Heidelberg
Enterprise Requirements: Production monitoring and observability
"""

import asyncio
import time
import json
import logging
import uuid
import threading
from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import psutil
import aiohttp
import smtplib
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
import prometheus_client
from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry
import opentelemetry
from opentelemetry import trace
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource
import contextvars
import functools
import hashlib
import os
import socket
from contextlib import contextmanager

class AlertSeverity(Enum):
    """Alert severity levels"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class AlertChannel(Enum):
    """Alert notification channels"""
    EMAIL = "email"
    SLACK = "slack"
    WEBHOOK = "webhook"
    SMS = "sms"
    DASHBOARD = "dashboard"

@dataclass
class Alert:
    """Alert definition"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    severity: AlertSeverity = AlertSeverity.INFO
    title: str = ""
    message: str = ""
    source: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    resolved: bool = False
    resolved_at: Optional[datetime] = None

@dataclass
class MetricPoint:
    """Metric data point"""
    name: str
    value: Union[int, float]
    timestamp: datetime
    labels: Dict[str, str] = field(default_factory=dict)
    unit: str = ""

class CorrelationManager:
    """
    Manages correlation IDs for distributed tracing
    """
    
    _correlation_context = contextvars.ContextVar('correlation_id')
    
    @classmethod
    def get_correlation_id(cls) -> str:
        """Get current correlation ID"""
        try:
            return cls._correlation_context.get()
        except LookupError:
            return cls.generate_correlation_id()
    
    @classmethod
    def generate_correlation_id(cls) -> str:
        """Generate new correlation ID"""
        correlation_id = str(uuid.uuid4())[:8]
        cls._correlation_context.set(correlation_id)
        return correlation_id
    
    @classmethod
    @contextmanager
    def correlation_context(cls, correlation_id: str = None):
        """Context manager for correlation ID"""
        if correlation_id is None:
            correlation_id = cls.generate_correlation_id()
        
        token = cls._correlation_context.set(correlation_id)
        try:
            yield correlation_id
        finally:
            cls._correlation_context.reset(token)

class StructuredLogger:
    """
    Enterprise structured logging with correlation IDs
    """
    
    def __init__(self, name: str, log_level: int = logging.INFO):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(log_level)
        
        # Create structured formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - [%(correlation_id)s] - %(message)s'
        )
        
        # Add console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # Add file handler
        os.makedirs('logs/structured', exist_ok=True)
        file_handler = logging.FileHandler(f'logs/structured/{name}.log')
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
    
    def _log_with_context(self, level: int, message: str, **kwargs):
        """Log with correlation context"""
        correlation_id = CorrelationManager.get_correlation_id()
        
        # Add correlation ID to log record
        extra = {'correlation_id': correlation_id}
        
        # Add structured metadata
        if kwargs:
            message = f"{message} | {json.dumps(kwargs)}"
        
        self.logger.log(level, message, extra=extra)
    
    def info(self, message: str, **kwargs):
        """Log info message"""
        self._log_with_context(logging.INFO, message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message"""
        self._log_with_context(logging.WARNING, message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message"""
        self._log_with_context(logging.ERROR, message, **kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical message"""
        self._log_with_context(logging.CRITICAL, message, **kwargs)

class PrometheusMetrics:
    """
    Prometheus metrics collection and export
    """
    
    def __init__(self, registry: Optional[CollectorRegistry] = None):
        self.registry = registry or prometheus_client.REGISTRY
        
        # Core ETL metrics
        self.pipeline_runs_total = Counter(
            'etl_pipeline_runs_total',
            'Total number of ETL pipeline runs',
            ['pipeline_name', 'status'],
            registry=self.registry
        )
        
        self.pipeline_duration_seconds = Histogram(
            'etl_pipeline_duration_seconds',
            'ETL pipeline execution duration',
            ['pipeline_name'],
            registry=self.registry
        )
        
        self.data_records_processed = Counter(
            'etl_data_records_processed_total',
            'Total number of data records processed',
            ['pipeline_name', 'stage'],
            registry=self.registry
        )
        
        self.schema_drift_detections = Counter(
            'etl_schema_drift_detections_total',
            'Total schema drift detections',
            ['pipeline_name', 'table'],
            registry=self.registry
        )
        
        self.anomaly_detections = Counter(
            'etl_anomaly_detections_total',
            'Total anomaly detections',
            ['pipeline_name', 'anomaly_type'],
            registry=self.registry
        )
        
        self.system_cpu_usage = Gauge(
            'etl_system_cpu_usage_percent',
            'System CPU usage percentage',
            registry=self.registry
        )
        
        self.system_memory_usage = Gauge(
            'etl_system_memory_usage_percent',
            'System memory usage percentage',
            registry=self.registry
        )
        
        self.active_connections = Gauge(
            'etl_active_connections',
            'Number of active database connections',
            registry=self.registry
        )
        
        self.error_rate = Gauge(
            'etl_error_rate',
            'Current error rate percentage',
            ['service'],
            registry=self.registry
        )
    
    def record_pipeline_run(self, pipeline_name: str, status: str, duration: float):
        """Record pipeline execution"""
        self.pipeline_runs_total.labels(
            pipeline_name=pipeline_name, 
            status=status
        ).inc()
        
        self.pipeline_duration_seconds.labels(
            pipeline_name=pipeline_name
        ).observe(duration)
    
    def record_data_processing(self, pipeline_name: str, stage: str, record_count: int):
        """Record data processing metrics"""
        self.data_records_processed.labels(
            pipeline_name=pipeline_name,
            stage=stage
        ).inc(record_count)
    
    def record_schema_drift(self, pipeline_name: str, table: str):
        """Record schema drift detection"""
        self.schema_drift_detections.labels(
            pipeline_name=pipeline_name,
            table=table
        ).inc()
    
    def record_anomaly(self, pipeline_name: str, anomaly_type: str):
        """Record anomaly detection"""
        self.anomaly_detections.labels(
            pipeline_name=pipeline_name,
            anomaly_type=anomaly_type
        ).inc()
    
    def update_system_metrics(self):
        """Update system resource metrics"""
        self.system_cpu_usage.set(psutil.cpu_percent())
        self.system_memory_usage.set(psutil.virtual_memory().percent)
    
    def update_error_rate(self, service: str, error_rate: float):
        """Update error rate for service"""
        self.error_rate.labels(service=service).set(error_rate)

class DistributedTracer:
    """
    Distributed tracing with OpenTelemetry
    """
    
    def __init__(self, service_name: str = "self_healing_etl"):
        # Configure tracing
        resource = Resource.create({
            "service.name": service_name,
            "service.version": "1.0.0",
        })
        
        # Set up tracer provider
        trace.set_tracer_provider(TracerProvider(resource=resource))
        tracer_provider = trace.get_tracer_provider()
        
        # Configure Jaeger exporter
        jaeger_exporter = JaegerExporter(
            agent_host_name="localhost",
            agent_port=6831,
        )
        
        # Add span processor
        span_processor = BatchSpanProcessor(jaeger_exporter)
        tracer_provider.add_span_processor(span_processor)
        
        # Get tracer
        self.tracer = trace.get_tracer(service_name)
    
    def trace_function(self, span_name: str = None):
        """Decorator to trace function execution"""
        def decorator(func):
            @functools.wraps(func)
            async def async_wrapper(*args, **kwargs):
                name = span_name or f"{func.__module__}.{func.__name__}"
                with self.tracer.start_as_current_span(name) as span:
                    correlation_id = CorrelationManager.get_correlation_id()
                    span.set_attribute("correlation.id", correlation_id)
                    span.set_attribute("function.name", func.__name__)
                    
                    try:
                        result = await func(*args, **kwargs)
                        span.set_attribute("success", True)
                        return result
                    except Exception as e:
                        span.set_attribute("success", False)
                        span.set_attribute("error.message", str(e))
                        span.record_exception(e)
                        raise
            
            @functools.wraps(func)
            def sync_wrapper(*args, **kwargs):
                name = span_name or f"{func.__module__}.{func.__name__}"
                with self.tracer.start_as_current_span(name) as span:
                    correlation_id = CorrelationManager.get_correlation_id()
                    span.set_attribute("correlation.id", correlation_id)
                    span.set_attribute("function.name", func.__name__)
                    
                    try:
                        result = func(*args, **kwargs)
                        span.set_attribute("success", True)
                        return result
                    except Exception as e:
                        span.set_attribute("success", False)
                        span.set_attribute("error.message", str(e))
                        span.record_exception(e)
                        raise
            
            return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
        return decorator
    
    @contextmanager
    def trace_span(self, span_name: str, **attributes):
        """Context manager for manual span creation"""
        with self.tracer.start_as_current_span(span_name) as span:
            correlation_id = CorrelationManager.get_correlation_id()
            span.set_attribute("correlation.id", correlation_id)
            
            for key, value in attributes.items():
                span.set_attribute(key, value)
            
            try:
                yield span
            except Exception as e:
                span.set_attribute("error", True)
                span.record_exception(e)
                raise

class AlertManager:
    """
    Enterprise alerting and notification system
    """
    
    def __init__(self):
        self.alerts: Dict[str, Alert] = {}
        self.alert_rules: List[Dict[str, Any]] = []
        self.notification_channels: Dict[AlertChannel, Dict[str, Any]] = {}
        self.alert_history: List[Alert] = []
        
        self.logger = StructuredLogger("AlertManager")
        
        # Load default alert rules
        self._load_default_alert_rules()
    
    def add_notification_channel(self, channel: AlertChannel, config: Dict[str, Any]):
        """Add notification channel"""
        self.notification_channels[channel] = config
        self.logger.info(f"Added notification channel: {channel.value}", config=config)
    
    def add_alert_rule(self, name: str, condition: Callable[[], bool], 
                      severity: AlertSeverity, message: str):
        """Add custom alert rule"""
        rule = {
            'name': name,
            'condition': condition,
            'severity': severity,
            'message': message,
            'last_check': datetime.now(),
            'active': False
        }
        self.alert_rules.append(rule)
        self.logger.info(f"Added alert rule: {name}")
    
    async def check_alert_rules(self):
        """Check all alert rules and trigger alerts"""
        for rule in self.alert_rules:
            try:
                if rule['condition']():
                    if not rule['active']:
                        # New alert triggered
                        alert = Alert(
                            severity=rule['severity'],
                            title=rule['name'],
                            message=rule['message'],
                            source='alert_manager'
                        )
                        await self.trigger_alert(alert)
                        rule['active'] = True
                else:
                    if rule['active']:
                        # Alert resolved
                        await self._resolve_alert_by_rule(rule['name'])
                        rule['active'] = False
                
                rule['last_check'] = datetime.now()
                
            except Exception as e:
                self.logger.error(f"Error checking alert rule {rule['name']}: {e}")
    
    async def trigger_alert(self, alert: Alert):
        """Trigger alert and send notifications"""
        self.alerts[alert.id] = alert
        self.alert_history.append(alert)
        
        self.logger.warning(
            f"Alert triggered: {alert.title}",
            alert_id=alert.id,
            severity=alert.severity.value,
            message=alert.message
        )
        
        # Send notifications
        for channel in self.notification_channels:
            try:
                await self._send_notification(channel, alert)
            except Exception as e:
                self.logger.error(f"Failed to send alert via {channel.value}: {e}")
    
    async def resolve_alert(self, alert_id: str, resolution_note: str = ""):
        """Resolve an active alert"""
        if alert_id in self.alerts:
            alert = self.alerts[alert_id]
            alert.resolved = True
            alert.resolved_at = datetime.now()
            alert.metadata['resolution_note'] = resolution_note
            
            self.logger.info(
                f"Alert resolved: {alert.title}",
                alert_id=alert_id,
                resolution_note=resolution_note
            )
            
            del self.alerts[alert_id]
    
    async def _resolve_alert_by_rule(self, rule_name: str):
        """Resolve alerts by rule name"""
        for alert_id, alert in list(self.alerts.items()):
            if alert.title == rule_name:
                await self.resolve_alert(alert_id, "Automatic resolution - condition cleared")
    
    async def _send_notification(self, channel: AlertChannel, alert: Alert):
        """Send alert notification via specific channel"""
        config = self.notification_channels[channel]
        
        if channel == AlertChannel.EMAIL:
            await self._send_email_alert(alert, config)
        elif channel == AlertChannel.WEBHOOK:
            await self._send_webhook_alert(alert, config)
        elif channel == AlertChannel.SLACK:
            await self._send_slack_alert(alert, config)
        # Add other channels as needed
    
    async def _send_email_alert(self, alert: Alert, config: Dict[str, Any]):
        """Send email alert"""
        try:
            msg = MimeMultipart()
            msg['From'] = config['from_email']
            msg['To'] = ', '.join(config['to_emails'])
            msg['Subject'] = f"[{alert.severity.value.upper()}] {alert.title}"
            
            body = f"""
            Alert Details:
            - ID: {alert.id}
            - Severity: {alert.severity.value}
            - Source: {alert.source}
            - Time: {alert.timestamp}
            - Message: {alert.message}
            
            Correlation ID: {CorrelationManager.get_correlation_id()}
            """
            
            msg.attach(MimeText(body, 'plain'))
            
            server = smtplib.SMTP(config['smtp_host'], config['smtp_port'])
            if config.get('use_tls'):
                server.starttls()
            if config.get('username'):
                server.login(config['username'], config['password'])
            
            server.send_message(msg)
            server.quit()
            
        except Exception as e:
            self.logger.error(f"Failed to send email alert: {e}")
    
    async def _send_webhook_alert(self, alert: Alert, config: Dict[str, Any]):
        """Send webhook alert"""
        try:
            payload = {
                'alert_id': alert.id,
                'severity': alert.severity.value,
                'title': alert.title,
                'message': alert.message,
                'source': alert.source,
                'timestamp': alert.timestamp.isoformat(),
                'correlation_id': CorrelationManager.get_correlation_id()
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    config['url'],
                    json=payload,
                    headers=config.get('headers', {}),
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status >= 400:
                        self.logger.error(f"Webhook alert failed with status {response.status}")
                        
        except Exception as e:
            self.logger.error(f"Failed to send webhook alert: {e}")
    
    async def _send_slack_alert(self, alert: Alert, config: Dict[str, Any]):
        """Send Slack alert"""
        try:
            color = {
                AlertSeverity.INFO: "good",
                AlertSeverity.WARNING: "warning", 
                AlertSeverity.ERROR: "danger",
                AlertSeverity.CRITICAL: "danger"
            }.get(alert.severity, "good")
            
            payload = {
                "channel": config['channel'],
                "username": "ETL Monitor",
                "icon_emoji": ":warning:",
                "attachments": [{
                    "color": color,
                    "title": f"[{alert.severity.value.upper()}] {alert.title}",
                    "text": alert.message,
                    "fields": [
                        {"title": "Alert ID", "value": alert.id, "short": True},
                        {"title": "Source", "value": alert.source, "short": True},
                        {"title": "Correlation ID", "value": CorrelationManager.get_correlation_id(), "short": True}
                    ],
                    "timestamp": int(alert.timestamp.timestamp())
                }]
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    config['webhook_url'],
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status >= 400:
                        self.logger.error(f"Slack alert failed with status {response.status}")
                        
        except Exception as e:
            self.logger.error(f"Failed to send Slack alert: {e}")
    
    def _load_default_alert_rules(self):
        """Load default alert rules"""
        # High CPU usage alert
        self.add_alert_rule(
            "High CPU Usage",
            lambda: psutil.cpu_percent() > 90,
            AlertSeverity.WARNING,
            "System CPU usage is above 90%"
        )
        
        # High memory usage alert
        self.add_alert_rule(
            "High Memory Usage",
            lambda: psutil.virtual_memory().percent > 85,
            AlertSeverity.WARNING,
            "System memory usage is above 85%"
        )
        
        # Low disk space alert
        self.add_alert_rule(
            "Low Disk Space",
            lambda: psutil.disk_usage('/').free / psutil.disk_usage('/').total < 0.1,
            AlertSeverity.ERROR,
            "Available disk space is below 10%"
        )
    
    def get_alert_summary(self) -> Dict[str, Any]:
        """Get alert summary"""
        active_alerts = len(self.alerts)
        alerts_by_severity = {}
        
        for alert in self.alerts.values():
            severity = alert.severity.value
            alerts_by_severity[severity] = alerts_by_severity.get(severity, 0) + 1
        
        return {
            'active_alerts': active_alerts,
            'alerts_by_severity': alerts_by_severity,
            'total_alerts_today': len([
                alert for alert in self.alert_history 
                if alert.timestamp.date() == datetime.now().date()
            ]),
            'last_alert': max(
                [alert.timestamp for alert in self.alert_history], 
                default=None
            )
        }

class ObservabilityOrchestrator:
    """
    Main orchestrator for enterprise observability
    
    Coordinates all observability components:
    - Structured logging
    - Metrics collection
    - Distributed tracing
    - Alerting system
    - Performance monitoring
    """
    
    def __init__(self, service_name: str = "self_healing_etl"):
        self.service_name = service_name
        self.logger = StructuredLogger("ObservabilityOrchestrator")
        self.metrics = PrometheusMetrics()
        self.tracer = DistributedTracer(service_name)
        self.alert_manager = AlertManager()
        
        # Start Prometheus metrics server
        self._start_metrics_server()
        
        self.logger.info("Enterprise Observability System initialized")
    
    def _start_metrics_server(self, port: int = 8000):
        """Start Prometheus metrics HTTP server"""
        try:
            prometheus_client.start_http_server(port)
            self.logger.info(f"Prometheus metrics server started on port {port}")
        except Exception as e:
            self.logger.error(f"Failed to start metrics server: {e}")
    
    async def start_monitoring(self):
        """Start all monitoring components"""
        self.logger.info("Starting enterprise monitoring")
        
        # Start alert rule checking
        alert_task = asyncio.create_task(self._monitor_alerts())
        
        # Start system metrics collection
        metrics_task = asyncio.create_task(self._collect_system_metrics())
        
        # Start predictive monitoring
        predictive_task = asyncio.create_task(self._monitor_predictive_alerts())
        
        # Start intelligent monitoring
        intelligence_task = asyncio.create_task(self._intelligent_monitoring())
        
        await asyncio.gather(alert_task, metrics_task, predictive_task, intelligence_task)
    
    async def _monitor_alerts(self):
        """Monitor alert rules"""
        while True:
            try:
                await self.alert_manager.check_alert_rules()
                await asyncio.sleep(30)  # Check every 30 seconds
            except Exception as e:
                self.logger.error(f"Alert monitoring error: {e}")
                await asyncio.sleep(60)
    
    async def _collect_system_metrics(self):
        """Collect system metrics"""
        while True:
            try:
                self.metrics.update_system_metrics()
                await asyncio.sleep(60)  # Update every minute
            except Exception as e:
                self.logger.error(f"Metrics collection error: {e}")
                await asyncio.sleep(60)
    
    def setup_email_alerts(self, smtp_config: Dict[str, Any]):
        """Setup email alerting"""
        self.alert_manager.add_notification_channel(AlertChannel.EMAIL, smtp_config)
    
    def setup_slack_alerts(self, slack_config: Dict[str, Any]):
        """Setup Slack alerting"""
        self.alert_manager.add_notification_channel(AlertChannel.SLACK, slack_config)
    
    def setup_webhook_alerts(self, webhook_config: Dict[str, Any]):
        """Setup webhook alerting"""
        self.alert_manager.add_notification_channel(AlertChannel.WEBHOOK, webhook_config)
    
    def get_observability_dashboard_data(self) -> Dict[str, Any]:
        """Get data for observability dashboard"""
        return {
            'service_name': self.service_name,
            'timestamp': datetime.now().isoformat(),
            'system_metrics': {
                'cpu_usage': psutil.cpu_percent(),
                'memory_usage': psutil.virtual_memory().percent,
                'disk_usage': psutil.disk_usage('/').percent
            },
            'alert_summary': self.alert_manager.get_alert_summary(),
            'correlation_id': CorrelationManager.get_correlation_id()
        }


# Global observability instance
observability = ObservabilityOrchestrator()


async def main():
    """Demo of enterprise observability system"""
    print("=== Enterprise Observability System Demo ===")
    
    with CorrelationManager.correlation_context():
        logger = StructuredLogger("demo")
        
        # Setup notifications (example config)
        observability.setup_email_alerts({
            'smtp_host': 'smtp.gmail.com',
            'smtp_port': 587,
            'use_tls': True,
            'username': 'your_email@gmail.com',
            'password': 'your_password',
            'from_email': 'your_email@gmail.com',
            'to_emails': ['admin@company.com']
        })
        
        # Test structured logging
        logger.info("Starting demo", demo_id="12345", user="test_user")
        
        # Test metrics
        observability.metrics.record_pipeline_run("demo_pipeline", "success", 45.2)
        observability.metrics.record_data_processing("demo_pipeline", "extract", 1000)
        
        # Test tracing
        @observability.tracer.trace_function("demo_operation")
        async def demo_operation():
            logger.info("Executing demo operation")
            await asyncio.sleep(1)
            return "Success"
        
        result = await demo_operation()
        logger.info("Operation completed", result=result)
        
        # Test alerting
        high_cpu_alert = Alert(
            severity=AlertSeverity.WARNING,
            title="High CPU Usage",
            message="CPU usage is at 95%",
            source="demo"
        )
        
        await observability.alert_manager.trigger_alert(high_cpu_alert)
        
        # Get dashboard data
        dashboard_data = observability.get_observability_dashboard_data()
        print(f"Dashboard data: {json.dumps(dashboard_data, indent=2)}")
        
        print("Demo completed - check logs/structured/ for log files")
        print("Prometheus metrics available at http://localhost:8000")


if __name__ == "__main__":
    asyncio.run(main())