#!/usr/bin/env python3
"""
AI-01 Module - Standard Interface Implementation
Phoenix Memory System - Conflict Detector
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from ai_01 import ConflictDetector, generate_test_rules

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for AI-01 Conflict Detector Module"""
    
    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "AI-01"
        self.version = "1.0.0"
        self.status = "initialized"
        self.detector = None
        self.config = self._load_config(config_path) if config_path else {}
        
        try:
            self.detector = ConflictDetector(config=self.config)
            self.status = "ready"
            logger.info(f"Module {self.name} initialized successfully")
        except Exception as e:
            self.status = "error"
            logger.error(f"Module {self.name} initialization failed: {e}")
            raise
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to load config from {config_path}: {e}")
            return {}
    
    def health_check(self):
        """Return module health status"""
        try:
            if self.detector:
                health_status = self.detector.get_health_status()
                return {
                    "status": "healthy",
                    "module": self.name,
                    "version": self.version,
                    "detector_status": health_status
                }
            else:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Conflict detector not initialized"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e)
            }
    
    def process(self, input_data):
        """Main processing function - Conflict detection"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'detect_conflicts':
                rules = params.get('rules', [])
                conflicts = self.detector.detect_conflicts(rules)
                return {
                    "result": [self._conflict_to_dict(c) for c in conflicts],
                    "status": "success",
                    "operation": operation,
                    "conflicts_found": len(conflicts)
                }
            
            elif operation == 'analyze_rule_set':
                rules = params.get('rules', [])
                analysis = self.detector.analyze_rule_set(rules)
                return {
                    "result": analysis,
                    "status": "success",
                    "operation": operation
                }
            
            elif operation == 'calculate_similarity':
                text1 = params.get('text1', '')
                text2 = params.get('text2', '')
                similarity = self.detector.calculate_semantic_similarity(text1, text2)
                return {
                    "result": {"similarity": similarity},
                    "status": "success",
                    "operation": operation
                }
            
            elif operation == 'extract_entities':
                text = params.get('text', '')
                entities = self.detector.extract_entities(text)
                return {
                    "result": {"entities": entities},
                    "status": "success",
                    "operation": operation
                }
            
            elif operation == 'preprocess_text':
                text = params.get('text', '')
                processed = self.detector.preprocess_text(text)
                return {
                    "result": {"processed_text": processed},
                    "status": "success",
                    "operation": operation
                }
            
            else:
                return {
                    "result": None,
                    "status": "error",
                    "operation": operation,
                    "error": f"Unknown operation: {operation}"
                }
                
        except Exception as e:
            logger.error(f"Processing failed: {e}")
            return {
                "result": None,
                "status": "error",
                "operation": input_data.get('operation', 'unknown'),
                "error": str(e)
            }
    
    def _process_internal(self, data):
        """Internal processing logic"""
        # This is handled by the detector
        pass
    
    def get_schema(self):
        """Return input/output schema"""
        return {
            "input": {
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": ["detect_conflicts", "analyze_rule_set", "calculate_similarity", 
                                "extract_entities", "preprocess_text"]
                    },
                    "params": {
                        "type": "object",
                        "properties": {
                            "rules": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "id": {"type": "string"},
                                        "text": {"type": "string"}
                                    }
                                }
                            },
                            "text1": {"type": "string"},
                            "text2": {"type": "string"},
                            "text": {"type": "string"}
                        }
                    }
                }
            },
            "output": {
                "type": "object",
                "properties": {
                    "result": {"type": "object"},
                    "status": {"type": "string"},
                    "operation": {"type": "string"},
                    "conflicts_found": {"type": "integer"}
                }
            }
        }
    
    def test(self):
        """Run self-tests"""
        passed = 0
        failed = 0
        
        try:
            # Test 1: Basic initialization
            if self.detector:
                passed += 1
            else:
                failed += 1
            
            # Test 2: Health check
            health = self.health_check()
            if health.get('status') == 'healthy':
                passed += 1
            else:
                failed += 1
            
            # Test 3: Conflict detection
            test_rules = [
                {'id': 'test1', 'text': 'Users must always login'},
                {'id': 'test2', 'text': 'Users cannot login'}
            ]
            
            result = self.process({
                'operation': 'detect_conflicts',
                'params': {'rules': test_rules}
            })
            
            if result.get('status') == 'success' and result.get('conflicts_found', 0) > 0:
                passed += 1
            else:
                failed += 1
            
            # Test 4: Similarity calculation
            result = self.process({
                'operation': 'calculate_similarity',
                'params': {'text1': 'hello world', 'text2': 'hello world'}
            })
            
            if result.get('status') == 'success':
                passed += 1
            else:
                failed += 1
            
            # Test 5: Entity extraction
            result = self.process({
                'operation': 'extract_entities',
                'params': {'text': 'John Smith works at Microsoft'}
            })
            
            if result.get('status') == 'success':
                passed += 1
            else:
                failed += 1
            
            # Test 6: Text preprocessing
            result = self.process({
                'operation': 'preprocess_text',
                'params': {'text': 'Hello World! This is a test.'}
            })
            
            if result.get('status') == 'success':
                passed += 1
            else:
                failed += 1
            
            # Test 7: Rule set analysis
            test_rules = generate_test_rules(10)
            result = self.process({
                'operation': 'analyze_rule_set',
                'params': {'rules': test_rules}
            })
            
            if result.get('status') == 'success':
                passed += 1
            else:
                failed += 1
            
            # Test 8: Schema validation
            schema = self.get_schema()
            if schema and 'input' in schema and 'output' in schema:
                passed += 1
            else:
                failed += 1
            
            # Test 9: Error handling
            result = self.process({
                'operation': 'unknown_operation',
                'params': {}
            })
            
            if result.get('status') == 'error':
                passed += 1
            else:
                failed += 1
            
            # Test 10: Large rule set
            large_rules = generate_test_rules(50)
            result = self.process({
                'operation': 'detect_conflicts',
                'params': {'rules': large_rules}
            })
            
            if result.get('status') == 'success':
                passed += 1
            else:
                failed += 1
            
            logger.info(f"Module {self.name} tests completed: {passed} passed, {failed} failed")
            
        except Exception as e:
            logger.error(f"Test execution failed: {e}")
            failed += 1
        
        return {"passed": passed, "failed": failed}
    
    def _conflict_to_dict(self, conflict):
        """Convert conflict object to dictionary"""
        return {
            'rule1_id': conflict.rule1_id,
            'rule2_id': conflict.rule2_id,
            'rule1_text': conflict.rule1_text,
            'rule2_text': conflict.rule2_text,
            'conflict_type': conflict.conflict_type,
            'severity': conflict.severity,
            'description': conflict.description,
            'evidence': conflict.evidence,
            'confidence': conflict.confidence,
            'detected_at': conflict.detected_at.isoformat()
        }
    
    def close(self):
        """Clean up resources"""
        try:
            self.status = "closed"
            logger.info(f"Module {self.name} closed successfully")
        except Exception as e:
            logger.error(f"Module {self.name} close failed: {e}")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
