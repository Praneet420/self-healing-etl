"""
Advanced Schema Drift Detection and LLM-Powered Correction
Implements intelligent schema evolution with multiple fallback strategies
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
import json
import re
from datetime import datetime
from pathlib import Path
import requests
import openai
from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
import torch
from difflib import SequenceMatcher
from collections import Counter
import pickle
import warnings

warnings.filterwarnings('ignore')
logger = logging.getLogger(__name__)

class LLMSchemaCorrector:
    """
    LLM-powered schema correction with multiple provider fallbacks
    """
    
    def __init__(self):
        self.providers = {
            'openai': self._setup_openai,
            'huggingface': self._setup_huggingface,
            'ollama': self._setup_ollama,
            'local': self._setup_local_model
        }
        self.active_provider = None
        self.model = None
        self.tokenizer = None
        self.correction_history = []
        
        # Auto-detect and setup best available provider
        self._auto_setup_provider()
        
    def _auto_setup_provider(self):
        """Automatically detect and setup the best available LLM provider"""
        logger.info("Auto-detecting LLM providers...")
        
        # Try providers in order of preference
        for provider_name, setup_func in self.providers.items():
            try:
                if setup_func():
                    self.active_provider = provider_name
                    logger.info(f"Successfully initialized {provider_name} LLM provider")
                    return
            except Exception as e:
                logger.debug(f"Failed to setup {provider_name}: {e}")
                continue
        
        logger.warning("No LLM provider available, falling back to rule-based correction")
        self.active_provider = 'rule_based'
    
    def _setup_openai(self) -> bool:
        """Setup OpenAI provider"""
        try:
            # Check for API key in environment or config
            import os
            api_key = os.getenv('OPENAI_API_KEY')
            if not api_key:
                return False
            
            openai.api_key = api_key
            # Test connection
            openai.Model.list()
            return True
        except:
            return False
    
    def _setup_huggingface(self) -> bool:
        """Setup Hugging Face transformers"""
        try:
            model_name = "microsoft/DialoGPT-medium"  # Lightweight alternative
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForCausalLM.from_pretrained(model_name)
            return True
        except:
            try:
                # Fallback to even lighter model
                self.model = pipeline('text-generation', 
                                    model='distilgpt2', 
                                    max_length=200,
                                    truncation=True)
                return True
            except:
                return False
    
    def _setup_ollama(self) -> bool:
        """Setup Ollama local LLM"""
        try:
            response = requests.get('http://localhost:11434/api/tags', timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                if models:
                    return True
            return False
        except:
            return False
    
    def _setup_local_model(self) -> bool:
        """Setup lightweight local model"""
        try:
            # Use a very simple local model for basic text processing
            self.model = pipeline('text-generation', 
                                model='gpt2', 
                                max_length=150,
                                truncation=True,
                                pad_token_id=50256)
            return True
        except:
            return False
    
    def correct_schema(self, source_schema: Dict, target_schema: Dict, 
                      sample_data: pd.DataFrame = None) -> Dict[str, Any]:
        """
        Use LLM to intelligently correct schema mismatches
        """
        logger.info(f"Using {self.active_provider} for schema correction")
        
        if self.active_provider == 'rule_based':
            return self._rule_based_correction(source_schema, target_schema, sample_data)
        
        try:
            return self._llm_correction(source_schema, target_schema, sample_data)
        except Exception as e:
            logger.error(f"LLM correction failed: {e}, falling back to rule-based")
            return self._rule_based_correction(source_schema, target_schema, sample_data)
    
    def _llm_correction(self, source_schema: Dict, target_schema: Dict, 
                       sample_data: pd.DataFrame = None) -> Dict[str, Any]:
        """LLM-powered schema correction"""
        
        # Create prompt for LLM
        prompt = self._create_correction_prompt(source_schema, target_schema, sample_data)
        
        # Get LLM response
        if self.active_provider == 'openai':
            response = self._query_openai(prompt)
        elif self.active_provider == 'huggingface':
            response = self._query_huggingface(prompt)
        elif self.active_provider == 'ollama':
            response = self._query_ollama(prompt)
        else:
            response = self._query_local_model(prompt)
        
        # Parse LLM response into actionable corrections
        corrections = self._parse_llm_response(response)
        
        # Validate and apply corrections
        validated_corrections = self._validate_corrections(corrections, source_schema, target_schema)
        
        return validated_corrections
    
    def _create_correction_prompt(self, source_schema: Dict, target_schema: Dict, 
                                 sample_data: pd.DataFrame = None) -> str:
        """Create intelligent prompt for schema correction"""
        
        prompt = f"""
You are an expert data engineer tasked with schema mapping and correction.

Source Schema:
{json.dumps(source_schema, indent=2)}

Target Schema:
{json.dumps(target_schema, indent=2)}

"""
        
        if sample_data is not None and not sample_data.empty:
            # Add sample data context
            sample_info = {
                'columns': list(sample_data.columns),
                'dtypes': {col: str(dtype) for col, dtype in sample_data.dtypes.items()},
                'sample_values': {}
            }
            
            for col in sample_data.columns[:5]:  # First 5 columns
                sample_values = sample_data[col].dropna().head(3).tolist()
                sample_info['sample_values'][col] = sample_values
            
            prompt += f"""
Sample Data Context:
{json.dumps(sample_info, indent=2)}

"""
        
        prompt += """
Please provide schema correction mappings in the following JSON format:
{
  "column_mappings": {
    "source_column": "target_column"
  },
  "type_conversions": {
    "column_name": "new_type"
  },
  "default_values": {
    "missing_column": "default_value"
  },
  "transformations": {
    "column_name": "transformation_rule"
  },
  "confidence_score": 0.95
}

Focus on:
1. Similar column names (fuzzy matching)
2. Data type compatibility
3. Semantic meaning preservation
4. Common naming patterns (camelCase, snake_case, etc.)
5. Business logic consistency

Response (JSON only):"""
        
        return prompt
    
    def _query_openai(self, prompt: str) -> str:
        """Query OpenAI API"""
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a data engineering expert specializing in schema mapping."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.1
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"OpenAI query failed: {e}")
            raise
    
    def _query_huggingface(self, prompt: str) -> str:
        """Query Hugging Face model"""
        try:
            if hasattr(self.model, 'generate') and self.tokenizer:
                inputs = self.tokenizer.encode(prompt, return_tensors='pt', max_length=512, truncation=True)
                outputs = self.model.generate(inputs, max_length=700, num_return_sequences=1, 
                                            temperature=0.1, pad_token_id=self.tokenizer.eos_token_id)
                response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
                return response[len(prompt):].strip()
            else:
                # Pipeline interface
                result = self.model(prompt, max_length=200, num_return_sequences=1, 
                                  temperature=0.1, truncation=True)
                return result[0]['generated_text'][len(prompt):].strip()
        except Exception as e:
            logger.error(f"Hugging Face query failed: {e}")
            raise
    
    def _query_ollama(self, prompt: str) -> str:
        """Query Ollama local model"""
        try:
            response = requests.post('http://localhost:11434/api/generate',
                                   json={
                                       'model': 'llama2',  # or any available model
                                       'prompt': prompt,
                                       'stream': False
                                   },
                                   timeout=30)
            if response.status_code == 200:
                return response.json().get('response', '').strip()
            else:
                raise Exception(f"Ollama API error: {response.status_code}")
        except Exception as e:
            logger.error(f"Ollama query failed: {e}")
            raise
    
    def _query_local_model(self, prompt: str) -> str:
        """Query local lightweight model"""
        try:
            result = self.model(prompt, max_length=200, num_return_sequences=1, 
                              temperature=0.1, truncation=True, pad_token_id=50256)
            return result[0]['generated_text'][len(prompt):].strip()
        except Exception as e:
            logger.error(f"Local model query failed: {e}")
            raise
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """Parse LLM response into structured corrections"""
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                corrections = json.loads(json_str)
                return corrections
            else:
                # Fallback parsing for unstructured response
                return self._parse_unstructured_response(response)
        except Exception as e:
            logger.warning(f"Failed to parse LLM response: {e}")
            return self._parse_unstructured_response(response)
    
    def _parse_unstructured_response(self, response: str) -> Dict[str, Any]:
        """Parse unstructured LLM response using pattern matching"""
        corrections = {
            'column_mappings': {},
            'type_conversions': {},
            'default_values': {},
            'transformations': {},
            'confidence_score': 0.7
        }
        
        # Look for mapping patterns
        mapping_patterns = [
            r'(\w+)\s*->\s*(\w+)',
            r'(\w+)\s*maps?\s*to\s*(\w+)',
            r'(\w+)\s*should\s*be\s*(\w+)'
        ]
        
        for pattern in mapping_patterns:
            matches = re.findall(pattern, response, re.IGNORECASE)
            for match in matches:
                corrections['column_mappings'][match[0]] = match[1]
        
        return corrections
    
    def _validate_corrections(self, corrections: Dict, source_schema: Dict, 
                            target_schema: Dict) -> Dict[str, Any]:
        """Validate and sanitize LLM corrections"""
        validated = {
            'column_mappings': {},
            'type_conversions': {},
            'default_values': {},
            'transformations': {},
            'confidence_score': corrections.get('confidence_score', 0.5),
            'validation_errors': []
        }
        
        # Validate column mappings
        source_columns = set(source_schema.get('columns', []))
        target_columns = set(target_schema.get('columns', []))
        
        for source_col, target_col in corrections.get('column_mappings', {}).items():
            if source_col in source_columns and target_col in target_columns:
                validated['column_mappings'][source_col] = target_col
            else:
                validated['validation_errors'].append(f"Invalid mapping: {source_col} -> {target_col}")
        
        # Validate type conversions
        valid_types = {'int', 'float', 'str', 'bool', 'datetime', 'object'}
        for col, new_type in corrections.get('type_conversions', {}).items():
            if new_type.lower() in valid_types:
                validated['type_conversions'][col] = new_type.lower()
            else:
                validated['validation_errors'].append(f"Invalid type conversion: {col} -> {new_type}")
        
        # Copy other validated corrections
        validated['default_values'] = corrections.get('default_values', {})
        validated['transformations'] = corrections.get('transformations', {})
        
        return validated
    
    def _rule_based_correction(self, source_schema: Dict, target_schema: Dict, 
                              sample_data: pd.DataFrame = None) -> Dict[str, Any]:
        """Enhanced rule-based fallback correction"""
        corrections = {
            'column_mappings': {},
            'type_conversions': {},
            'default_values': {},
            'transformations': {},
            'confidence_score': 0.8,
            'method': 'rule_based'
        }
        
        source_columns = source_schema.get('columns', [])
        target_columns = target_schema.get('columns', [])
        
        # Fuzzy matching for column names
        for source_col in source_columns:
            best_match = None
            best_score = 0
            
            for target_col in target_columns:
                # Calculate similarity scores
                similarity_scores = [
                    SequenceMatcher(None, source_col.lower(), target_col.lower()).ratio(),
                    self._calculate_semantic_similarity(source_col, target_col),
                    self._calculate_pattern_similarity(source_col, target_col)
                ]
                
                avg_score = np.mean(similarity_scores)
                if avg_score > best_score and avg_score > 0.6:
                    best_score = avg_score
                    best_match = target_col
            
            if best_match:
                corrections['column_mappings'][source_col] = best_match
                corrections['confidence_score'] = min(corrections['confidence_score'], best_score)
        
        return corrections
    
    def _calculate_semantic_similarity(self, col1: str, col2: str) -> float:
        """Calculate semantic similarity between column names"""
        # Common synonyms and patterns
        synonyms = {
            'id': ['identifier', 'key', 'pk', 'primary_key'],
            'name': ['title', 'label', 'description'],
            'date': ['time', 'timestamp', 'datetime', 'created_at', 'updated_at'],
            'amount': ['value', 'price', 'cost', 'total', 'sum'],
            'status': ['state', 'condition', 'flag'],
            'user': ['customer', 'client', 'person', 'account']
        }
        
        col1_lower = col1.lower()
        col2_lower = col2.lower()
        
        for key, values in synonyms.items():
            if (key in col1_lower and any(v in col2_lower for v in values)) or \
               (key in col2_lower and any(v in col1_lower for v in values)):
                return 0.8
        
        return 0.0
    
    def _calculate_pattern_similarity(self, col1: str, col2: str) -> float:
        """Calculate pattern-based similarity (camelCase, snake_case, etc.)"""
        # Convert to common patterns
        patterns1 = {
            'snake': re.sub(r'[A-Z]', r'_\g<0>', col1).lower(),
            'camel': re.sub(r'_([a-z])', lambda m: m.group(1).upper(), col1.lower()),
            'kebab': col1.lower().replace('_', '-'),
        }
        
        patterns2 = {
            'snake': re.sub(r'[A-Z]', r'_\g<0>', col2).lower(),
            'camel': re.sub(r'_([a-z])', lambda m: m.group(1).upper(), col2.lower()),
            'kebab': col2.lower().replace('_', '-'),
        }
        
        max_similarity = 0
        for p1 in patterns1.values():
            for p2 in patterns2.values():
                similarity = SequenceMatcher(None, p1, p2).ratio()
                max_similarity = max(max_similarity, similarity)
        
        return max_similarity

class SchemaDriftDetector:
    """
    Advanced schema drift detection with ML-powered anomaly detection
    """
    
    def __init__(self):
        self.llm_corrector = LLMSchemaCorrector()
        self.schema_history = []
        self.drift_patterns = {}
        self.models_path = Path("ml/models")
        self.models_path.mkdir(parents=True, exist_ok=True)
        
        logger.info("Schema drift detector initialized with LLM correction")
    
    def detect_drift(self, data: pd.DataFrame, expected_schema: Dict = None) -> Dict[str, Any]:
        """
        Detect schema drift in incoming data
        """
        current_schema = self._extract_schema(data)
        
        if expected_schema is None:
            expected_schema = self._get_baseline_schema()
        
        drift_detected = False
        changes = []
        severity = "none"
        
        # Check for missing columns
        expected_cols = set(expected_schema.get('columns', []))
        current_cols = set(current_schema.get('columns', []))
        
        missing_columns = expected_cols - current_cols
        new_columns = current_cols - expected_cols
        
        if missing_columns:
            changes.append({
                'type': 'missing_columns',
                'columns': list(missing_columns),
                'severity': 'high'
            })
            drift_detected = True
            severity = "high"
        
        if new_columns:
            changes.append({
                'type': 'new_columns',
                'columns': list(new_columns),
                'severity': 'medium'
            })
            drift_detected = True
            if severity == "none":
                severity = "medium"
        
        # Check for type changes
        type_changes = []
        for col in current_cols.intersection(expected_cols):
            expected_type = expected_schema.get('types', {}).get(col)
            current_type = current_schema.get('types', {}).get(col)
            
            if expected_type and current_type and expected_type != current_type:
                type_changes.append({
                    'column': col,
                    'expected_type': expected_type,
                    'current_type': current_type
                })
        
        if type_changes:
            changes.append({
                'type': 'type_changes',
                'changes': type_changes,
                'severity': 'medium'
            })
            drift_detected = True
            if severity == "none":
                severity = "medium"
        
        result = {
            'drift_detected': drift_detected,
            'severity': severity,
            'changes': changes,
            'expected_schema': expected_schema,
            'actual_schema': current_schema,
            'timestamp': datetime.now().isoformat()
        }
        
        # Store schema history
        self.schema_history.append(result)
        self._update_drift_patterns(result)
        
        return result
    
    def auto_correct_with_llm(self, data: pd.DataFrame, expected_schema: Dict, 
                             actual_schema: Dict) -> pd.DataFrame:
        """
        Use LLM to automatically correct schema drift
        """
        logger.info("Applying LLM-powered schema correction...")
        
        # Get LLM corrections
        corrections = self.llm_corrector.correct_schema(
            source_schema=actual_schema,
            target_schema=expected_schema,
            sample_data=data
        )
        
        # Apply corrections to data
        corrected_data = self._apply_corrections(data, corrections)
        
        # Log correction results
        self._log_corrections(corrections)
        
        return corrected_data
    
    def rule_based_correction(self, data: pd.DataFrame, schema_result: Dict) -> pd.DataFrame:
        """
        Enhanced rule-based correction with learning capabilities
        """
        corrected_data = data.copy()
        
        for change in schema_result.get('changes', []):
            if change['type'] == 'missing_columns':
                # Add missing columns with intelligent defaults
                for col in change['columns']:
                    default_value = self._infer_default_value(col, data)
                    corrected_data[col] = default_value
            
            elif change['type'] == 'new_columns':
                # Handle unexpected new columns
                for col in change['columns']:
                    if col not in schema_result['expected_schema'].get('columns', []):
                        # Keep or drop based on data quality assessment
                        if self._assess_column_quality(corrected_data[col]):
                            logger.info(f"Keeping new column: {col}")
                        else:
                            corrected_data = corrected_data.drop(columns=[col])
                            logger.info(f"Dropped low-quality column: {col}")
            
            elif change['type'] == 'type_changes':
                # Convert data types
                for type_change in change['changes']:
                    col = type_change['column']
                    target_type = type_change['expected_type']
                    corrected_data[col] = self._safe_type_conversion(
                        corrected_data[col], target_type
                    )
        
        return corrected_data
    
    def _extract_schema(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Extract comprehensive schema from DataFrame"""
        return {
            'columns': list(data.columns),
            'types': {col: str(dtype) for col, dtype in data.dtypes.items()},
            'nulls': {col: int(data[col].isnull().sum()) for col in data.columns},
            'unique_counts': {col: int(data[col].nunique()) for col in data.columns},
            'sample_values': {col: data[col].dropna().head(3).tolist() for col in data.columns}
        }
    
    def _get_baseline_schema(self) -> Dict[str, Any]:
        """Get baseline schema from history"""
        if not self.schema_history:
            return {'columns': [], 'types': {}}
        
        # Use most recent stable schema
        for record in reversed(self.schema_history):
            if not record['drift_detected']:
                return record['expected_schema']
        
        # Fallback to most common schema patterns
        return self._infer_baseline_from_history()
    
    def _infer_baseline_from_history(self) -> Dict[str, Any]:
        """Infer baseline schema from historical patterns"""
        if not self.schema_history:
            return {'columns': [], 'types': {}}
        
        # Analyze column frequency
        all_columns = []
        all_types = {}
        
        for record in self.schema_history:
            actual_schema = record.get('actual_schema', {})
            all_columns.extend(actual_schema.get('columns', []))
            all_types.update(actual_schema.get('types', {}))
        
        # Get most frequent columns
        column_counts = Counter(all_columns)
        frequent_columns = [col for col, count in column_counts.most_common() 
                          if count >= len(self.schema_history) * 0.5]
        
        return {
            'columns': frequent_columns,
            'types': {col: all_types.get(col, 'object') for col in frequent_columns}
        }
    
    def _apply_corrections(self, data: pd.DataFrame, corrections: Dict) -> pd.DataFrame:
        """Apply LLM corrections to DataFrame"""
        corrected_data = data.copy()
        
        # Apply column mappings (rename columns)
        column_mappings = corrections.get('column_mappings', {})
        if column_mappings:
            corrected_data = corrected_data.rename(columns=column_mappings)
            logger.info(f"Applied column mappings: {column_mappings}")
        
        # Apply type conversions
        type_conversions = corrections.get('type_conversions', {})
        for col, new_type in type_conversions.items():
            if col in corrected_data.columns:
                corrected_data[col] = self._safe_type_conversion(corrected_data[col], new_type)
                logger.info(f"Converted {col} to {new_type}")
        
        # Add default values for missing columns
        default_values = corrections.get('default_values', {})
        for col, default_val in default_values.items():
            if col not in corrected_data.columns:
                corrected_data[col] = default_val
                logger.info(f"Added missing column {col} with default value")
        
        # Apply transformations
        transformations = corrections.get('transformations', {})
        for col, transform_rule in transformations.items():
            if col in corrected_data.columns:
                try:
                    corrected_data[col] = self._apply_transformation(corrected_data[col], transform_rule)
                    logger.info(f"Applied transformation to {col}: {transform_rule}")
                except Exception as e:
                    logger.warning(f"Failed to apply transformation to {col}: {e}")
        
        return corrected_data
    
    def _infer_default_value(self, column_name: str, data: pd.DataFrame):
        """Intelligently infer default value for missing column"""
        col_lower = column_name.lower()
        
        # Pattern-based defaults
        if 'id' in col_lower:
            return range(len(data))
        elif 'date' in col_lower or 'time' in col_lower:
            return datetime.now()
        elif 'status' in col_lower:
            return 'unknown'
        elif 'amount' in col_lower or 'price' in col_lower or 'cost' in col_lower:
            return 0.0
        elif 'count' in col_lower or 'number' in col_lower:
            return 0
        elif 'flag' in col_lower or 'is_' in col_lower:
            return False
        else:
            return None
    
    def _assess_column_quality(self, column: pd.Series) -> bool:
        """Assess if a new column has good data quality"""
        null_ratio = column.isnull().sum() / len(column)
        unique_ratio = column.nunique() / len(column)
        
        # Good quality if low null ratio and reasonable uniqueness
        return null_ratio < 0.8 and 0.01 < unique_ratio < 0.95
    
    def _safe_type_conversion(self, column: pd.Series, target_type: str):
        """Safely convert column to target type with error handling"""
        try:
            if target_type == 'int':
                return pd.to_numeric(column, errors='coerce').astype('Int64')
            elif target_type == 'float':
                return pd.to_numeric(column, errors='coerce')
            elif target_type == 'str' or target_type == 'object':
                return column.astype(str)
            elif target_type == 'bool':
                return column.astype(bool)
            elif target_type == 'datetime':
                return pd.to_datetime(column, errors='coerce')
            else:
                return column
        except Exception as e:
            logger.warning(f"Type conversion failed: {e}")
            return column
    
    def _apply_transformation(self, column: pd.Series, transform_rule: str):
        """Apply transformation rule to column"""
        # Simple transformation rules
        if transform_rule == 'uppercase':
            return column.astype(str).str.upper()
        elif transform_rule == 'lowercase':
            return column.astype(str).str.lower()
        elif transform_rule == 'strip':
            return column.astype(str).str.strip()
        elif 'multiply' in transform_rule:
            factor = float(re.findall(r'multiply\s*(\d+\.?\d*)', transform_rule)[0])
            return pd.to_numeric(column, errors='coerce') * factor
        else:
            return column
    
    def _update_drift_patterns(self, drift_result: Dict):
        """Update learned drift patterns for future predictions"""
        if drift_result['drift_detected']:
            pattern_key = f"{drift_result['severity']}_{len(drift_result['changes'])}"
            if pattern_key not in self.drift_patterns:
                self.drift_patterns[pattern_key] = []
            
            self.drift_patterns[pattern_key].append({
                'timestamp': drift_result['timestamp'],
                'changes': drift_result['changes']
            })
    
    def _log_corrections(self, corrections: Dict):
        """Log correction results for monitoring"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'corrections_applied': corrections,
            'confidence_score': corrections.get('confidence_score', 0),
            'method': corrections.get('method', 'unknown')
        }
        
        # Save to correction history
        self.llm_corrector.correction_history.append(log_entry)
        
        # Save to file
        log_file = Path("logs/schema_corrections.json")
        log_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(log_file, 'a') as f:
            json.dump(log_entry, f)
            f.write('\n')
        
        logger.info(f"Schema correction logged with confidence: {corrections.get('confidence_score', 0):.2f}")