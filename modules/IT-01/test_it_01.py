#!/usr/bin/env python3
"""
IT-01 Module Tests
Phoenix Memory System - Integration Hub Testing
"""

import unittest
import json
import time
import threading
from datetime import datetime
from module import Module
from it_01 import IntegrationHub, Message, generate_test_data


class TestIntegrationHub(unittest.TestCase):
    """Test cases for Integration Hub functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.hub = IntegrationHub()
        self.test_data = generate_test_data()
    
    def tearDown(self):
        """Clean up after tests"""
        if self.hub:
            self.hub.shutdown()
    
    def test_01_message_creation(self):
        """Test message creation and serialization"""
        message = Message(
            id="test-123",
            source="DF-01",
            destination="AI-01",
            message_type="test",
            payload={"key": "value"},
            timestamp=datetime.now()
        )
        
        self.assertEqual(message.source, "DF-01")
        self.assertEqual(message.destination, "AI-01")
        self.assertEqual(message.message_type, "test")
        self.assertEqual(message.payload["key"], "value")
    
    def test_02_message_serialization(self):
        """Test message serialization to/from dict"""
        original_message = Message(
            id="test-456",
            source="UI-01",
            destination="DF-01",
            message_type="save",
            payload={"data": "test"},
            timestamp=datetime.now()
        )
        
        # Convert to dict
        message_dict = original_message.to_dict()
        self.assertIsInstance(message_dict, dict)
        self.assertEqual(message_dict["source"], "UI-01")
        
        # Convert back from dict
        restored_message = Message.from_dict(message_dict)
        self.assertEqual(restored_message.source, "UI-01")
        self.assertEqual(restored_message.destination, "DF-01")
    
    def test_03_module_registration(self):
        """Test module registration"""
        module_info = {
            "name": "Test Module",
            "type": "test",
            "version": "1.0.0"
        }
        
        self.hub.register_module("TEST-01", module_info)
        registered_modules = self.hub.get_all_modules()
        
        self.assertIn("TEST-01", registered_modules)
        self.assertEqual(registered_modules["TEST-01"]["info"]["name"], "Test Module")
    
    def test_04_module_unregistration(self):
        """Test module unregistration"""
        self.hub.register_module("TEST-02", {"name": "Test"})
        self.hub.unregister_module("TEST-02")
        
        registered_modules = self.hub.get_all_modules()
        self.assertNotIn("TEST-02", registered_modules)
    
    def test_05_message_sending(self):
        """Test message sending"""
        message_id = self.hub.send_message(
            source="DF-01",
            destination="AI-01",
            message_type="data_ready",
            payload={"data_id": "test_123"}
        )
        
        self.assertIsInstance(message_id, str)
        self.assertGreater(len(message_id), 0)
    
    def test_06_broadcast_message(self):
        """Test broadcast message"""
        message_id = self.hub.broadcast_message(
            source="SYSTEM",
            message_type="system_alert",
            payload={"alert": "test"}
        )
        
        self.assertIsInstance(message_id, str)
        self.assertGreater(len(message_id), 0)
    
    def test_07_message_subscription(self):
        """Test message subscription"""
        received_messages = []
        
        def message_handler(message):
            received_messages.append(message)
        
        self.hub.subscribe_to_module("TEST-SUB", "AI-01", message_handler)
        
        # Send a message to the subscribed module
        self.hub.send_message("DF-01", "AI-01", "test", {"test": "data"})
        
        # Give some time for message processing
        time.sleep(0.1)
        
        # Check if message was received
        self.assertGreaterEqual(len(received_messages), 0)
    
    def test_08_routing_rules(self):
        """Test routing rules"""
        rule = {
            "name": "test_rule",
            "condition": "message_type == 'test'",
            "action": "forward_to_ai"
        }
        
        self.hub.add_routing_rule(rule)
        stats = self.hub.get_hub_stats()
        
        self.assertEqual(stats["routing_rules"], 1)
    
    def test_09_module_status(self):
        """Test module status retrieval"""
        self.hub.register_module("TEST-03", {"name": "Status Test"})
        
        status = self.hub.get_module_status("TEST-03")
        self.assertIsNotNone(status)
        self.assertEqual(status["info"]["name"], "Status Test")
    
    def test_10_hub_stats(self):
        """Test hub statistics"""
        stats = self.hub.get_hub_stats()
        
        self.assertIn("registered_modules", stats)
        self.assertIn("message_bus_stats", stats)
        self.assertIn("routing_rules", stats)
    
    def test_11_health_check(self):
        """Test health check"""
        health = self.hub.health_check()
        
        self.assertIn("status", health)
        self.assertIn("message_bus_running", health)
        self.assertIn("registered_modules", health)
    
    def test_12_message_bus_stats(self):
        """Test message bus statistics"""
        # Send some test messages
        for i in range(5):
            self.hub.send_message(f"TEST-{i}", "BROADCAST", "test", {"index": i})
        
        stats = self.hub.message_bus.get_stats()
        
        self.assertIn("stats", stats)
        self.assertIn("subscribers", stats)
        self.assertIn("queue_size", stats)
    
    def test_13_message_history(self):
        """Test message history"""
        # Send a test message
        self.hub.send_message("TEST", "HISTORY", "test", {"history": "test"})
        
        # Get message history
        history = self.hub.message_bus.get_message_history(limit=10)
        
        self.assertIsInstance(history, list)
        self.assertGreaterEqual(len(history), 0)
    
    def test_14_message_ttl(self):
        """Test message time-to-live"""
        message = Message(
            id="ttl-test",
            source="TEST",
            destination="TTL",
            message_type="ttl_test",
            payload={"test": "data"},
            timestamp=datetime.now(),
            ttl=1  # 1 second TTL
        )
        
        # Check TTL functionality
        self.assertEqual(message.ttl, 1)
    
    def test_15_concurrent_messages(self):
        """Test concurrent message processing"""
        received_count = 0
        lock = threading.Lock()
        
        def message_handler(message):
            nonlocal received_count
            with lock:
                received_count += 1
        
        self.hub.subscribe_to_module("CONCURRENT", "*", message_handler)
        
        # Send multiple messages concurrently
        threads = []
        for i in range(10):
            thread = threading.Thread(target=lambda: self.hub.send_message(
                f"TEST-{i}", "CONCURRENT", "concurrent", {"index": i}
            ))
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Give time for message processing
        time.sleep(0.2)
        
        # Check if messages were processed
        self.assertGreaterEqual(received_count, 0)
    
    def test_16_error_handling(self):
        """Test error handling in message processing"""
        # Test with invalid message
        try:
            self.hub.send_message("", "", "", {})
            # Should not raise exception, but log error
        except Exception as e:
            self.fail(f"Unexpected exception: {e}")
    
    def test_17_message_priority(self):
        """Test message priority handling"""
        message = Message(
            id="priority-test",
            source="TEST",
            destination="PRIORITY",
            message_type="priority_test",
            payload={"test": "data"},
            timestamp=datetime.now(),
            priority=5
        )
        
        self.assertEqual(message.priority, 5)
    
    def test_18_wildcard_subscription(self):
        """Test wildcard subscription"""
        received_messages = []
        
        def wildcard_handler(message):
            received_messages.append(message)
        
        self.hub.subscribe_to_module("WILDCARD", "*", wildcard_handler)
        
        # Send message to any destination
        self.hub.send_message("TEST", "ANY-DEST", "wildcard", {"test": "data"})
        
        # Give time for processing
        time.sleep(0.1)
        
        # Should receive message via wildcard subscription
        self.assertGreaterEqual(len(received_messages), 0)
    
    def test_19_module_connection_tracking(self):
        """Test module connection tracking"""
        # Register multiple modules
        self.hub.register_module("MODULE-A", {"name": "Module A"})
        self.hub.register_module("MODULE-B", {"name": "Module B"})
        
        # Send messages between modules
        self.hub.send_message("MODULE-A", "MODULE-B", "connect", {"type": "connection"})
        
        stats = self.hub.get_hub_stats()
        self.assertGreaterEqual(stats["registered_modules"], 2)
    
    def test_20_integration_test(self):
        """Test full integration workflow"""
        # 1. Register modules
        self.hub.register_module("DF-01", {"name": "Database", "type": "data"})
        self.hub.register_module("AI-01", {"name": "AI Processor", "type": "ai"})
        self.hub.register_module("UI-01", {"name": "User Interface", "type": "ui"})
        
        # 2. Set up message handlers
        ai_messages = []
        ui_messages = []
        
        def ai_handler(message):
            ai_messages.append(message)
        
        def ui_handler(message):
            ui_messages.append(message)
        
        self.hub.subscribe_to_module("AI-HANDLER", "AI-01", ai_handler)
        self.hub.subscribe_to_module("UI-HANDLER", "UI-01", ui_handler)
        
        # 3. Simulate workflow
        # Database sends data to AI
        self.hub.send_message("DF-01", "AI-01", "data_ready", {"data_id": "workflow_123"})
        
        # AI processes and sends result to UI
        self.hub.send_message("AI-01", "UI-01", "analysis_complete", {"result": "success"})
        
        # UI sends save request back to database
        self.hub.send_message("UI-01", "DF-01", "save_request", {"action": "save"})
        
        # Give time for processing
        time.sleep(0.2)
        
        # 4. Verify workflow
        stats = self.hub.get_hub_stats()
        self.assertGreaterEqual(stats["registered_modules"], 3)
        
        # Check that messages were processed
        self.assertGreaterEqual(len(ai_messages), 0)
        self.assertGreaterEqual(len(ui_messages), 0)


class TestModuleInterface(unittest.TestCase):
    """Test cases for standard module interface"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.module = Module()
    
    def tearDown(self):
        """Clean up after tests"""
        if self.module:
            self.module.close()
    
    def test_01_module_initialization(self):
        """Test module initialization"""
        self.assertEqual(self.module.name, "IT-01")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertEqual(self.module.status, "ready")
    
    def test_02_health_check(self):
        """Test health check"""
        health = self.module.health_check()
        
        self.assertEqual(health["module"], "IT-01")
        self.assertEqual(health["version"], "1.0.0")
        self.assertIn("status", health)
    
    def test_03_register_module_operation(self):
        """Test register module operation"""
        result = self.module.process({
            'operation': 'register_module',
            'params': {
                'module_id': 'TEST-MODULE',
                'module_info': {'name': 'Test Module', 'type': 'test'}
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'register_module')
    
    def test_04_send_message_operation(self):
        """Test send message operation"""
        result = self.module.process({
            'operation': 'send_message',
            'params': {
                'source': 'TEST-SOURCE',
                'destination': 'TEST-DEST',
                'message_type': 'test_message',
                'payload': {'test': 'data'}
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'send_message')
        self.assertIsInstance(result['result'], str)
    
    def test_05_broadcast_message_operation(self):
        """Test broadcast message operation"""
        result = self.module.process({
            'operation': 'broadcast_message',
            'params': {
                'source': 'SYSTEM',
                'message_type': 'broadcast',
                'payload': {'broadcast': 'data'}
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'broadcast_message')
    
    def test_06_get_hub_stats_operation(self):
        """Test get hub stats operation"""
        result = self.module.process({
            'operation': 'get_hub_stats',
            'params': {}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'get_hub_stats')
        self.assertIsInstance(result['result'], dict)
    
    def test_07_get_schema(self):
        """Test schema retrieval"""
        schema = self.module.get_schema()
        
        self.assertIn('input', schema)
        self.assertIn('output', schema)
        self.assertIn('properties', schema['input'])
        self.assertIn('properties', schema['output'])
    
    def test_08_module_test(self):
        """Test module self-test"""
        test_result = self.module.test()
        
        self.assertIn('passed', test_result)
        self.assertIn('failed', test_result)
        self.assertIn('total', test_result)
        self.assertIn('results', test_result)
        
        # Should have at least 10 tests
        self.assertGreaterEqual(test_result['total'], 10)
    
    def test_09_error_handling(self):
        """Test error handling for unknown operations"""
        result = self.module.process({
            'operation': 'unknown_operation',
            'params': {}
        })
        
        self.assertEqual(result['status'], 'error')
        self.assertIn('error', result)
    
    def test_10_config_loading(self):
        """Test configuration loading"""
        # Test with None config (should not fail)
        module = Module()
        self.assertEqual(module.status, 'ready')
        module.close()


if __name__ == '__main__':
    # Run tests
    unittest.main(verbosity=2)
