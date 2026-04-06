"""
Enhanced Modular Framework for Plug-and-Play Components
Enables dynamic loading, configuration, and management of pipeline components
"""

import logging
import importlib
import inspect
import asyncio
from typing import Dict, Any, List, Optional, Type, Union, Callable
from pathlib import Path
import json
from datetime import datetime
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import sys
from concurrent.futures import ThreadPoolExecutor
import traceback
from enum import Enum

logger = logging.getLogger(__name__)

class ComponentType(Enum):
    DATA_SOURCE = "data_source"
    DATA_PROCESSOR = "data_processor"
    ANOMALY_DETECTOR = "anomaly_detector"
    SCHEMA_HANDLER = "schema_handler"
    OUTPUT_SINK = "output_sink"
    MONITOR = "monitor"
    RECOVERY_HANDLER = "recovery_handler"
    SCHEDULER = "scheduler"

class ComponentStatus(Enum):
    INACTIVE = "inactive"
    INITIALIZING = "initializing"
    ACTIVE = "active"
    ERROR = "error"
    DISABLED = "disabled"

@dataclass
class ComponentMetadata:
    """Metadata for pipeline components"""
    name: str
    component_type: ComponentType
    version: str
    author: str
    description: str
    requirements: List[str] = field(default_factory=list)
    config_schema: Dict[str, Any] = field(default_factory=dict)
    capabilities: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    performance_metrics: Dict[str, Any] = field(default_factory=dict)

class BaseComponent(ABC):
    """
    Base class for all pipeline components
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.metadata = self._get_metadata()
        self.status = ComponentStatus.INACTIVE
        self.performance_stats = {}
        self.error_count = 0
        self.last_error = None
        
        logger.info(f"Initialized component: {self.metadata.name}")
    
    @abstractmethod
    def _get_metadata(self) -> ComponentMetadata:
        """Return component metadata"""
        pass
    
    @abstractmethod
    async def initialize(self) -> bool:
        """Initialize the component"""
        pass
    
    @abstractmethod
    async def process(self, data: Any, context: Dict[str, Any] = None) -> Any:
        """Process data through the component"""
        pass
    
    @abstractmethod
    async def cleanup(self) -> bool:
        """Cleanup component resources"""
        pass
    
    def get_status(self) -> ComponentStatus:
        """Get current component status"""
        return self.status
    
    def get_health_info(self) -> Dict[str, Any]:
        """Get component health information"""
        return {
            'status': self.status.value,
            'error_count': self.error_count,
            'last_error': self.last_error,
            'performance_stats': self.performance_stats,
            'metadata': {
                'name': self.metadata.name,
                'type': self.metadata.component_type.value,
                'version': self.metadata.version
            }
        }
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate configuration against schema"""
        # Basic validation - can be extended
        schema = self.metadata.config_schema
        if not schema:
            return True
        
        for required_field in schema.get('required', []):
            if required_field not in config:
                logger.error(f"Missing required config field: {required_field}")
                return False
        
        return True

class ModularPipelineFramework:
    """
    Framework for managing modular pipeline components
    """
    
    def __init__(self):
        self.components: Dict[str, BaseComponent] = {}
        self.component_registry: Dict[str, Type[BaseComponent]] = {}
        self.execution_graph: Dict[str, List[str]] = {}
        self.component_configs: Dict[str, Dict[str, Any]] = {}
        
        # Component discovery paths
        self.discovery_paths = [
            Path("components"),
            Path("plugins"),
            Path("extensions")
        ]
        
        # Runtime state
        self.running = False
        self.executor = ThreadPoolExecutor(max_workers=4)
        
        logger.info("Modular pipeline framework initialized")
    
    async def discover_components(self) -> Dict[str, Type[BaseComponent]]:
        """
        Automatically discover available components
        """
        logger.info("Discovering pipeline components...")
        discovered = {}
        
        for path in self.discovery_paths:
            if path.exists():
                discovered.update(await self._scan_directory(path))
        
        # Also scan built-in components
        discovered.update(await self._scan_builtin_components())
        
        self.component_registry.update(discovered)
        
        logger.info(f"Discovered {len(discovered)} components")
        return discovered
    
    async def _scan_directory(self, directory: Path) -> Dict[str, Type[BaseComponent]]:
        """Scan directory for component modules"""
        components = {}
        
        for py_file in directory.glob("*.py"):
            if py_file.name.startswith("_"):
                continue
            
            try:
                # Dynamic import
                module_name = py_file.stem
                spec = importlib.util.spec_from_file_location(module_name, py_file)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # Find component classes
                for name, obj in inspect.getmembers(module, inspect.isclass):
                    if (issubclass(obj, BaseComponent) and 
                        obj != BaseComponent and 
                        not inspect.isabstract(obj)):
                        
                        components[f"{module_name}.{name}"] = obj
                        logger.debug(f"Found component: {module_name}.{name}")
                        
            except Exception as e:
                logger.warning(f"Failed to load component from {py_file}: {e}")
        
        return components
    
    async def _scan_builtin_components(self) -> Dict[str, Type[BaseComponent]]:
        """Scan for built-in components"""
        builtin_components = {}
        
        # Import and register built-in components
        try:
            from ml.anomaly_detection import AnomalyDetectionEngine
            builtin_components["builtin.AnomalyDetectionEngine"] = self._wrap_as_component(
                AnomalyDetectionEngine, ComponentType.ANOMALY_DETECTOR
            )
        except ImportError:
            pass
        
        try:
            from ml.schema_drift import SchemaDriftDetector
            builtin_components["builtin.SchemaDriftDetector"] = self._wrap_as_component(
                SchemaDriftDetector, ComponentType.SCHEMA_HANDLER
            )
        except ImportError:
            pass
        
        return builtin_components
    
    def _wrap_as_component(self, cls: Type, component_type: ComponentType) -> Type[BaseComponent]:
        """Wrap existing class as a component"""
        
        class WrappedComponent(BaseComponent):
            def __init__(self, config: Dict[str, Any] = None):
                super().__init__(config)
                self.wrapped_instance = cls()
            
            def _get_metadata(self) -> ComponentMetadata:
                return ComponentMetadata(
                    name=cls.__name__,
                    component_type=component_type,
                    version="1.0.0",
                    author="System",
                    description=f"Wrapped {cls.__name__}",
                    capabilities=["process"]
                )
            
            async def initialize(self) -> bool:
                try:
                    self.status = ComponentStatus.INITIALIZING
                    # Call initialization if method exists
                    if hasattr(self.wrapped_instance, 'initialize'):
                        await self.wrapped_instance.initialize()
                    self.status = ComponentStatus.ACTIVE
                    return True
                except Exception as e:
                    self.status = ComponentStatus.ERROR
                    self.last_error = str(e)
                    return False
            
            async def process(self, data: Any, context: Dict[str, Any] = None) -> Any:
                try:
                    # Determine the appropriate method to call
                    if hasattr(self.wrapped_instance, 'detect_ensemble'):
                        return self.wrapped_instance.detect_ensemble(data, context)
                    elif hasattr(self.wrapped_instance, 'detect_drift'):
                        return self.wrapped_instance.detect_drift(data)
                    elif hasattr(self.wrapped_instance, 'process'):
                        return await self.wrapped_instance.process(data, context)
                    else:
                        return data
                except Exception as e:
                    self.error_count += 1
                    self.last_error = str(e)
                    raise
            
            async def cleanup(self) -> bool:
                try:
                    if hasattr(self.wrapped_instance, 'cleanup'):
                        await self.wrapped_instance.cleanup()
                    self.status = ComponentStatus.INACTIVE
                    return True
                except Exception as e:
                    self.last_error = str(e)
                    return False
        
        return WrappedComponent
    
    def register_component(self, name: str, component_class: Type[BaseComponent]):
        """Manually register a component"""
        self.component_registry[name] = component_class
        logger.info(f"Registered component: {name}")
    
    async def load_component(self, name: str, config: Dict[str, Any] = None) -> Optional[BaseComponent]:
        """
        Load and initialize a component
        """
        if name not in self.component_registry:
            logger.error(f"Component not found: {name}")
            return None
        
        try:
            component_class = self.component_registry[name]
            component = component_class(config or {})
            
            # Validate configuration
            if not component.validate_config(config or {}):
                logger.error(f"Invalid configuration for component: {name}")
                return None
            
            # Initialize component
            if await component.initialize():
                self.components[name] = component
                self.component_configs[name] = config or {}
                logger.info(f"Loaded component: {name}")
                return component
            else:
                logger.error(f"Failed to initialize component: {name}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to load component {name}: {e}")
            return None
    
    def unload_component(self, name: str) -> bool:
        """Unload a component"""
        if name in self.components:
            try:
                asyncio.create_task(self.components[name].cleanup())
                del self.components[name]
                if name in self.component_configs:
                    del self.component_configs[name]
                logger.info(f"Unloaded component: {name}")
                return True
            except Exception as e:
                logger.error(f"Failed to unload component {name}: {e}")
                return False
        return False
    
    def build_execution_graph(self, pipeline_config: Dict[str, Any]):
        """Build component execution graph from configuration"""
        self.execution_graph = {}
        
        stages = pipeline_config.get('stages', [])
        
        for i, stage in enumerate(stages):
            stage_name = stage.get('name', f"stage_{i}")
            dependencies = stage.get('depends_on', [])
            
            self.execution_graph[stage_name] = dependencies
        
        logger.info(f"Built execution graph with {len(stages)} stages")
    
    async def execute_pipeline(self, data: Any, context: Dict[str, Any] = None) -> Any:
        """
        Execute the complete pipeline
        """
        logger.info("Starting pipeline execution...")
        
        if not self.execution_graph:
            # Simple sequential execution if no graph defined
            return await self._execute_sequential(data, context)
        else:
            # Graph-based execution
            return await self._execute_graph(data, context)
    
    async def _execute_sequential(self, data: Any, context: Dict[str, Any] = None) -> Any:
        """Execute components sequentially"""
        current_data = data
        execution_context = context or {}
        
        for name, component in self.components.items():
            try:
                logger.debug(f"Executing component: {name}")
                
                start_time = datetime.now()
                current_data = await component.process(current_data, execution_context)
                end_time = datetime.now()
                
                # Update performance stats
                execution_time = (end_time - start_time).total_seconds()
                component.performance_stats['last_execution_time'] = execution_time
                component.performance_stats['total_executions'] = component.performance_stats.get('total_executions', 0) + 1
                
                # Update context with component results
                execution_context[f"{name}_result"] = current_data
                execution_context[f"{name}_execution_time"] = execution_time
                
            except Exception as e:
                logger.error(f"Component {name} failed: {e}")
                component.error_count += 1
                component.last_error = str(e)
                
                # Decide whether to continue or stop
                if self._should_continue_on_error(name, e):
                    continue
                else:
                    raise
        
        return current_data
    
    async def _execute_graph(self, data: Any, context: Dict[str, Any] = None) -> Any:
        """Execute components based on dependency graph"""
        executed = set()
        results = {'input': data}
        execution_context = context or {}
        
        async def execute_stage(stage_name: str):
            if stage_name in executed:
                return
            
            # Wait for dependencies
            dependencies = self.execution_graph.get(stage_name, [])
            for dep in dependencies:
                if dep not in executed:
                    await execute_stage(dep)
            
            # Execute this stage
            if stage_name in self.components:
                component = self.components[stage_name]
                
                try:
                    input_data = results.get('input', data)
                    
                    # Use output from dependencies if specified
                    if dependencies:
                        input_data = results.get(dependencies[-1], input_data)
                    
                    logger.debug(f"Executing stage: {stage_name}")
                    result = await component.process(input_data, execution_context)
                    results[stage_name] = result
                    executed.add(stage_name)
                    
                except Exception as e:
                    logger.error(f"Stage {stage_name} failed: {e}")
                    component.error_count += 1
                    component.last_error = str(e)
                    
                    if not self._should_continue_on_error(stage_name, e):
                        raise
        
        # Execute all stages
        for stage_name in self.execution_graph.keys():
            await execute_stage(stage_name)
        
        # Return the final result (output of last stage)
        if self.execution_graph:
            last_stage = list(self.execution_graph.keys())[-1]
            return results.get(last_stage, data)
        
        return data
    
    def _should_continue_on_error(self, component_name: str, error: Exception) -> bool:
        """Determine if pipeline should continue after component error"""
        # Can be configured per component
        config = self.component_configs.get(component_name, {})
        return config.get('continue_on_error', False)
    
    def get_pipeline_health(self) -> Dict[str, Any]:
        """Get overall pipeline health status"""
        total_components = len(self.components)
        active_components = sum(1 for c in self.components.values() if c.status == ComponentStatus.ACTIVE)
        error_components = sum(1 for c in self.components.values() if c.status == ComponentStatus.ERROR)
        
        return {
            'total_components': total_components,
            'active_components': active_components,
            'error_components': error_components,
            'health_score': active_components / total_components if total_components > 0 else 0,
            'components': {name: comp.get_health_info() for name, comp in self.components.items()}
        }
    
    def save_pipeline_config(self, config_path: Path):
        """Save current pipeline configuration"""
        config = {
            'components': {
                name: {
                    'class': comp.__class__.__name__,
                    'config': self.component_configs.get(name, {}),
                    'status': comp.status.value
                }
                for name, comp in self.components.items()
            },
            'execution_graph': self.execution_graph,
            'saved_at': datetime.now().isoformat()
        }
        
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Pipeline configuration saved to {config_path}")
    
    async def load_pipeline_config(self, config_path: Path) -> bool:
        """Load pipeline configuration from file"""
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            # Load components
            for name, comp_config in config.get('components', {}).items():
                class_name = comp_config['class']
                component_config = comp_config.get('config', {})
                
                # Find component in registry
                component_class = None
                for reg_name, reg_class in self.component_registry.items():
                    if reg_class.__name__ == class_name:
                        component_class = reg_class
                        break
                
                if component_class:
                    await self.load_component(name, component_config)
                else:
                    logger.warning(f"Component class not found: {class_name}")
            
            # Load execution graph
            self.execution_graph = config.get('execution_graph', {})
            
            logger.info(f"Pipeline configuration loaded from {config_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load pipeline configuration: {e}")
            return False

# Pre-built component examples
class CSVDataSource(BaseComponent):
    """CSV file data source component"""
    
    def _get_metadata(self) -> ComponentMetadata:
        return ComponentMetadata(
            name="CSVDataSource",
            component_type=ComponentType.DATA_SOURCE,
            version="1.0.0",
            author="System",
            description="Load data from CSV files",
            config_schema={
                'required': ['file_path'],
                'properties': {
                    'file_path': {'type': 'string'},
                    'encoding': {'type': 'string', 'default': 'utf-8'},
                    'separator': {'type': 'string', 'default': ','}
                }
            },
            capabilities=["read", "stream"]
        )
    
    async def initialize(self) -> bool:
        self.status = ComponentStatus.INITIALIZING
        
        file_path = self.config.get('file_path')
        if not file_path or not Path(file_path).exists():
            self.status = ComponentStatus.ERROR
            self.last_error = f"File not found: {file_path}"
            return False
        
        self.status = ComponentStatus.ACTIVE
        return True
    
    async def process(self, data: Any, context: Dict[str, Any] = None) -> Any:
        import pandas as pd
        
        file_path = self.config['file_path']
        encoding = self.config.get('encoding', 'utf-8')
        separator = self.config.get('separator', ',')
        
        df = pd.read_csv(file_path, encoding=encoding, sep=separator)
        return df
    
    async def cleanup(self) -> bool:
        self.status = ComponentStatus.INACTIVE
        return True

class DataValidator(BaseComponent):
    """Data validation component"""
    
    def _get_metadata(self) -> ComponentMetadata:
        return ComponentMetadata(
            name="DataValidator",
            component_type=ComponentType.DATA_PROCESSOR,
            version="1.0.0",
            author="System",
            description="Validate data quality and completeness",
            config_schema={
                'properties': {
                    'required_columns': {'type': 'array'},
                    'max_null_percentage': {'type': 'number', 'default': 0.1},
                    'min_rows': {'type': 'integer', 'default': 1}
                }
            },
            capabilities=["validate", "report"]
        )
    
    async def initialize(self) -> bool:
        self.status = ComponentStatus.ACTIVE
        return True
    
    async def process(self, data: Any, context: Dict[str, Any] = None) -> Any:
        import pandas as pd
        
        if not isinstance(data, pd.DataFrame):
            raise ValueError("DataValidator expects pandas DataFrame")
        
        # Validation logic
        required_columns = self.config.get('required_columns', [])
        max_null_percentage = self.config.get('max_null_percentage', 0.1)
        min_rows = self.config.get('min_rows', 1)
        
        validation_results = {
            'valid': True,
            'issues': []
        }
        
        # Check required columns
        missing_columns = set(required_columns) - set(data.columns)
        if missing_columns:
            validation_results['valid'] = False
            validation_results['issues'].append(f"Missing columns: {missing_columns}")
        
        # Check row count
        if len(data) < min_rows:
            validation_results['valid'] = False
            validation_results['issues'].append(f"Insufficient rows: {len(data)} < {min_rows}")
        
        # Check null percentage
        for column in data.columns:
            null_pct = data[column].isnull().sum() / len(data)
            if null_pct > max_null_percentage:
                validation_results['valid'] = False
                validation_results['issues'].append(f"Column {column} has {null_pct:.1%} nulls")
        
        # Add validation results to context
        if context:
            context['validation_results'] = validation_results
        
        if not validation_results['valid']:
            logger.warning(f"Data validation issues: {validation_results['issues']}")
        
        return data
    
    async def cleanup(self) -> bool:
        self.status = ComponentStatus.INACTIVE
        return True

# Global framework instance
modular_framework = ModularPipelineFramework()

# Convenience functions
async def discover_and_load_components() -> ModularPipelineFramework:
    """Discover and load all available components"""
    await modular_framework.discover_components()
    
    # Register built-in components
    modular_framework.register_component("csv_source", CSVDataSource)
    modular_framework.register_component("data_validator", DataValidator)
    
    return modular_framework

async def create_pipeline_from_config(config_file: Path) -> ModularPipelineFramework:
    """Create pipeline from configuration file"""
    framework = await discover_and_load_components()
    
    if config_file.exists():
        await framework.load_pipeline_config(config_file)
    
    return framework

if __name__ == "__main__":
    # Example usage
    async def main():
        framework = await discover_and_load_components()
        
        # Load a CSV data source
        csv_component = await framework.load_component("csv_source", {
            'file_path': 'data/test_datasets/clean_data.csv'
        })
        
        # Load a data validator
        validator_component = await framework.load_component("data_validator", {
            'required_columns': ['timestamp', 'user_id'],
            'max_null_percentage': 0.05
        })
        
        if csv_component and validator_component:
            # Execute pipeline
            result = await framework.execute_pipeline(None)
            print(f"Pipeline executed successfully, result shape: {result.shape if hasattr(result, 'shape') else 'N/A'}")
            
            # Check health
            health = framework.get_pipeline_health()
            print(f"Pipeline health score: {health['health_score']:.2f}")
    
    asyncio.run(main())