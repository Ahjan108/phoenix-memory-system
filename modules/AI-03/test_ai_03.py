#!/usr/bin/env python3
"""
AI-03: Evolution Tracker Tests
Phoenix Memory System - Test suite for evolution tracking functionality
"""

import unittest
import tempfile
import os
from datetime import datetime, timedelta
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

from ai_03 import EvolutionTracker, EvolutionEvent, Trend, generate_test_data
from module import Module


class TestEvolutionTracker(unittest.TestCase):
    """Test cases for EvolutionTracker class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.tracker = EvolutionTracker(db_path=self.temp_db.name)
    
    def tearDown(self):
        """Clean up test fixtures"""
        self.tracker.close()
        os.unlink(self.temp_db.name)
    
    def test_initialization(self):
        """Test tracker initialization"""
        self.assertIsNotNone(self.tracker)
        self.assertIsNotNone(self.tracker.connection)
    
    def test_track_change_numeric(self):
        """Test tracking numeric changes"""
        event = self.tracker.track_change(
            entity_id="test_entity",
            entity_type="metric",
            change_type="value",
            old_value=10,
            new_value=15
        )
        
        self.assertIsInstance(event, EvolutionEvent)
        self.assertEqual(event.entity_id, "test_entity")
        self.assertEqual(event.old_value, 10)
        self.assertEqual(event.new_value, 15)
        self.assertGreater(event.magnitude, 0)
    
    def test_track_change_string(self):
        """Test tracking string changes"""
        event = self.tracker.track_change(
            entity_id="test_entity",
            entity_type="text",
            change_type="content",
            old_value="hello world",
            new_value="hello universe"
        )
        
        self.assertIsInstance(event, EvolutionEvent)
        self.assertGreater(event.magnitude, 0)
    
    def test_magnitude_calculation(self):
        """Test magnitude calculation for different types"""
        # Numeric
        mag1 = self.tracker._calculate_magnitude(10, 15, "numeric")
        self.assertEqual(mag1, 0.5)  # 50% increase
        
        # String (no change)
        mag2 = self.tracker._calculate_magnitude("same", "same", "string")
        self.assertEqual(mag2, 0.0)
        
        # Boolean
        mag3 = self.tracker._calculate_magnitude(True, False, "boolean")
        self.assertEqual(mag3, 1.0)
    
    def test_evolution_history(self):
        """Test getting evolution history"""
        # Track multiple changes
        for i in range(5):
            self.tracker.track_change(
                entity_id="test_entity",
                entity_type="metric",
                change_type="value",
                old_value=i,
                new_value=i+1
            )
        
        history = self.tracker.get_evolution_history("test_entity")
        self.assertEqual(len(history), 5)
        self.assertEqual(history[0]['entity_id'], "test_entity")
    
    def test_trend_detection(self):
        """Test trend detection"""
        # Create increasing trend
        for i in range(5):
            self.tracker.track_change(
                entity_id="trend_entity",
                entity_type="metric", 
                change_type="performance",
                old_value=i,
                new_value=i+2
            )
        
        trends = self.tracker.get_trends(entity_id="trend_entity")
        self.assertGreater(len(trends), 0)
        
        # Should detect increasing trend
        increasing_trends = [t for t in trends if t['direction'] == 'increasing']
        self.assertGreater(len(increasing_trends), 0)
    
    def test_future_prediction(self):
        """Test future state prediction"""
        # Create predictable trend
        for i in range(5):
            self.tracker.track_change(
                entity_id="predict_entity",
                entity_type="metric",
                change_type="growth",
                old_value=i*10,
                new_value=(i+1)*10
            )
        
        prediction = self.tracker.predict_future_state("predict_entity", 24)
        
        self.assertIn("prediction_time", prediction)
        self.assertIn("primary_trend", prediction)
        self.assertIn("predicted_change", prediction)
    
    def test_statistics(self):
        """Test statistics generation"""
        # Add some events
        for i in range(3):
            self.tracker.track_change(
                entity_id=f"entity_{i}",
                entity_type="test",
                change_type="metric",
                old_value=i,
                new_value=i+1
            )
        
        stats = self.tracker.get_statistics()
        
        self.assertIn("total_events", stats)
        self.assertIn("total_trends", stats)
        self.assertGreaterEqual(stats["total_events"], 3)


class TestModule(unittest.TestCase):
    """Test cases for Module class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.module = Module()
    
    def tearDown(self):
        """Clean up test fixtures"""
        self.module.close()
    
    def test_initialization(self):
        """Test module initialization"""
        self.assertEqual(self.module.name, "AI-03")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertTrue(self.module.initialized)
    
    def test_health_check(self):
        """Test health check"""
        health = self.module.health_check()
        self.assertEqual(health["status"], "healthy")
        self.assertEqual(health["module"], "AI-03")
    
    def test_track_change_operation(self):
        """Test track_change operation"""
        result = self.module.process({
            "operation": "track_change",
            "params": {
                "entity_id": "test_user",
                "entity_type": "user",
                "change_type": "activity",
                "old_value": 5,
                "new_value": 8
            }
        })
        
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["operation"], "track_change")
        self.assertIn("event_tracked", result["result"])
        self.assertTrue(result["result"]["event_tracked"])
    
    def test_get_evolution_history_operation(self):
        """Test get_evolution_history operation"""
        # First track some changes
        for i in range(3):
            self.module.process({
                "operation": "track_change",
                "params": {
                    "entity_id": "history_test",
                    "entity_type": "metric",
                    "change_type": "value",
                    "old_value": i,
                    "new_value": i+1
                }
            })
        
        result = self.module.process({
            "operation": "get_evolution_history",
            "params": {
                "entity_id": "history_test",
                "days": 7
            }
        })
        
        self.assertEqual(result["status"], "success")
        self.assertIn("history", result["result"])
        self.assertGreaterEqual(len(result["result"]["history"]), 3)
    
    def test_get_trends_operation(self):
        """Test get_trends operation"""
        # Create trend data
        for i in range(4):
            self.module.process({
                "operation": "track_change",
                "params": {
                    "entity_id": "trend_test",
                    "entity_type": "performance",
                    "change_type": "speed",
                    "old_value": i*100,
                    "new_value": (i+1)*100
                }
            })
        
        result = self.module.process({
            "operation": "get_trends",
            "params": {
                "entity_id": "trend_test"
            }
        })
        
        self.assertEqual(result["status"], "success")
        self.assertIn("trends", result["result"])
    
    def test_predict_future_state_operation(self):
        """Test predict_future_state operation"""
        # Create predictable pattern
        for i in range(4):
            self.module.process({
                "operation": "track_change",
                "params": {
                    "entity_id": "prediction_test",
                    "entity_type": "growth",
                    "change_type": "revenue",
                    "old_value": i*1000,
                    "new_value": (i+1)*1000
                }
            })
        
        result = self.module.process({
            "operation": "predict_future_state",
            "params": {
                "entity_id": "prediction_test",
                "horizon_hours": 48
            }
        })
        
        self.assertEqual(result["status"], "success")
        self.assertIn("prediction_time", result["result"])
    
    def test_get_statistics_operation(self):
        """Test get_statistics operation"""
        result = self.module.process({
            "operation": "get_statistics"
        })
        
        self.assertEqual(result["status"], "success")
        self.assertIn("total_events", result["result"])
        self.assertIn("total_trends", result["result"])
    
    def test_invalid_operation(self):
        """Test invalid operation handling"""
        result = self.module.process({
            "operation": "invalid_operation"
        })
        
        self.assertEqual(result["status"], "error")
        self.assertIn("Unknown operation", result["message"])
    
    def test_missing_parameters(self):
        """Test missing parameters handling"""
        result = self.module.process({
            "operation": "track_change",
            "params": {}
        })
        
        self.assertEqual(result["status"], "error")
        self.assertIn("required", result["message"])
    
    def test_schema(self):
        """Test schema retrieval"""
        schema = self.module.get_schema()
        self.assertIn("input", schema)
        self.assertIn("output", schema)
        self.assertIn("operation", schema["input"]["properties"])
    
    def test_config_loading(self):
        """Test configuration loading"""
        config = self.module.get_default_config()
        self.assertIn("db_path", config)
        self.assertIn("evolution_window_hours", config)
        self.assertIn("min_data_points", config)


def run_all_tests():
    """Run all tests and return results"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestEvolutionTracker))
    suite.addTests(loader.loadTestsFromTestCase(TestModule))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return results
    return {
        "passed": result.testsRun - len(result.failures) - len(result.errors),
        "failed": len(result.failures) + len(result.errors),
        "total": result.testsRun
    }


if __name__ == "__main__":
    # Run tests
    results = run_all_tests()
    print(f"\nTest Results: {results['passed']} passed, {results['failed']} failed out of {results['total']} total")
    
    # Exit with error code if any tests failed
    exit(1 if results['failed'] > 0 else 0)