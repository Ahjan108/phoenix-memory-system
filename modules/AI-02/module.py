#!/usr/bin/env python3
"""
AI-02 Module - Standard Interface Implementation
Phoenix Memory System - Pattern Recognizer
"""

import logging
from datetime import datetime
from ai_02 import PatternRecognizer, generate_test_data

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for AI-02 Pattern Recognizer Module"""
    
    def __init__(self, config_path=None):
        self.name = "AI-02"
        self.version = "1.0.0"
        self.status = "initialized"
        self.recognizer = PatternRecognizer()
        self.status = "ready"
        logger.info(f"Module {self.name} initialized successfully")
    
    def health_check(self):
        """Return module health status"""
        try:
            stats = self.recognizer.get_statistics()
            return {
                "status": "healthy",
                "module": self.name,
                "version": self.version,
                "statistics": stats
            }
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}
    
    def process(self, input_data):
        """Main processing function"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'detect_text_patterns':
                text = params.get('text', '')
                result = self.recognizer.detect_text_patterns(text)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'analyze_behavior_patterns':
                events = params.get('events', [])
                result = self.recognizer.analyze_behavior_patterns(events)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_statistics':
                result = self.recognizer.get_statistics()
                return {"result": result, "status": "success", "operation": operation}
            
            else:
                return {
                    "status": "error",
                    "message": f"Unknown operation: {operation}",
                    "supported_operations": ["detect_text_patterns", "analyze_behavior_patterns", "get_statistics"]
                }
        except Exception as e:
            return {"status": "error", "message": str(e), "operation": operation}
    
    def get_schema(self):
        """Return input/output schema"""
        return {
            "input": {
                "type": "object",
                "required": ["operation"],
                "properties": {
                    "operation": {"type": "string", "enum": ["detect_text_patterns", "analyze_behavior_patterns", "get_statistics"]},
                    "params": {"type": "object"}
                }
            },
            "output": {
                "type": "object",
                "properties": {
                    "status": {"type": "string"},
                    "result": {"type": "object"},
                    "operation": {"type": "string"}
                }
            }
        }
    
    def test(self):
        """Run self-tests"""
        passed = 0
        failed = 0
        
        try:
            # Test 1: Health check
            health = self.health_check()
            if health.get('status') == 'healthy':
                passed += 1
            else:
                failed += 1
            
            # Test 2: Text pattern detection
            test_data = generate_test_data()
            result = self.process({
                "operation": "detect_text_patterns",
                "params": {"text": test_data['text']}
            })
            if result['status'] == 'success':
                passed += 1
            else:
                failed += 1
            
            # Test 3: Behavior analysis
            result = self.process({
                "operation": "analyze_behavior_patterns",
                "params": {"events": test_data['events']}
            })
            if result['status'] == 'success':
                passed += 1
            else:
                failed += 1
                
        except Exception as e:
            failed += 1
        
        return {"passed": passed, "failed": failed, "total": passed + failed}
    
    def close(self):
        """Clean up resources"""
        if self.recognizer:
            self.recognizer.close()
        self.status = "closed"
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()