"""
fallback_manager.py
Central fallback handler for self-healing ETL system.

Responds to:
- Schema drift
- Anomaly spikes
- Runtime exceptions
- Compliance failure

Triggers:
- Retries
- Isolation of datasets
- Alerts
- Recovery path selection (rules or AI-driven)

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import logging
import shutil
import os
import json
import asyncio
import time
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from enum import Enum
from pathlib import Path
from collections import defaultdict, deque
import pickle

logger = logging.getLogger("FallbackManager")
logging.basicConfig(level=logging.INFO)

FALLBACK_LOG = "data/logs/dev/fallback_events.json"
ISOLATION_DIR = "data/processed/isolation_zone/"

class FallbackStrategy(Enum):
    """Fallback strategy types"""
    RETRY = "retry"
    DEGRADE = "degrade"
    BYPASS = "bypass"
    SUBSTITUTE = "substitute"
    CIRCUIT_BREAK = "circuit_break"
    ADAPTIVE_TIMEOUT = "adaptive_timeout"
    GRACEFUL_DEGRADATION = "graceful_degradation"
    INTELLIGENT_ROUTING = "intelligent_routing"

class FallbackPriority(Enum):
    """Priority levels for fallback actions"""
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4

class IntelligentFallbackManager:
    """Advanced fallback manager with intelligent decision making"""
    
    def __init__(self):
        self.fallback_history = deque(maxlen=1000)
        self.strategy_performance = defaultdict(list)
        self.circuit_breakers = {}
        self.adaptive_timeouts = {}
        self.degradation_levels = {}
        self.fallback_chains = self._initialize_fallback_chains()
        self.load_balancer_state = defaultdict(dict)
        
    def _initialize_fallback_chains(self) -> Dict[str, List[FallbackStrategy]]:
        """Initialize intelligent fallback chains for different scenarios"""
        return {
            'schema_drift': [
                FallbackStrategy.RETRY,
                FallbackStrategy.SUBSTITUTE,
                FallbackStrategy.DEGRADE,
                FallbackStrategy.BYPASS
            ],
            'data_anomaly': [
                FallbackStrategy.CIRCUIT_BREAK,
                FallbackStrategy.SUBSTITUTE,
                FallbackStrategy.GRACEFUL_DEGRADATION
            ],
            'performance_degradation': [
                FallbackStrategy.ADAPTIVE_TIMEOUT,
                FallbackStrategy.INTELLIGENT_ROUTING,
                FallbackStrategy.DEGRADE
            ],
            'component_failure': [
                FallbackStrategy.INTELLIGENT_ROUTING,
                FallbackStrategy.SUBSTITUTE,
                FallbackStrategy.CIRCUIT_BREAK
            ],
            'resource_exhaustion': [
                FallbackStrategy.GRACEFUL_DEGRADATION,
                FallbackStrategy.ADAPTIVE_TIMEOUT,
                FallbackStrategy.BYPASS
            ]
        }

    async def execute_fallback_chain(self, reason: str, details: dict, 
                                     strategies: List[FallbackStrategy], 
                                     context: dict) -> bool:
        """Execute fallback strategies in sequence until one succeeds"""
        
        for i, strategy in enumerate(strategies):
            try:
                logger.info(f"🔄 Executing fallback strategy {i+1}/{len(strategies)}: {strategy.value}")
                
                success = await self._execute_strategy(strategy, reason, details, context)
                
                # Record performance
                self.strategy_performance[f"{reason}_{strategy.value}"].append({
                    'success': success,
                    'timestamp': datetime.now(),
                    'position_in_chain': i
                })
                
                if success:
                    logger.info(f"✅ Fallback strategy succeeded: {strategy.value}")
                    return True
                else:
                    logger.warning(f"❌ Fallback strategy failed: {strategy.value}")
                    
            except Exception as e:
                logger.error(f"💥 Fallback strategy error {strategy.value}: {e}")
                continue
        
        logger.error(f"🚨 All fallback strategies failed for: {reason}")
        return False
    
    async def _execute_strategy(self, strategy: FallbackStrategy, reason: str, 
                               details: dict, context: dict) -> bool:
        """Execute a specific fallback strategy"""
        
        if strategy == FallbackStrategy.RETRY:
            return await self._retry_strategy(reason, details, context)
            
        elif strategy == FallbackStrategy.DEGRADE:
            return await self._degrade_strategy(reason, details, context)
            
        elif strategy == FallbackStrategy.BYPASS:
            return await self._bypass_strategy(reason, details, context)
            
        elif strategy == FallbackStrategy.SUBSTITUTE:
            return await self._substitute_strategy(reason, details, context)
            
        elif strategy == FallbackStrategy.CIRCUIT_BREAK:
            return await self._circuit_break_strategy(reason, details, context)
            
        elif strategy == FallbackStrategy.ADAPTIVE_TIMEOUT:
            return await self._adaptive_timeout_strategy(reason, details, context)
            
        elif strategy == FallbackStrategy.GRACEFUL_DEGRADATION:
            return await self._graceful_degradation_strategy(reason, details, context)
            
        elif strategy == FallbackStrategy.INTELLIGENT_ROUTING:
            return await self._intelligent_routing_strategy(reason, details, context)
        
        return False
    
    async def _retry_strategy(self, reason: str, details: dict, context: dict) -> bool:
        """Intelligent retry with exponential backoff and jitter"""
        max_retries = context.get('max_retries', 3)
        base_delay = context.get('base_delay', 1.0)
        
        for attempt in range(max_retries):
            try:
                # Exponential backoff with jitter
                if attempt > 0:
                    delay = base_delay * (2 ** attempt) + np.random.uniform(0, 1)
                    await asyncio.sleep(delay)
                
                logger.info(f"🔄 Retry attempt {attempt + 1}/{max_retries} for {reason}")
                
                # Simulate retry logic - in real implementation, this would retry the failed operation
                if reason == "schema_drift":
                    return await self._retry_schema_operation(details)
                elif reason == "data_anomaly":
                    return await self._retry_data_processing(details)
                elif reason == "component_failure":
                    return await self._retry_component_restart(details)
                else:
                    # Generic retry
                    await asyncio.sleep(0.5)  # Simulate operation
                    return True
                    
            except Exception as e:
                logger.warning(f"Retry attempt {attempt + 1} failed: {e}")
                continue
        
        return False
    
    async def _degrade_strategy(self, reason: str, details: dict, context: dict) -> bool:
        """Gracefully degrade functionality"""
        try:
            degradation_level = self.degradation_levels.get(reason, 1)
            
            logger.info(f"📉 Applying degradation level {degradation_level} for {reason}")
            
            if reason == "performance_degradation":
                # Reduce processing complexity
                context['batch_size'] = max(100, context.get('batch_size', 1000) // 2)
                context['parallel_workers'] = max(1, context.get('parallel_workers', 4) // 2)
                context['enable_caching'] = False
                
            elif reason == "resource_exhaustion":
                # Switch to lightweight processing
                context['use_simple_algorithms'] = True
                context['reduce_memory_usage'] = True
                context['disable_complex_features'] = True
                
            elif reason == "data_anomaly":
                # Process only clean data
                context['skip_anomalous_records'] = True
                context['apply_data_filtering'] = True
            
            # Increase degradation level for future use
            self.degradation_levels[reason] = min(5, degradation_level + 1)
            
            return True
            
        except Exception as e:
            logger.error(f"Degradation strategy failed: {e}")
            return False
    
    async def _bypass_strategy(self, reason: str, details: dict, context: dict) -> bool:
        """Bypass problematic components or operations"""
        try:
            logger.info(f"🚧 Bypassing problematic operation for {reason}")
            
            # Create bypass configuration
            bypass_config = {
                'timestamp': datetime.now().isoformat(),
                'reason': reason,
                'bypassed_components': [],
                'alternative_path': None
            }
            
            if reason == "component_failure":
                failed_component = details.get('component_name', 'unknown')
                bypass_config['bypassed_components'].append(failed_component)
                bypass_config['alternative_path'] = f"alternative_to_{failed_component}"
                
            elif reason == "schema_drift":
                bypass_config['alternative_path'] = "schema_agnostic_processing"
                
            elif reason == "data_anomaly":
                bypass_config['alternative_path'] = "anomaly_tolerant_processing"
            
            # Save bypass configuration
            bypass_file = Path('data/temp/bypass_config.json')
            bypass_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(bypass_file, 'w') as f:
                json.dump(bypass_config, f, indent=2)
            
            logger.info(f"✅ Bypass configuration saved: {bypass_file}")
            return True
            
        except Exception as e:
            logger.error(f"Bypass strategy failed: {e}")
            return False
    
    async def _substitute_strategy(self, reason: str, details: dict, context: dict) -> bool:
        """Substitute with alternative implementations or data"""
        try:
            logger.info(f"🔄 Applying substitution strategy for {reason}")
            
            if reason == "schema_drift":
                # Use backup schema or generate synthetic schema
                return await self._substitute_schema(details)
                
            elif reason == "data_anomaly":
                # Substitute anomalous data with interpolated values
                return await self._substitute_anomalous_data(details)
                
            elif reason == "component_failure":
                # Use alternative component implementation
                return await self._substitute_component(details)
                
            else:
                # Generic substitution with cached/backup data
                return await self._substitute_with_backup(details)
            
        except Exception as e:
            logger.error(f"Substitution strategy failed: {e}")
            return False
    
    async def _circuit_break_strategy(self, reason: str, details: dict, context: dict) -> bool:
        """Implement circuit breaker pattern"""
        try:
            component_id = details.get('component_name', reason)
            
            # Initialize circuit breaker if not exists
            if component_id not in self.circuit_breakers:
                self.circuit_breakers[component_id] = {
                    'state': 'closed',  # closed, open, half_open
                    'failure_count': 0,
                    'failure_threshold': 5,
                    'timeout_duration': 60,
                    'last_failure_time': None,
                    'success_count': 0,
                    'success_threshold': 3
                }
            
            breaker = self.circuit_breakers[component_id]
            current_time = time.time()
            
            # Update failure count
            breaker['failure_count'] += 1
            breaker['last_failure_time'] = current_time
            
            # Open circuit if threshold exceeded
            if breaker['failure_count'] >= breaker['failure_threshold']:
                breaker['state'] = 'open'
                logger.warning(f"🔴 Circuit breaker OPENED for {component_id}")
                
                # Schedule automatic recovery attempt
                asyncio.create_task(self._schedule_circuit_recovery(component_id))
                
            return True
            
        except Exception as e:
            logger.error(f"Circuit breaker strategy failed: {e}")
            return False
    
    async def _adaptive_timeout_strategy(self, reason: str, details: dict, context: dict) -> bool:
        """Implement adaptive timeout based on historical performance"""
        try:
            operation_type = details.get('operation_type', reason)
            
            # Get historical performance data
            if operation_type not in self.adaptive_timeouts:
                self.adaptive_timeouts[operation_type] = {
                    'base_timeout': 30.0,
                    'performance_history': deque(maxlen=50),
                    'current_multiplier': 1.0
                }
            
            timeout_config = self.adaptive_timeouts[operation_type]
            
            # Calculate adaptive timeout based on recent performance
            if timeout_config['performance_history']:
                avg_duration = np.mean(timeout_config['performance_history'])
                std_duration = np.std(timeout_config['performance_history'])
                
                # Set timeout to mean + 2 * std deviation
                adaptive_timeout = avg_duration + 2 * std_duration
                timeout_config['current_multiplier'] = adaptive_timeout / timeout_config['base_timeout']
            
            logger.info(f"⏱️ Adaptive timeout set for {operation_type}: {timeout_config['current_multiplier']:.2f}x base")
            
            # Apply timeout to context
            context['timeout'] = timeout_config['base_timeout'] * timeout_config['current_multiplier']
            
            return True
            
        except Exception as e:
            logger.error(f"Adaptive timeout strategy failed: {e}")
            return False
    
    async def _graceful_degradation_strategy(self, reason: str, details: dict, context: dict) -> bool:
        """Implement graceful degradation with multiple fallback levels"""
        try:
            degradation_levels = {
                1: {'quality': 'high', 'speed': 'normal', 'features': 'full'},
                2: {'quality': 'medium', 'speed': 'fast', 'features': 'core'},
                3: {'quality': 'low', 'speed': 'very_fast', 'features': 'minimal'},
                4: {'quality': 'basic', 'speed': 'maximum', 'features': 'emergency'}
            }
            
            current_level = self.degradation_levels.get(reason, 1)
            
            if current_level <= 4:
                config = degradation_levels[current_level]
                
                logger.info(f"📊 Graceful degradation level {current_level}: {config}")
                
                # Apply degradation settings
                context.update({
                    'processing_quality': config['quality'],
                    'processing_speed': config['speed'],
                    'enabled_features': config['features'],
                    'degradation_level': current_level
                })
                
                # Increase degradation level for next time
                self.degradation_levels[reason] = current_level + 1
                
                return True
            else:
                logger.error(f"Maximum degradation level reached for {reason}")
                return False
                
        except Exception as e:
            logger.error(f"Graceful degradation strategy failed: {e}")
            return False
    
    async def _intelligent_routing_strategy(self, reason: str, details: dict, context: dict) -> bool:
        """Implement intelligent routing to alternative processing paths"""
        try:
            # Define routing alternatives based on reason
            routing_alternatives = {
                'component_failure': ['backup_component', 'alternative_algorithm', 'manual_processing'],
                'performance_degradation': ['high_performance_node', 'distributed_processing', 'caching_layer'],
                'resource_exhaustion': ['resource_efficient_path', 'batch_processing', 'queued_processing'],
                'data_anomaly': ['anomaly_tolerant_processing', 'filtered_processing', 'statistical_processing']
            }
            
            alternatives = routing_alternatives.get(reason, ['default_alternative'])
            
            # Select best alternative based on current system state
            selected_route = await self._select_optimal_route(alternatives, context)
            
            if selected_route:
                logger.info(f"🛣️ Intelligent routing: {reason} → {selected_route}")
                
                # Update load balancer state
                self.load_balancer_state[reason] = {
                    'selected_route': selected_route,
                    'timestamp': datetime.now(),
                    'alternatives_considered': alternatives
                }
                
                # Apply routing configuration
                context['routing_path'] = selected_route
                context['original_reason'] = reason
                
                return True
            else:
                logger.error(f"No suitable routing alternative found for {reason}")
                return False
                
        except Exception as e:
            logger.error(f"Intelligent routing strategy failed: {e}")
            return False
    
    async def _select_optimal_route(self, alternatives: List[str], context: dict) -> Optional[str]:
        """Select optimal route based on system state and historical performance"""
        try:
            # Simple scoring based on historical success rates
            route_scores = {}
            
            for alternative in alternatives:
                # Check historical performance
                historical_performance = self.strategy_performance.get(alternative, [])
                
                if historical_performance:
                    success_rate = sum(1 for p in historical_performance if p['success']) / len(historical_performance)
                    avg_response_time = np.mean([p.get('response_time', 1.0) for p in historical_performance])
                    
                    # Score based on success rate and response time (higher is better)
                    score = success_rate * 0.7 + (1.0 / max(avg_response_time, 0.1)) * 0.3
                else:
                    # Default score for untested alternatives
                    score = 0.5
                
                route_scores[alternative] = score
            
            # Select route with highest score
            if route_scores:
                best_route = max(route_scores.items(), key=lambda x: x[1])[0]
                return best_route
            
            return alternatives[0] if alternatives else None
            
        except Exception as e:
            logger.error(f"Route selection failed: {e}")
            return None
    
    async def _schedule_circuit_recovery(self, component_id: str):
        """Schedule automatic circuit breaker recovery attempt"""
        try:
            breaker = self.circuit_breakers[component_id]
            await asyncio.sleep(breaker['timeout_duration'])
            
            # Attempt to half-open the circuit
            breaker['state'] = 'half_open'
            logger.info(f"🟡 Circuit breaker HALF-OPEN for {component_id}")
            
            # Test the component (simplified)
            test_success = await self._test_component_health(component_id)
            
            if test_success:
                breaker['state'] = 'closed'
                breaker['failure_count'] = 0
                breaker['success_count'] += 1
                logger.info(f"🟢 Circuit breaker CLOSED for {component_id}")
            else:
                breaker['state'] = 'open'
                logger.warning(f"🔴 Circuit breaker remains OPEN for {component_id}")
                
        except Exception as e:
            logger.error(f"Circuit recovery scheduling failed: {e}")
    
    async def _test_component_health(self, component_id: str) -> bool:
        """Test component health for circuit breaker recovery"""
        try:
            # Simulate component health check
            await asyncio.sleep(0.1)
            # In real implementation, this would test the actual component
            return np.random.random() > 0.3  # 70% success rate for demo
            
        except Exception as e:
            logger.error(f"Component health test failed: {e}")
            return False
    
    # Helper methods for specific substitution strategies
    async def _retry_schema_operation(self, details: dict) -> bool:
        """Retry schema-related operation"""
        try:
            # Simulate schema operation retry
            await asyncio.sleep(0.5)
            return True
        except Exception:
            return False
    
    async def _retry_data_processing(self, details: dict) -> bool:
        """Retry data processing operation"""
        try:
            # Simulate data processing retry
            await asyncio.sleep(0.3)
            return True
        except Exception:
            return False
    
    async def _retry_component_restart(self, details: dict) -> bool:
        """Retry component restart"""
        try:
            # Simulate component restart
            await asyncio.sleep(1.0)
            return True
        except Exception:
            return False
    
    async def _substitute_schema(self, details: dict) -> bool:
        """Substitute schema with backup or generated schema"""
        try:
            logger.info("🔄 Substituting schema with backup")
            # Implementation would handle schema substitution
            return True
        except Exception:
            return False
    
    async def _substitute_anomalous_data(self, details: dict) -> bool:
        """Substitute anomalous data points"""
        try:
            logger.info("🔄 Substituting anomalous data")
            # Implementation would handle data substitution
            return True
        except Exception:
            return False
    
    async def _substitute_component(self, details: dict) -> bool:
        """Substitute failed component with alternative"""
        try:
            logger.info("🔄 Substituting failed component")
            # Implementation would handle component substitution
            return True
        except Exception:
            return False
    
    async def _substitute_with_backup(self, details: dict) -> bool:
        """Substitute with backup data/configuration"""
        try:
            logger.info("🔄 Substituting with backup data")
            # Implementation would handle backup substitution
            return True
        except Exception:
            return False
    
    def get_fallback_analytics(self) -> Dict[str, Any]:
        """Get comprehensive fallback analytics"""
        return {
            'total_fallbacks': len(self.fallback_history),
            'strategy_performance': dict(self.strategy_performance),
            'circuit_breaker_states': self.circuit_breakers,
            'degradation_levels': self.degradation_levels,
            'adaptive_timeouts': {k: v['current_multiplier'] for k, v in self.adaptive_timeouts.items()},
            'recent_fallbacks': list(self.fallback_history)[-10:]
        }

# Global intelligent fallback manager instance
intelligent_fallback = IntelligentFallbackManager()

def isolate_corrupted_data(source_path: str, reason: str):
    """
    Copies problematic data to isolation zone with tagging.
    """
    os.makedirs(ISOLATION_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    basename = os.path.basename(source_path)
    destination = os.path.join(ISOLATION_DIR, f"{reason}_{timestamp}_{basename}")
    shutil.copy2(source_path, destination)
    logger.info(f"📦 Isolated corrupted file: {destination}")

def log_fallback(reason: str, details: dict):
    """
    Appends fallback events to audit log.
    """
    os.makedirs(os.path.dirname(FALLBACK_LOG), exist_ok=True)
    event = {
        "timestamp": str(datetime.now()),
        "reason": reason,
        "details": details
    }
    history = []
    if os.path.exists(FALLBACK_LOG):
        with open(FALLBACK_LOG, "r") as f:
            history = json.load(f)

    history.append(event)
    with open(FALLBACK_LOG, "w") as f:
        json.dump(history, f, indent=2)

    logger.warning(f"🚨 Fallback triggered → Reason: {reason}")
    
    # Add to intelligent fallback manager's history
    intelligent_fallback.fallback_history.append({
        'timestamp': datetime.now(),
        'reason': reason,
        'details': details
    })

# Advanced fallback decorators
def fallback_on_failure(strategies: List[FallbackStrategy] = None, max_retries: int = 3):
    """Decorator to automatically apply fallback strategies on function failure"""
    def decorator(func):
        async def async_wrapper(*args, **kwargs):
            fallback_strategies = strategies or [FallbackStrategy.RETRY, FallbackStrategy.DEGRADE]
            
            for attempt in range(max_retries):
                try:
                    if asyncio.iscoroutinefunction(func):
                        return await func(*args, **kwargs)
                    else:
                        return func(*args, **kwargs)
                except Exception as e:
                    logger.warning(f"Function {func.__name__} failed (attempt {attempt + 1}): {e}")
                    
                    if attempt < max_retries - 1:
                        # Apply fallback strategies
                        success = await intelligent_fallback.execute_fallback_chain(
                            f"function_failure_{func.__name__}",
                            {'error': str(e), 'attempt': attempt + 1},
                            fallback_strategies,
                            {'function_name': func.__name__}
                        )
                        
                        if not success:
                            continue
                    else:
                        # Last attempt failed
                        logger.error(f"All fallback attempts failed for {func.__name__}")
                        raise
            
            return None
        
        def sync_wrapper(*args, **kwargs):
            return asyncio.run(async_wrapper(*args, **kwargs))
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator

def circuit_breaker(failure_threshold: int = 5, timeout_duration: int = 60):
    """Decorator to implement circuit breaker pattern"""
    def decorator(func):
        component_id = f"circuit_{func.__name__}"
        
        if component_id not in intelligent_fallback.circuit_breakers:
            intelligent_fallback.circuit_breakers[component_id] = {
                'state': 'closed',
                'failure_count': 0,
                'failure_threshold': failure_threshold,
                'timeout_duration': timeout_duration,
                'last_failure_time': None
            }
        
        async def async_wrapper(*args, **kwargs):
            breaker = intelligent_fallback.circuit_breakers[component_id]
            current_time = time.time()
            
            # Check circuit state
            if breaker['state'] == 'open':
                if current_time - breaker['last_failure_time'] > breaker['timeout_duration']:
                    breaker['state'] = 'half_open'
                else:
                    raise Exception(f"Circuit breaker OPEN for {func.__name__}")
            
            try:
                if asyncio.iscoroutinefunction(func):
                    result = await func(*args, **kwargs)
                else:
                    result = func(*args, **kwargs)
                
                # Success - reset failure count
                if breaker['state'] == 'half_open':
                    breaker['state'] = 'closed'
                breaker['failure_count'] = 0
                
                return result
                
            except Exception as e:
                breaker['failure_count'] += 1
                breaker['last_failure_time'] = current_time
                
                if breaker['failure_count'] >= breaker['failure_threshold']:
                    breaker['state'] = 'open'
                    logger.error(f"Circuit breaker OPENED for {func.__name__}")
                
                raise
        
        def sync_wrapper(*args, **kwargs):
            return asyncio.run(async_wrapper(*args, **kwargs))
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator

async def intelligent_fallback(reason: str, details: dict, context: Optional[Dict[str, Any]] = None) -> bool:
    """
    Intelligent fallback handler with adaptive strategies
    """
    logger.info(f"🧠 Triggering intelligent fallback for: {reason}")
    
    # Get appropriate fallback chain
    fallback_chain = intelligent_fallback.fallback_chains.get(reason, [
        FallbackStrategy.RETRY,
        FallbackStrategy.DEGRADE,
        FallbackStrategy.BYPASS
    ])
    
    # Execute fallback chain
    success = await intelligent_fallback.execute_fallback_chain(
        reason, details, fallback_chain, context or {}
    )
    
    # Log the outcome
    log_fallback(reason, {
        **details,
        'success': success,
        'strategies_attempted': [s.value for s in fallback_chain]
    })
    
    return success

def trigger_fallback(reason: str, details: dict):
    """
    Legacy fallback handler - maintained for backward compatibility
    """
    log_fallback(reason, details)

    if reason == "schema_drift":
        isolate_corrupted_data("data/raw/sample_schema.csv", reason)

    elif reason == "data_anomaly":
        isolate_corrupted_data("data/raw/sample_tabular.csv", reason)

    elif reason == "orchestrator_exception":
        logger.info("🤖 Exception recovery: retrying next scheduled run.")

    elif reason == "compliance_violation":
        isolate_corrupted_data("data/raw/sample_tabular.csv", reason)

    else:
        logger.warning(f"⚠️ Unknown fallback reason '{reason}' — no action taken.")
