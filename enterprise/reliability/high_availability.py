"""
High Availability and Reliability Framework
Enterprise-grade system ensuring 99.9% uptime

This module provides comprehensive reliability features including:
- Circuit breakers and fault tolerance
- Health checks and monitoring
- Automatic failover and recovery
- Load balancing and resource management
- Disaster recovery mechanisms

Author: Praneet Patnaik
University: SRH Hochschule Heidelberg
Enterprise Requirements: Production-ready ETL system
"""

import asyncio
import time
import logging
import json
import threading
from typing import Dict, List, Any, Optional, Callable, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import psutil
import redis
from concurrent.futures import ThreadPoolExecutor
import aiohttp
import socket
import os
import subprocess
import hashlib
from abc import ABC, abstractmethod

class ServiceStatus(Enum):
    """Service status enumeration"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    CRITICAL = "critical"
    UNKNOWN = "unknown"

class CircuitState(Enum):
    """Circuit breaker states"""
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failing, circuit open
    HALF_OPEN = "half_open"  # Testing if service recovered

@dataclass
class HealthMetrics:
    """System health metrics"""
    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    disk_usage: float = 0.0
    network_latency: float = 0.0
    active_connections: int = 0
    error_rate: float = 0.0
    response_time: float = 0.0
    uptime_seconds: int = 0
    last_check: datetime = field(default_factory=datetime.now)

@dataclass
class ServiceHealth:
    """Service health status"""
    service_name: str
    status: ServiceStatus
    metrics: HealthMetrics
    dependencies: List[str] = field(default_factory=list)
    error_messages: List[str] = field(default_factory=list)
    recovery_actions: List[str] = field(default_factory=list)

class CircuitBreaker:
    """
    Circuit breaker implementation for fault tolerance
    
    Prevents cascade failures by monitoring service calls
    and opening circuit when failure threshold is reached.
    """
    
    def __init__(self, 
                 failure_threshold: int = 5,
                 timeout_seconds: int = 60,
                 success_threshold: int = 3):
        self.failure_threshold = failure_threshold
        self.timeout_seconds = timeout_seconds
        self.success_threshold = success_threshold
        
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.state = CircuitState.CLOSED
        self.lock = threading.Lock()
        
        self.logger = logging.getLogger(f"CircuitBreaker")
    
    def __call__(self, func: Callable) -> Callable:
        """Decorator to apply circuit breaker to function"""
        async def wrapper(*args, **kwargs):
            if self.state == CircuitState.OPEN:
                if self._should_attempt_reset():
                    self.state = CircuitState.HALF_OPEN
                    self.logger.info("Circuit breaker half-open, attempting reset")
                else:
                    raise Exception("Circuit breaker is OPEN - service unavailable")
            
            try:
                result = await func(*args, **kwargs)
                self._on_success()
                return result
            except Exception as e:
                self._on_failure()
                raise e
        
        return wrapper
    
    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to attempt reset"""
        if self.last_failure_time is None:
            return True
        return time.time() - self.last_failure_time >= self.timeout_seconds
    
    def _on_success(self):
        """Handle successful call"""
        with self.lock:
            if self.state == CircuitState.HALF_OPEN:
                self.success_count += 1
                if self.success_count >= self.success_threshold:
                    self.state = CircuitState.CLOSED
                    self.failure_count = 0
                    self.success_count = 0
                    self.logger.info("Circuit breaker CLOSED - service recovered")
            else:
                self.failure_count = 0
    
    def _on_failure(self):
        """Handle failed call"""
        with self.lock:
            self.failure_count += 1
            self.last_failure_time = time.time()
            
            if self.failure_count >= self.failure_threshold:
                self.state = CircuitState.OPEN
                self.logger.error(f"Circuit breaker OPEN - failure threshold reached: {self.failure_count}")

class HealthCheckManager:
    """
    Comprehensive health monitoring system
    
    Monitors system resources, service dependencies,
    and application-specific metrics to ensure reliability.
    """
    
    def __init__(self, check_interval: int = 30):
        self.check_interval = check_interval
        self.services: Dict[str, ServiceHealth] = {}
        self.health_history: List[Dict[str, Any]] = []
        self.start_time = time.time()
        self.running = False
        self.executor = ThreadPoolExecutor(max_workers=10)
        
        # Redis for distributed health status
        try:
            self.redis_client = redis.Redis(host='localhost', port=6379, db=0)
            self.redis_available = True
        except:
            self.redis_client = None
            self.redis_available = False
        
        self.logger = logging.getLogger("HealthCheckManager")
        
        # Register core system checks
        self.register_service("system_resources", self._check_system_resources)
        self.register_service("network_connectivity", self._check_network_connectivity)
        self.register_service("disk_space", self._check_disk_space)
        self.register_service("memory_health", self._check_memory_health)
    
    def register_service(self, service_name: str, health_check_func: Callable):
        """Register a service for health monitoring"""
        self.services[service_name] = ServiceHealth(
            service_name=service_name,
            status=ServiceStatus.UNKNOWN,
            metrics=HealthMetrics()
        )
        setattr(self, f"_check_{service_name}", health_check_func)
        self.logger.info(f"Registered health check for service: {service_name}")
    
    async def start_monitoring(self):
        """Start continuous health monitoring"""
        self.running = True
        self.logger.info("Starting health monitoring system")
        
        while self.running:
            try:
                await self._run_health_checks()
                await self._update_distributed_status()
                await asyncio.sleep(self.check_interval)
            except Exception as e:
                self.logger.error(f"Health monitoring error: {e}")
                await asyncio.sleep(5)  # Shorter retry interval on error
    
    def stop_monitoring(self):
        """Stop health monitoring"""
        self.running = False
        self.logger.info("Health monitoring stopped")
    
    async def _run_health_checks(self):
        """Execute all registered health checks"""
        tasks = []
        for service_name in self.services.keys():
            check_func = getattr(self, f"_check_{service_name}", None)
            if check_func:
                tasks.append(self._execute_health_check(service_name, check_func))
        
        await asyncio.gather(*tasks, return_exceptions=True)
    
    async def _execute_health_check(self, service_name: str, check_func: Callable):
        """Execute individual health check"""
        try:
            start_time = time.time()
            result = await check_func()
            response_time = time.time() - start_time
            
            # Update service health based on check result
            service = self.services[service_name]
            if isinstance(result, tuple):
                status, metrics = result
                service.status = status
                service.metrics = metrics
            else:
                service.status = result if isinstance(result, ServiceStatus) else ServiceStatus.HEALTHY
            
            service.metrics.response_time = response_time
            service.metrics.last_check = datetime.now()
            
        except Exception as e:
            self.logger.error(f"Health check failed for {service_name}: {e}")
            self.services[service_name].status = ServiceStatus.UNHEALTHY
            self.services[service_name].error_messages.append(str(e))
    
    async def _check_system_resources(self) -> Tuple[ServiceStatus, HealthMetrics]:
        """Check system resource utilization"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            metrics = HealthMetrics(
                cpu_usage=cpu_percent,
                memory_usage=memory.percent,
                disk_usage=disk.percent,
                uptime_seconds=int(time.time() - self.start_time)
            )
            
            # Determine status based on thresholds
            if cpu_percent > 90 or memory.percent > 90:
                status = ServiceStatus.CRITICAL
            elif cpu_percent > 80 or memory.percent > 80:
                status = ServiceStatus.DEGRADED
            else:
                status = ServiceStatus.HEALTHY
            
            return status, metrics
            
        except Exception as e:
            self.logger.error(f"System resource check failed: {e}")
            return ServiceStatus.UNHEALTHY, HealthMetrics()
    
    async def _check_network_connectivity(self) -> ServiceStatus:
        """Check network connectivity to key services"""
        try:
            # Test connectivity to common services
            test_hosts = [
                ('8.8.8.8', 53),      # Google DNS
                ('1.1.1.1', 53),      # Cloudflare DNS
                ('localhost', 6379)    # Redis
            ]
            
            failed_connections = 0
            for host, port in test_hosts:
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(5)
                    result = sock.connect_ex((host, port))
                    if result != 0:
                        failed_connections += 1
                    sock.close()
                except:
                    failed_connections += 1
            
            if failed_connections == len(test_hosts):
                return ServiceStatus.CRITICAL
            elif failed_connections > 0:
                return ServiceStatus.DEGRADED
            else:
                return ServiceStatus.HEALTHY
                
        except Exception as e:
            self.logger.error(f"Network connectivity check failed: {e}")
            return ServiceStatus.UNHEALTHY
    
    async def _check_disk_space(self) -> ServiceStatus:
        """Check available disk space"""
        try:
            disk_usage = psutil.disk_usage('/')
            free_percent = (disk_usage.free / disk_usage.total) * 100
            
            if free_percent < 5:
                return ServiceStatus.CRITICAL
            elif free_percent < 15:
                return ServiceStatus.DEGRADED
            else:
                return ServiceStatus.HEALTHY
                
        except Exception as e:
            self.logger.error(f"Disk space check failed: {e}")
            return ServiceStatus.UNHEALTHY
    
    async def _check_memory_health(self) -> ServiceStatus:
        """Check memory health and fragmentation"""
        try:
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            # Check for memory pressure
            if memory.percent > 95 or (swap.total > 0 and swap.percent > 80):
                return ServiceStatus.CRITICAL
            elif memory.percent > 85 or (swap.total > 0 and swap.percent > 50):
                return ServiceStatus.DEGRADED
            else:
                return ServiceStatus.HEALTHY
                
        except Exception as e:
            self.logger.error(f"Memory health check failed: {e}")
            return ServiceStatus.UNHEALTHY
    
    async def _update_distributed_status(self):
        """Update distributed health status in Redis"""
        if not self.redis_available:
            return
        
        try:
            health_summary = {
                'timestamp': datetime.now().isoformat(),
                'services': {
                    name: {
                        'status': service.status.value,
                        'metrics': {
                            'cpu_usage': service.metrics.cpu_usage,
                            'memory_usage': service.metrics.memory_usage,
                            'response_time': service.metrics.response_time
                        }
                    } for name, service in self.services.items()
                }
            }
            
            await asyncio.get_event_loop().run_in_executor(
                self.executor,
                lambda: self.redis_client.setex(
                    'etl_health_status', 
                    120,  # 2 minute TTL
                    json.dumps(health_summary)
                )
            )
            
        except Exception as e:
            self.logger.error(f"Failed to update distributed health status: {e}")
    
    def get_overall_health(self) -> ServiceStatus:
        """Get overall system health status"""
        if not self.services:
            return ServiceStatus.UNKNOWN
        
        statuses = [service.status for service in self.services.values()]
        
        if ServiceStatus.CRITICAL in statuses:
            return ServiceStatus.CRITICAL
        elif ServiceStatus.UNHEALTHY in statuses:
            return ServiceStatus.UNHEALTHY
        elif ServiceStatus.DEGRADED in statuses:
            return ServiceStatus.DEGRADED
        else:
            return ServiceStatus.HEALTHY
    
    def get_health_report(self) -> Dict[str, Any]:
        """Generate comprehensive health report"""
        overall_status = self.get_overall_health()
        
        return {
            'overall_status': overall_status.value,
            'timestamp': datetime.now().isoformat(),
            'uptime_seconds': int(time.time() - self.start_time),
            'services': {
                name: {
                    'status': service.status.value,
                    'metrics': {
                        'cpu_usage': service.metrics.cpu_usage,
                        'memory_usage': service.metrics.memory_usage,
                        'disk_usage': service.metrics.disk_usage,
                        'response_time': service.metrics.response_time,
                        'last_check': service.metrics.last_check.isoformat()
                    },
                    'errors': service.error_messages[-5:]  # Last 5 errors
                } for name, service in self.services.items()
            }
        }

class FailoverManager:
    """
    Automatic failover and recovery system
    
    Manages service redundancy and automatic failover
    to ensure high availability during component failures.
    """
    
    def __init__(self, health_manager: HealthCheckManager):
        self.health_manager = health_manager
        self.backup_services: Dict[str, List[str]] = {}
        self.active_services: Dict[str, str] = {}
        self.failover_history: List[Dict[str, Any]] = []
        
        self.logger = logging.getLogger("FailoverManager")
    
    def register_backup_service(self, service_name: str, backup_endpoints: List[str]):
        """Register backup endpoints for a service"""
        self.backup_services[service_name] = backup_endpoints
        self.active_services[service_name] = backup_endpoints[0] if backup_endpoints else None
        self.logger.info(f"Registered backup services for {service_name}: {backup_endpoints}")
    
    async def monitor_and_failover(self):
        """Monitor services and perform automatic failover"""
        while True:
            try:
                await self._check_failover_conditions()
                await asyncio.sleep(30)  # Check every 30 seconds
            except Exception as e:
                self.logger.error(f"Failover monitoring error: {e}")
                await asyncio.sleep(10)
    
    async def _check_failover_conditions(self):
        """Check if any services need failover"""
        for service_name, service in self.health_manager.services.items():
            if service.status in [ServiceStatus.CRITICAL, ServiceStatus.UNHEALTHY]:
                if service_name in self.backup_services:
                    await self._perform_failover(service_name)
    
    async def _perform_failover(self, service_name: str):
        """Perform failover to backup service"""
        backup_services = self.backup_services[service_name]
        current_active = self.active_services[service_name]
        
        # Find next available backup
        for backup_endpoint in backup_services:
            if backup_endpoint != current_active:
                if await self._test_backup_service(backup_endpoint):
                    # Perform failover
                    old_service = self.active_services[service_name]
                    self.active_services[service_name] = backup_endpoint
                    
                    failover_record = {
                        'timestamp': datetime.now().isoformat(),
                        'service': service_name,
                        'from': old_service,
                        'to': backup_endpoint,
                        'reason': 'health_check_failure'
                    }
                    
                    self.failover_history.append(failover_record)
                    self.logger.warning(f"Failover executed: {service_name} from {old_service} to {backup_endpoint}")
                    
                    # Attempt to restart failed service
                    asyncio.create_task(self._attempt_service_recovery(service_name, old_service))
                    break
    
    async def _test_backup_service(self, endpoint: str) -> bool:
        """Test if backup service is available"""
        try:
            # Simple connectivity test
            if endpoint.startswith('http'):
                async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=5)) as session:
                    async with session.get(f"{endpoint}/health") as response:
                        return response.status == 200
            else:
                # TCP connectivity test
                host, port = endpoint.split(':')
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(5)
                result = sock.connect_ex((host, int(port)))
                sock.close()
                return result == 0
        except Exception as e:
            self.logger.error(f"Backup service test failed for {endpoint}: {e}")
            return False
    
    async def _attempt_service_recovery(self, service_name: str, failed_endpoint: str):
        """Attempt to recover failed service"""
        self.logger.info(f"Attempting recovery for {service_name} at {failed_endpoint}")
        
        # Wait before attempting recovery
        await asyncio.sleep(60)
        
        recovery_attempts = 0
        max_attempts = 3
        
        while recovery_attempts < max_attempts:
            try:
                # Attempt service restart (implementation depends on deployment)
                if await self._restart_service(service_name, failed_endpoint):
                    # Test if service is now healthy
                    await asyncio.sleep(30)  # Wait for service to stabilize
                    
                    if await self._test_backup_service(failed_endpoint):
                        self.logger.info(f"Service {service_name} recovered at {failed_endpoint}")
                        return True
                
                recovery_attempts += 1
                await asyncio.sleep(120)  # Wait 2 minutes between attempts
                
            except Exception as e:
                self.logger.error(f"Recovery attempt failed for {service_name}: {e}")
                recovery_attempts += 1
        
        self.logger.error(f"Failed to recover {service_name} after {max_attempts} attempts")
        return False
    
    async def _restart_service(self, service_name: str, endpoint: str) -> bool:
        """Restart a failed service (implementation specific)"""
        try:
            # This is a placeholder - actual implementation depends on deployment method
            # Could involve Docker restart, systemctl restart, etc.
            self.logger.info(f"Restarting service {service_name} at {endpoint}")
            
            # Example: Docker container restart
            if os.path.exists('/.dockerenv'):
                result = subprocess.run(['docker', 'restart', service_name], 
                                      capture_output=True, text=True)
                return result.returncode == 0
            
            return True  # Mock success for demonstration
            
        except Exception as e:
            self.logger.error(f"Service restart failed: {e}")
            return False

class ReliabilityOrchestrator:
    """
    Main orchestrator for enterprise reliability features
    
    Coordinates all reliability components to ensure 99.9% uptime:
    - Health monitoring
    - Circuit breakers
    - Automatic failover
    - Performance monitoring
    - Disaster recovery
    """
    
    def __init__(self):
        self.health_manager = HealthCheckManager()
        self.failover_manager = FailoverManager(self.health_manager)
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        self.performance_metrics: Dict[str, List[float]] = {}
        self.reliability_target = 99.9  # 99.9% uptime target
        
        self.logger = logging.getLogger("ReliabilityOrchestrator")
        self.logger.info("Enterprise Reliability System initialized")
    
    def create_circuit_breaker(self, name: str, **kwargs) -> CircuitBreaker:
        """Create and register a circuit breaker"""
        circuit_breaker = CircuitBreaker(**kwargs)
        self.circuit_breakers[name] = circuit_breaker
        self.logger.info(f"Circuit breaker created for {name}")
        return circuit_breaker
    
    async def start_reliability_monitoring(self):
        """Start all reliability monitoring systems"""
        self.logger.info("Starting enterprise reliability monitoring")
        
        # Start health monitoring
        health_task = asyncio.create_task(self.health_manager.start_monitoring())
        
        # Start failover monitoring
        failover_task = asyncio.create_task(self.failover_manager.monitor_and_failover())
        
        # Start performance monitoring
        performance_task = asyncio.create_task(self._monitor_performance())
        
        # Start reliability reporting
        reporting_task = asyncio.create_task(self._generate_reliability_reports())
        
        await asyncio.gather(health_task, failover_task, performance_task, reporting_task)
    
    async def _monitor_performance(self):
        """Monitor system performance metrics"""
        while True:
            try:
                # Collect performance metrics
                response_times = []
                error_rates = []
                throughput = []
                
                for service_name, service in self.health_manager.services.items():
                    response_times.append(service.metrics.response_time)
                    # Calculate error rate from circuit breaker data if available
                    if service_name in self.circuit_breakers:
                        cb = self.circuit_breakers[service_name]
                        error_rate = cb.failure_count / max(cb.failure_count + 1, 1)
                        error_rates.append(error_rate)
                
                # Store metrics
                timestamp = time.time()
                self.performance_metrics[timestamp] = {
                    'avg_response_time': sum(response_times) / len(response_times) if response_times else 0,
                    'avg_error_rate': sum(error_rates) / len(error_rates) if error_rates else 0,
                    'system_health': self.health_manager.get_overall_health().value
                }
                
                # Cleanup old metrics (keep last 24 hours)
                cutoff_time = timestamp - (24 * 3600)
                self.performance_metrics = {
                    k: v for k, v in self.performance_metrics.items() if k > cutoff_time
                }
                
                await asyncio.sleep(300)  # Collect every 5 minutes
                
            except Exception as e:
                self.logger.error(f"Performance monitoring error: {e}")
                await asyncio.sleep(60)
    
    async def _generate_reliability_reports(self):
        """Generate periodic reliability reports"""
        while True:
            try:
                await asyncio.sleep(3600)  # Generate hourly reports
                
                # Calculate uptime percentage
                uptime_percentage = self._calculate_uptime_percentage()
                
                # Generate comprehensive report
                report = {
                    'timestamp': datetime.now().isoformat(),
                    'uptime_percentage': uptime_percentage,
                    'target_uptime': self.reliability_target,
                    'meets_sla': uptime_percentage >= self.reliability_target,
                    'health_summary': self.health_manager.get_health_report(),
                    'failover_events': len(self.failover_manager.failover_history),
                    'circuit_breaker_status': {
                        name: cb.state.value 
                        for name, cb in self.circuit_breakers.items()
                    },
                    'performance_summary': self._get_performance_summary()
                }
                
                # Log and store report
                self.logger.info(f"Reliability Report - Uptime: {uptime_percentage:.3f}%")
                
                # Save to file and Redis if available
                await self._save_reliability_report(report)
                
            except Exception as e:
                self.logger.error(f"Reliability reporting error: {e}")
    
    def _calculate_uptime_percentage(self) -> float:
        """Calculate system uptime percentage"""
        if not self.performance_metrics:
            return 100.0
        
        total_checks = len(self.performance_metrics)
        healthy_checks = sum(
            1 for metrics in self.performance_metrics.values()
            if metrics['system_health'] in ['healthy', 'degraded']
        )
        
        return (healthy_checks / total_checks) * 100 if total_checks > 0 else 100.0
    
    def _get_performance_summary(self) -> Dict[str, float]:
        """Get performance metrics summary"""
        if not self.performance_metrics:
            return {}
        
        response_times = [m['avg_response_time'] for m in self.performance_metrics.values()]
        error_rates = [m['avg_error_rate'] for m in self.performance_metrics.values()]
        
        return {
            'avg_response_time': sum(response_times) / len(response_times),
            'max_response_time': max(response_times),
            'avg_error_rate': sum(error_rates) / len(error_rates),
            'max_error_rate': max(error_rates)
        }
    
    async def _save_reliability_report(self, report: Dict[str, Any]):
        """Save reliability report"""
        try:
            # Save to file
            os.makedirs('logs/reliability', exist_ok=True)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'logs/reliability/reliability_report_{timestamp}.json'
            
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2)
            
            # Save to Redis if available
            if self.health_manager.redis_available:
                await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: self.health_manager.redis_client.lpush(
                        'reliability_reports', 
                        json.dumps(report)
                    )
                )
                
                # Keep only last 168 reports (1 week of hourly reports)
                await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: self.health_manager.redis_client.ltrim('reliability_reports', 0, 167)
                )
                
        except Exception as e:
            self.logger.error(f"Failed to save reliability report: {e}")


# Global reliability instance
reliability_orchestrator = ReliabilityOrchestrator()


async def main():
    """Demo of enterprise reliability system"""
    print("=== Enterprise Reliability System Demo ===")
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create circuit breaker for database operations
    db_circuit_breaker = reliability_orchestrator.create_circuit_breaker(
        'database', failure_threshold=3, timeout_seconds=30
    )
    
    @db_circuit_breaker
    async def database_operation():
        # Mock database operation that might fail
        import random
        if random.random() < 0.3:  # 30% failure rate
            raise Exception("Database connection failed")
        return "Database query successful"
    
    # Register backup services
    reliability_orchestrator.failover_manager.register_backup_service(
        'database', ['db1.example.com:5432', 'db2.example.com:5432']
    )
    
    # Test circuit breaker
    for i in range(10):
        try:
            result = await database_operation()
            print(f"Call {i+1}: {result}")
        except Exception as e:
            print(f"Call {i+1}: Failed - {e}")
        await asyncio.sleep(1)
    
    print("\n=== Starting Reliability Monitoring ===")
    
    # Start reliability monitoring (would run indefinitely in production)
    try:
        await asyncio.wait_for(
            reliability_orchestrator.start_reliability_monitoring(), 
            timeout=60  # Run for 1 minute in demo
        )
    except asyncio.TimeoutError:
        print("Demo completed - stopping reliability monitoring")
    
    # Print final health report
    health_report = reliability_orchestrator.health_manager.get_health_report()
    print(f"\nFinal Health Report:")
    print(f"Overall Status: {health_report['overall_status']}")
    print(f"Uptime: {health_report['uptime_seconds']} seconds")


if __name__ == "__main__":
    asyncio.run(main())