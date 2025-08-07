#!/usr/bin/env python3
"""
AI-03 Module - Standard Interface Implementation
Phoenix Memory System - Evolution Tracker
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from ai_03 import EvolutionTracker, generate_test_data

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for AI-03 Evolution Tracker Module"""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize module with optional config"""
        self.name = "AI-03"
        self.version = "1.0.0"
        self.description = "Evolution Tracker - Change detection and evolution monitoring"
        self.config = self.load_config(config_path) if config_path else self.get_default_config()
        self.tracker = None
        self.initialized = True
        
        # Initialize evolution tracker
        db_path = self.config.get('db_path', 'evolution_tracker.db')
        
        try:
            self.tracker = EvolutionTracker(db_path=db_path)
            logger.info(f"Module {self.name} v{self.version} initialized successfully")
        except Exception as e:
            self.initialized = False
            logger.error(f"Module {self.name} initialization failed: {e}")
            raise
    
    def load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to load config from {config_path}: {e}")
            return self.get_default_config()
    
    def get_default_config(self) -> Dict[str, Any]:
        """Return default configuration"""
        return {
            "db_path": "evolution_tracker.db",
            "evolution_window_hours": 24,
            "min_data_points": 3,
            "trend_confidence_threshold": 0.5,
            "debug": False,
            "timeout": 30
        }
    
    def health_check(self) -> Dict[str, Any]:
        """Check module health status"""
        try:
            if not self.tracker or not self.initialized:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Evolution tracker not initialized",
                    "timestamp": datetime.now().isoformat()
                }
            
            # Test basic functionality
            test_data = generate_test_data()
            sample_change = test_data["sample_changes"][0]
            
            # Track a test change
            event = self.tracker.track_change(
                entity_id="health_check_test",
                entity_type="test",
                change_type="test_metric",
                old_value=10,
                new_value=15
            )
            
            # Get statistics
            stats = self.tracker.get_statistics()
            
            return {
                "status": "healthy",
                "module": self.name,
                "version": self.version,
                "initialized": self.initialized,
                "test_event_tracked": bool(event),
                "total_events": stats.get("total_events", 0),
                "database_status": "connected",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Main processing function"""
        try:
            if not self.tracker:
                return {"status": "error", "message": "Evolution tracker not initialized"}
            
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'track_change':
                entity_id = params.get('entity_id')
                entity_type = params.get('entity_type')
                change_type = params.get('change_type')
                old_value = params.get('old_value')
                new_value = params.get('new_value')
                metadata = params.get('metadata', {})
                
                if not all([entity_id, entity_type, change_type]):
                    return {"status": "error", "message": "entity_id, entity_type, and change_type are required"}
                
                event = self.tracker.track_change(
                    entity_id=entity_id,
                    entity_type=entity_type,
                    change_type=change_type,
                    old_value=old_value,
                    new_value=new_value,
                    metadata=metadata
                )
                
                return {
                    "status": "success",
                    "operation": operation,
                    "result": {
                        "event_tracked": True,
                        "magnitude": event.magnitude,
                        "timestamp": event.timestamp.isoformat()
                    },
                    "timestamp": datetime.now().isoformat()
                }
            
            elif operation == 'get_evolution_history':
                entity_id = params.get('entity_id')
                days = params.get('days', 7)
                
                if not entity_id:
                    return {"status": "error", "message": "entity_id parameter is required"}
                
                history = self.tracker.get_evolution_history(entity_id, days)
                
                return {
                    "status": "success",
                    "operation": operation,
                    "result": {
                        "entity_id": entity_id,
                        "history": history,
                        "total_events": len(history),
                        "days_covered": days
                    },
                    "timestamp": datetime.now().isoformat()
                }
            
            elif operation == 'get_trends':
                entity_id = params.get('entity_id')
                trend_type = params.get('trend_type')
                
                trends = self.tracker.get_trends(entity_id=entity_id, trend_type=trend_type)
                
                return {
                    "status": "success",
                    "operation": operation,
                    "result": {
                        "trends": trends,
                        "total_trends": len(trends),
                        "filters": {
                            "entity_id": entity_id,
                            "trend_type": trend_type
                        }
                    },
                    "timestamp": datetime.now().isoformat()
                }
            
            elif operation == 'predict_future_state':
                entity_id = params.get('entity_id')
                horizon_hours = params.get('horizon_hours', 24)
                
                if not entity_id:
                    return {"status": "error", "message": "entity_id parameter is required"}
                
                prediction = self.tracker.predict_future_state(entity_id, horizon_hours)
                
                return {
                    "status": "success",
                    "operation": operation,
                    "result": prediction,
                    "timestamp": datetime.now().isoformat()
                }
            
            elif operation == 'get_statistics':
                stats = self.tracker.get_statistics()
                
                return {
                    "status": "success",
                    "operation": operation,
                    "result": stats,
                    "timestamp": datetime.now().isoformat()
                }
            
            else:
                return {
                    "status": "error",
                    "message": f"Unknown operation: {operation}",
                    "supported_operations": [
                        "track_change",
                        "get_evolution_history",
                        "get_trends",
                        "predict_future_state",
                        "get_statistics"
                    ]
                }
                
        except Exception as e:
            logger.error(f"Processing failed: {e}")
            return {
                "status": "error",
                "message": str(e),
                "operation": operation,
                "timestamp": datetime.now().isoformat()
            }
    
    def validate_input(self, input_data: Dict) -> bool:
        """Validate input against schema"""
        if not isinstance(input_data, dict):
            return False
        
        operation = input_data.get('operation')
        if not operation:
            return False
        
        # Validate operation-specific requirements
        params = input_data.get('params', {})
        
        if operation == 'track_change':
            required = ['entity_id', 'entity_type', 'change_type']
            return all(param in params for param in required)
        elif operation in ['get_evolution_history', 'predict_future_state']:
            return 'entity_id' in params
        
        return True
    
    def get_schema(self) -> Dict[str, Any]:
        """Return input/output schema"""
        return {
            "input": {
                "type": "object",
                "required": ["operation"],
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": [
                            "track_change",
                            "get_evolution_history",
                            "get_trends",
                            "predict_future_state",
                            "get_statistics"
                        ],
                        "description": "Operation to perform"
                    },
                    "params": {
                        "type": "object",
                        "description": "Operation-specific parameters"
                    }
                }
            },
            "output": {
                "type": "object",
                "properties": {
                    "status": {"type": "string"},
                    "operation": {"type": "string"},
                    "result": {"type": "object"},
                    "message": {"type": "string"},
                    "timestamp": {"type": "string"}
                }
            }
        }
    
    def test(self) -> Dict[str, int]:
        """Run self-tests"""
        from test_ai_03 import run_all_tests
        return run_all_tests()
    
    def close(self):
        """Clean up resources"""
        if self.tracker:
            self.tracker.close()
        logger.info(f"Module {self.name} closed")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()