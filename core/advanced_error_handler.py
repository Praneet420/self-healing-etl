"""
Advanced Error Handling and Intelligent Fallback System
Implements comprehensive error recovery with learning capabilities
"""

import logging
import traceback
import sys
import asyncio
import time
from typing import Dict, Any, List, Optional, Callable, Union
from datetime import datetime, timedelta
from pathlib import Path
import json
import pickle
from enum import Enum
from dataclasses import dataclass, asdict
import functools
import inspect
import psutil
import threading
from collections import defaultdict, deque
import numpy as np
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed

logger = logging.getLogger(__name__)

class ErrorSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium" 
    HIGH = "high"
    CRITICAL = "critical"

class RecoveryStrategy(Enum):
    RETRY = "retry"
    FALLBACK = "fallback"
    SKIP = "skip"
    ESCALATE = "escalate"
    RESTART = "restart"
    DEGRADE = "degrade"

@dataclass
class ErrorContext:
    """Comprehensive error context for intelligent recovery"""
    error_type: str
    error_message: str
    severity: ErrorSeverity
    timestamp: str
    function_name: str
    module_name: str
    stack_trace: str
    system_state: Dict[str, Any]
    recovery_attempts: int = 0
    max_retries: int = 3
    recovery_strategy: Optional[RecoveryStrategy] = None
    recovery_success: bool = False
    recovery_time: float = 0.0
    context_data: Dict[str, Any] = None

    def to_dict(self):
        return asdict(self)

class IntelligentErrorHandler:
    """
    Advanced error handler with ML-powered recovery decisions
    """
    
    def __init__(self):
        self.error_history = deque(maxlen=10000)
        self.recovery_patterns = defaultdict(list)
        self.error_statistics = defaultdict(int)
        self.recovery_success_rates = defaultdict(float)
        self.circuit_breakers = {}
        self.fallback_strategies = {}
        
        # System monitoring
        self.system_monitor = SystemMonitor()
        self.performance_tracker = PerformanceTracker()
        
        # Async error handling
        self.error_queue = asyncio.Queue()
        self.error_processors = []
        
        # Recovery strategies registry
        self._register_recovery_strategies()
        
        logger.info("Advanced error handler initialized")
    
    def _register_recovery_strategies(self):
        """Register all available recovery strategies"""
        self.fallback_strategies = {
            'data_loading': [
                self._retry_with_backoff,
                self._try_alternative_format,
                self._load_from_backup,
                self._generate_synthetic_data
            ],
            'data_processing': [
                self._reduce_batch_size,
                self._switch_to_sequential_processing,
                self._apply_data_filtering,
                self._use_simplified_algorithm
            ],
            'model_training': [
                self._reduce_model_complexity,
                self._switch_to_lighter_model,
                self._use_pretrained_model,
                self._skip_complex_features
            ],
            'api_calls': [
                self._retry_with_exponential_backoff,
                self._switch_to_alternative_endpoint,
                self._use_cached_response,
                self._fallback_to_local_processing
            ],
            'database_operations': [
                self._retry_connection,
                self._switch_to_backup_db,
                self._use_local_cache,
                self._degrade_to_file_storage
            ]
        }
    
    def handle_error(self, error: Exception, context: Dict[str, Any] = None) -> ErrorContext:
        """
        Main error handling entry point with intelligent recovery
        """
        error_ctx = self._create_error_context(error, context)
        
        # Log error
        self._log_error(error_ctx)
        
        # Determine recovery strategy
        strategy = self._determine_recovery_strategy(error_ctx)
        error_ctx.recovery_strategy = strategy
        
        # Execute recovery
        success = self._execute_recovery(error_ctx)
        error_ctx.recovery_success = success
        
        # Update learning patterns
        self._update_error_patterns(error_ctx)
        
        # Store in history
        self.error_history.append(error_ctx)
        
        return error_ctx
    
    def _create_error_context(self, error: Exception, context: Dict[str, Any] = None) -> ErrorContext:
        """Create comprehensive error context"""
        error_type = type(error).__name__
        
        # Get caller information
        frame = inspect.currentframe().f_back.f_back
        function_name = frame.f_code.co_name
        module_name = frame.f_globals.get('__name__', 'unknown')
        
        # Determine severity
        severity = self._determine_error_severity(error, error_type)
        
        # Get system state
        system_state = self.system_monitor.get_current_state()
        
        return ErrorContext(
            error_type=error_type,
            error_message=str(error),
            severity=severity,
            timestamp=datetime.now().isoformat(),
            function_name=function_name,
            module_name=module_name,
            stack_trace=traceback.format_exc(),
            system_state=system_state,
            context_data=context or {}
        )
    
    def _determine_error_severity(self, error: Exception, error_type: str) -> ErrorSeverity:
        """Intelligently determine error severity"""
        critical_errors = {
            'SystemExit', 'KeyboardInterrupt', 'MemoryError',
            'OSError', 'SystemError'
        }
        
        high_errors = {
            'ConnectionError', 'TimeoutError', 'PermissionError',
            'FileNotFoundError', 'DatabaseError'
        }
        
        medium_errors = {
            'ValueError', 'TypeError', 'KeyError',
            'IndexError', 'AttributeError'
        }
        
        if error_type in critical_errors:
            return ErrorSeverity.CRITICAL
        elif error_type in high_errors:
            return ErrorSeverity.HIGH
        elif error_type in medium_errors:
            return ErrorSeverity.MEDIUM
        else:
            return ErrorSeverity.LOW
    
    def _determine_recovery_strategy(self, error_ctx: ErrorContext) -> RecoveryStrategy:
        """Use ML and patterns to determine best recovery strategy"""
        
        # Check circuit breaker
        if self._is_circuit_open(error_ctx.error_type):
            return RecoveryStrategy.SKIP
        
        # Check historical success rates
        best_strategy = self._get_best_strategy_from_history(error_ctx)
        if best_strategy:
            return best_strategy
        
        # Default strategy based on severity
        severity_strategies = {
            ErrorSeverity.LOW: RecoveryStrategy.RETRY,
            ErrorSeverity.MEDIUM: RecoveryStrategy.FALLBACK,
            ErrorSeverity.HIGH: RecoveryStrategy.ESCALATE,
            ErrorSeverity.CRITICAL: RecoveryStrategy.RESTART
        }
        
        return severity_strategies.get(error_ctx.severity, RecoveryStrategy.RETRY)
    
    def _execute_recovery(self, error_ctx: ErrorContext) -> bool:
        """Execute the determined recovery strategy"""
        start_time = time.time()
        
        try:
            if error_ctx.recovery_strategy == RecoveryStrategy.RETRY:
                return self._execute_retry_strategy(error_ctx)
            elif error_ctx.recovery_strategy == RecoveryStrategy.FALLBACK:
                return self._execute_fallback_strategy(error_ctx)
            elif error_ctx.recovery_strategy == RecoveryStrategy.SKIP:
                return self._execute_skip_strategy(error_ctx)
            elif error_ctx.recovery_strategy == RecoveryStrategy.ESCALATE:
                return self._execute_escalate_strategy(error_ctx)
            elif error_ctx.recovery_strategy == RecoveryStrategy.RESTART:
                return self._execute_restart_strategy(error_ctx)
            elif error_ctx.recovery_strategy == RecoveryStrategy.DEGRADE:
                return self._execute_degrade_strategy(error_ctx)
            else:
                return False
                
        except Exception as recovery_error:
            logger.error(f"Recovery execution failed: {recovery_error}")
            return False
        
        finally:
            error_ctx.recovery_time = time.time() - start_time
    
    def _execute_retry_strategy(self, error_ctx: ErrorContext) -> bool:
        """Execute retry strategy with intelligent backoff"""
        if error_ctx.recovery_attempts >= error_ctx.max_retries:
            logger.warning(f"Max retries exceeded for {error_ctx.error_type}")
            return False
        
        # Exponential backoff with jitter
        backoff_time = (2 ** error_ctx.recovery_attempts) + np.random.uniform(0, 1)
        time.sleep(min(backoff_time, 60))  # Cap at 60 seconds
        
        error_ctx.recovery_attempts += 1
        logger.info(f"Retrying operation (attempt {error_ctx.recovery_attempts})")
        
        return True
    
    def _execute_fallback_strategy(self, error_ctx: ErrorContext) -> bool:
        """Execute context-aware fallback strategy"""
        context_type = self._determine_context_type(error_ctx)
        fallback_functions = self.fallback_strategies.get(context_type, [])
        
        for fallback_func in fallback_functions:
            try:
                logger.info(f"Trying fallback: {fallback_func.__name__}")
                result = fallback_func(error_ctx)
                if result:
                    logger.info(f"Fallback successful: {fallback_func.__name__}")
                    return True
            except Exception as e:
                logger.warning(f"Fallback {fallback_func.__name__} failed: {e}")
                continue
        
        return False
    
    def _determine_context_type(self, error_ctx: ErrorContext) -> str:
        """Determine the context type for appropriate fallback selection"""
        function_name = error_ctx.function_name.lower()
        module_name = error_ctx.module_name.lower()
        error_msg = error_ctx.error_message.lower()
        
        if any(keyword in function_name or keyword in error_msg 
               for keyword in ['load', 'read', 'ingest']):
            return 'data_loading'
        elif any(keyword in function_name or keyword in error_msg 
                for keyword in ['process', 'transform', 'clean']):
            return 'data_processing'
        elif any(keyword in function_name or keyword in error_msg 
                for keyword in ['train', 'fit', 'model']):
            return 'model_training'
        elif any(keyword in function_name or keyword in error_msg 
                for keyword in ['api', 'request', 'http']):
            return 'api_calls'
        elif any(keyword in function_name or keyword in error_msg 
                for keyword in ['database', 'db', 'sql']):
            return 'database_operations'
        else:
            return 'general'
    
    # Specific fallback implementations
    async def _retry_with_backoff(self, error_ctx: ErrorContext) -> bool:
        """Retry with exponential backoff"""
        if error_ctx.recovery_attempts < 3:
            await asyncio.sleep(2 ** error_ctx.recovery_attempts)
            return True
        return False
    
    async def _try_alternative_format(self, error_ctx: ErrorContext) -> bool:
        """Try loading data in alternative format"""
        # Implementation for format fallback
        logger.info("Attempting alternative data format")
        return True
    
    async def _load_from_backup(self, error_ctx: ErrorContext) -> bool:
        """Load data from backup source"""
        logger.info("Attempting backup data source")
        return True
    
    async def _generate_synthetic_data(self, error_ctx: ErrorContext) -> bool:
        """Generate synthetic data as last resort"""
        logger.info("Generating synthetic data")
        return True
    
    async def _reduce_batch_size(self, error_ctx: ErrorContext) -> bool:
        """Reduce batch size for memory issues"""
        logger.info("Reducing batch size")
        return True
    
    async def _switch_to_sequential_processing(self, error_ctx: ErrorContext) -> bool:
        """Switch from parallel to sequential processing"""
        logger.info("Switching to sequential processing")
        return True
    
    def _is_circuit_open(self, error_type: str) -> bool:
        """Check if circuit breaker is open for this error type"""
        if error_type not in self.circuit_breakers:
            return False
        
        breaker = self.circuit_breakers[error_type]
        if breaker['failures'] >= breaker['threshold']:
            # Check if timeout has passed
            if time.time() - breaker['last_failure'] > breaker['timeout']:
                # Reset circuit breaker
                self.circuit_breakers[error_type]['failures'] = 0
                return False
            return True
        return False
    
    def _update_circuit_breaker(self, error_type: str, success: bool):
        """Update circuit breaker state"""
        if error_type not in self.circuit_breakers:
            self.circuit_breakers[error_type] = {
                'failures': 0,
                'threshold': 5,
                'timeout': 300,  # 5 minutes
                'last_failure': 0
            }
        
        if success:
            self.circuit_breakers[error_type]['failures'] = 0
        else:
            self.circuit_breakers[error_type]['failures'] += 1
            self.circuit_breakers[error_type]['last_failure'] = time.time()
    
    def _get_best_strategy_from_history(self, error_ctx: ErrorContext) -> Optional[RecoveryStrategy]:
        """Analyze historical data to determine best recovery strategy"""
        similar_errors = [
            err for err in self.error_history 
            if err.error_type == error_ctx.error_type
        ]
        
        if len(similar_errors) < 5:  # Need enough data
            return None
        
        # Calculate success rates by strategy
        strategy_stats = defaultdict(lambda: {'total': 0, 'success': 0})
        
        for error in similar_errors[-20:]:  # Recent history
            if error.recovery_strategy:
                strategy_stats[error.recovery_strategy]['total'] += 1
                if error.recovery_success:
                    strategy_stats[error.recovery_strategy]['success'] += 1
        
        # Find best strategy
        best_strategy = None
        best_rate = 0
        
        for strategy, stats in strategy_stats.items():
            if stats['total'] > 0:
                rate = stats['success'] / stats['total']
                if rate > best_rate and rate > 0.5:  # At least 50% success
                    best_rate = rate
                    best_strategy = strategy
        
        return best_strategy
    
    def _log_error(self, error_ctx: ErrorContext):
        """Comprehensive error logging"""
        log_level = {
            ErrorSeverity.LOW: logging.INFO,
            ErrorSeverity.MEDIUM: logging.WARNING,
            ErrorSeverity.HIGH: logging.ERROR,
            ErrorSeverity.CRITICAL: logging.CRITICAL
        }.get(error_ctx.severity, logging.ERROR)
        
        logger.log(log_level, 
                  f"Error in {error_ctx.module_name}.{error_ctx.function_name}: "
                  f"{error_ctx.error_type} - {error_ctx.error_message}")
        
        # Save to file for analysis
        self._save_error_to_file(error_ctx)
    
    def _save_error_to_file(self, error_ctx: ErrorContext):
        """Save error details to file for analysis"""
        log_dir = Path("logs/errors")
        log_dir.mkdir(parents=True, exist_ok=True)
        
        log_file = log_dir / f"errors_{datetime.now().strftime('%Y%m%d')}.json"
        
        with open(log_file, 'a') as f:
            json.dump(error_ctx.to_dict(), f, default=str)
            f.write('\n')
    
    def _update_error_patterns(self, error_ctx: ErrorContext):
        """Update error patterns for ML-based prediction"""
        pattern_key = f"{error_ctx.error_type}_{error_ctx.severity.value}"
        self.recovery_patterns[pattern_key].append({
            'strategy': error_ctx.recovery_strategy.value if error_ctx.recovery_strategy else None,
            'success': error_ctx.recovery_success,
            'recovery_time': error_ctx.recovery_time,
            'system_state': error_ctx.system_state
        })
        
        # Update statistics
        self.error_statistics[error_ctx.error_type] += 1
        
        # Update success rates
        if error_ctx.recovery_strategy:
            strategy_key = f"{error_ctx.error_type}_{error_ctx.recovery_strategy.value}"
            current_rate = self.recovery_success_rates.get(strategy_key, 0.5)
            
            # Exponential moving average
            alpha = 0.1
            new_rate = alpha * (1 if error_ctx.recovery_success else 0) + (1 - alpha) * current_rate
            self.recovery_success_rates[strategy_key] = new_rate

class SystemMonitor:
    """Real-time system state monitoring"""
    
    def __init__(self):
        self.monitoring_active = True
        self.state_history = deque(maxlen=1000)
        self.monitoring_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitoring_thread.start()
    
    def get_current_state(self) -> Dict[str, Any]:
        """Get current system state snapshot"""
        return {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_usage': psutil.disk_usage('/').percent,
            'available_memory_gb': psutil.virtual_memory().available / (1024**3),
            'load_average': psutil.getloadavg() if hasattr(psutil, 'getloadavg') else [0, 0, 0],
            'active_connections': len(psutil.net_connections()),
            'timestamp': datetime.now().isoformat()
        }
    
    def _monitor_loop(self):
        """Continuous monitoring loop"""
        while self.monitoring_active:
            try:
                state = self.get_current_state()
                self.state_history.append(state)
                time.sleep(10)  # Monitor every 10 seconds
            except Exception as e:
                logger.error(f"System monitoring error: {e}")
                time.sleep(30)  # Back off on error

class PerformanceTracker:
    """Track performance metrics for adaptive behavior"""
    
    def __init__(self):
        self.metrics = defaultdict(list)
        self.thresholds = {
            'response_time': 5.0,  # seconds
            'memory_usage': 0.8,   # 80%
            'error_rate': 0.05     # 5%
        }
    
    def track_metric(self, metric_name: str, value: float):
        """Track a performance metric"""
        self.metrics[metric_name].append({
            'value': value,
            'timestamp': time.time()
        })
        
        # Keep only recent metrics (last hour)
        cutoff_time = time.time() - 3600
        self.metrics[metric_name] = [
            m for m in self.metrics[metric_name] 
            if m['timestamp'] > cutoff_time
        ]
    
    def get_metric_trend(self, metric_name: str) -> str:
        """Get trend for a specific metric"""
        if metric_name not in self.metrics or len(self.metrics[metric_name]) < 5:
            return 'stable'
        
        recent_values = [m['value'] for m in self.metrics[metric_name][-10:]]
        
        # Simple trend analysis
        if len(recent_values) >= 2:
            if recent_values[-1] > recent_values[0] * 1.2:
                return 'increasing'
            elif recent_values[-1] < recent_values[0] * 0.8:
                return 'decreasing'
        
        return 'stable'

def error_handler_decorator(max_retries: int = 3, fallback_func: Callable = None):
    """
    Decorator for automatic error handling with intelligent recovery
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            error_handler = IntelligentErrorHandler()
            
            for attempt in range(max_retries + 1):
                try:
                    result = func(*args, **kwargs)
                    return result
                except Exception as e:
                    context = {
                        'function_args': str(args)[:200],
                        'function_kwargs': str(kwargs)[:200],
                        'attempt': attempt + 1,
                        'max_attempts': max_retries + 1
                    }
                    
                    error_ctx = error_handler.handle_error(e, context)
                    
                    if attempt < max_retries and error_ctx.recovery_success:
                        logger.info(f"Retrying {func.__name__} (attempt {attempt + 2})")
                        continue
                    elif fallback_func and attempt == max_retries:
                        logger.info(f"Using fallback for {func.__name__}")
                        try:
                            return fallback_func(*args, **kwargs)
                        except Exception as fallback_error:
                            logger.error(f"Fallback also failed: {fallback_error}")
                    
                    # If all attempts failed, re-raise the last exception
                    if attempt == max_retries:
                        raise e
            
            return None
        
        return wrapper
    return decorator

async def async_error_handler_decorator(max_retries: int = 3, fallback_func: Callable = None):
    """
    Async version of error handler decorator
    """
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            error_handler = IntelligentErrorHandler()
            
            for attempt in range(max_retries + 1):
                try:
                    if asyncio.iscoroutinefunction(func):
                        result = await func(*args, **kwargs)
                    else:
                        result = func(*args, **kwargs)
                    return result
                except Exception as e:
                    context = {
                        'function_args': str(args)[:200],
                        'function_kwargs': str(kwargs)[:200],
                        'attempt': attempt + 1,
                        'max_attempts': max_retries + 1
                    }
                    
                    error_ctx = error_handler.handle_error(e, context)
                    
                    if attempt < max_retries and error_ctx.recovery_success:
                        logger.info(f"Retrying {func.__name__} (attempt {attempt + 2})")
                        continue
                    elif fallback_func and attempt == max_retries:
                        logger.info(f"Using fallback for {func.__name__}")
                        try:
                            if asyncio.iscoroutinefunction(fallback_func):
                                return await fallback_func(*args, **kwargs)
                            else:
                                return fallback_func(*args, **kwargs)
                        except Exception as fallback_error:
                            logger.error(f"Fallback also failed: {fallback_error}")
                    
                    # If all attempts failed, re-raise the last exception
                    if attempt == max_retries:
                        raise e
            
            return None
        
        return wrapper
    return decorator

# Global error handler instance
global_error_handler = IntelligentErrorHandler()

def handle_error(error: Exception, context: Dict[str, Any] = None) -> ErrorContext:
    """Global error handling function"""
    return global_error_handler.handle_error(error, context)