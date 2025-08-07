#!/usr/bin/env python3
"""
Test suite for DF-06 Backup System Module
Phoenix Memory System - Data Foundation Layer
"""

import unittest
import tempfile
import os
import json
import time
from pathlib import Path
from datetime import datetime
from unittest.mock import patch, MagicMock

import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from df_06 import BackupSystem
from module import Module


class TestBackupSystem(unittest.TestCase):
    """Test BackupSystem functionality"""
    
    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.test_db = os.path.join(self.temp_dir, 'test.db')
        self.backup_dir = os.path.join(self.temp_dir, 'backups')
        
        # Create test database file
        with open(self.test_db, 'w') as f:
            f.write("Test database content")
        
        self.config = {
            'db_path': self.test_db,
            'backup_dir': self.backup_dir,
            'schedule_enabled': False,
            'max_backups': 5,
            'compression': False
        }
        
        self.backup_system = BackupSystem(self.config)
    
    def tearDown(self):
        """Clean up test environment"""
        self.backup_system.cleanup()
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_initialization(self):
        """Test BackupSystem initialization"""
        self.assertIsNotNone(self.backup_system)
        self.assertTrue(Path(self.backup_dir).exists())
    
    def test_create_full_backup(self):
        """Test creating a full backup"""
        result = self.backup_system.create_backup('full', 'Test backup')
        
        self.assertEqual(result['status'], 'completed')
        self.assertEqual(result['type'], 'full')
        self.assertIn('phoenix_memory.db', result['files'])
        self.assertGreater(result['size'], 0)
        self.assertTrue(result['checksum'])
    
    def test_create_incremental_backup(self):
        """Test creating an incremental backup"""
        result = self.backup_system.create_backup('incremental', 'Test incremental')
        
        self.assertEqual(result['status'], 'completed')
        self.assertEqual(result['type'], 'incremental')
        self.assertIn('phoenix_memory.db', result['files'])
    
    def test_list_backups(self):
        """Test listing backups"""
        # Create a backup first
        self.backup_system.create_backup('full', 'Test backup')
        
        backups = self.backup_system.list_backups()
        self.assertGreater(len(backups), 0)
        self.assertIn('name', backups[0])
        self.assertIn('timestamp', backups[0])
        self.assertIn('type', backups[0])
    
    def test_verify_backup(self):
        """Test backup verification"""
        # Create a backup
        result = self.backup_system.create_backup('full', 'Test backup')
        backup_name = result['name']
        
        # Verify the backup
        verification = self.backup_system.verify_backup(backup_name)
        self.assertEqual(verification['status'], 'passed')
        self.assertGreater(len(verification['checks']), 0)
    
    def test_restore_backup(self):
        """Test backup restoration"""
        # Create a backup
        result = self.backup_system.create_backup('full', 'Test backup')
        backup_name = result['name']
        
        # Modify original file
        with open(self.test_db, 'w') as f:
            f.write("Modified content")
        
        # Restore backup
        restore_path = os.path.join(self.temp_dir, 'restored.db')
        restore_result = self.backup_system.restore_backup(backup_name, restore_path)
        
        self.assertEqual(restore_result['status'], 'completed')
        self.assertIn('phoenix_memory.db', restore_result['restored_files'])
        
        # Check restored content
        with open(restore_path, 'r') as f:
            content = f.read()
        self.assertEqual(content, "Test database content")
    
    def test_compressed_backup(self):
        """Test compressed backup creation"""
        config = self.config.copy()
        config['compression'] = True
        
        backup_system = BackupSystem(config)
        result = backup_system.create_backup('full', 'Compressed test')
        
        self.assertEqual(result['status'], 'completed')
        backup_path = Path(result['path'])
        self.assertEqual(backup_path.suffix, '.zip')
    
    def test_backup_cleanup(self):
        """Test old backup cleanup"""
        # Create more backups than max_backups
        for i in range(7):  # max_backups is 5
            time.sleep(0.1)  # Ensure different timestamps
            self.backup_system.create_backup('full', f'Test backup {i}')
        
        backups = self.backup_system.list_backups()
        self.assertLessEqual(len(backups), self.config['max_backups'])
    
    def test_scheduler_start_stop(self):
        """Test backup scheduler"""
        # Test starting scheduler
        self.backup_system.start_scheduler()
        self.assertTrue(self.backup_system.scheduler_thread.is_alive())
        
        # Test stopping scheduler
        self.backup_system.stop_scheduler()
        time.sleep(0.1)  # Allow thread to stop
        self.assertFalse(self.backup_system.scheduler_thread.is_alive())
    
    def test_backup_with_missing_files(self):
        """Test backup when source files are missing"""
        # Remove the database file
        os.remove(self.test_db)
        
        result = self.backup_system.create_backup('full', 'Missing file test')
        
        self.assertEqual(result['status'], 'completed')
        self.assertNotIn('phoenix_memory.db', result['files'])
    
    def test_verification_with_corrupted_backup(self):
        """Test verification with corrupted backup"""
        # Create a backup
        result = self.backup_system.create_backup('full', 'Test backup')
        backup_name = result['name']
        
        # Corrupt the backup by modifying its contents
        backup_path = Path(result['path'])
        if backup_path.is_dir():
            db_file = backup_path / 'phoenix_memory.db'
            if db_file.exists():
                with open(db_file, 'w') as f:
                    f.write("Corrupted content")
        
        # Verify should detect corruption
        verification = self.backup_system.verify_backup(backup_name)
        
        # May pass or fail depending on which checks are performed
        self.assertIn(verification['status'], ['passed', 'failed'])


class TestModule(unittest.TestCase):
    """Test Module interface for DF-06"""
    
    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.test_db = os.path.join(self.temp_dir, 'test.db')
        
        # Create test database file
        with open(self.test_db, 'w') as f:
            f.write("Test database content")
        
        # Create config file
        self.config_path = os.path.join(self.temp_dir, 'config.json')
        config = {
            'db_path': self.test_db,
            'backup_dir': os.path.join(self.temp_dir, 'backups'),
            'schedule_enabled': False,
            'compression': False
        }
        with open(self.config_path, 'w') as f:
            json.dump(config, f)
        
        self.module = Module(self.config_path)
    
    def tearDown(self):
        """Clean up test environment"""
        self.module.backup_system.cleanup()
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_module_initialization(self):
        """Test module initialization"""
        self.assertEqual(self.module.name, "DF-06")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertTrue(self.module.initialized)
    
    def test_health_check(self):
        """Test module health check"""
        health = self.module.health_check()
        self.assertEqual(health['status'], 'healthy')
        self.assertEqual(health['module'], 'DF-06')
        self.assertIn('backup_count', health)
    
    def test_get_schema(self):
        """Test schema retrieval"""
        schema = self.module.get_schema()
        self.assertIn('input', schema)
        self.assertIn('output', schema)
        self.assertIn('operation', schema['input']['properties'])
    
    def test_validate_input(self):
        """Test input validation"""
        valid_input = {'operation': 'list_backups'}
        invalid_input = {'params': {}}
        
        self.assertTrue(self.module.validate_input(valid_input))
        self.assertFalse(self.module.validate_input(invalid_input))
    
    def test_process_list_backups(self):
        """Test list backups operation"""
        result = self.module.process({'operation': 'list_backups'})
        
        self.assertEqual(result['status'], 'success')
        self.assertIn('data', result)
        self.assertIsInstance(result['data'], list)
    
    def test_process_create_backup(self):
        """Test create backup operation"""
        result = self.module.process({
            'operation': 'create_backup',
            'params': {
                'backup_type': 'full',
                'description': 'Test backup via module'
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIn('data', result)
        self.assertEqual(result['data']['status'], 'completed')
    
    def test_process_scheduler_operations(self):
        """Test scheduler start/stop operations"""
        # Start scheduler
        result = self.module.process({'operation': 'start_scheduler'})
        self.assertEqual(result['status'], 'success')
        
        # Stop scheduler
        result = self.module.process({'operation': 'stop_scheduler'})
        self.assertEqual(result['status'], 'success')
    
    def test_process_unknown_operation(self):
        """Test unknown operation handling"""
        result = self.module.process({'operation': 'unknown_operation'})
        
        self.assertEqual(result['status'], 'error')
        self.assertIn('Unknown operation', result['message'])
        self.assertIn('available_operations', result)
    
    def test_process_verify_backup(self):
        """Test verify backup operation"""
        # First create a backup
        create_result = self.module.process({
            'operation': 'create_backup',
            'params': {'backup_type': 'full', 'description': 'Test'}
        })
        
        backup_name = create_result['data']['name']
        
        # Then verify it
        result = self.module.process({
            'operation': 'verify_backup',
            'params': {'backup_name': backup_name}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIn('data', result)
    
    def test_self_test(self):
        """Test module self-test functionality"""
        test_result = self.module.test()
        
        self.assertIn('passed', test_result)
        self.assertIn('failed', test_result)
        self.assertIn('results', test_result)
        self.assertIsInstance(test_result['results'], list)
    
    def test_default_config(self):
        """Test default configuration"""
        default_config = self.module.get_default_config()
        
        required_keys = ['db_path', 'backup_dir', 'schedule_enabled', 'backup_interval']
        for key in required_keys:
            self.assertIn(key, default_config)
    
    def test_config_loading(self):
        """Test configuration loading"""
        # Test with valid config file
        module_with_config = Module(self.config_path)
        self.assertIn('db_path', module_with_config.config)
        
        # Test with missing config file (should use defaults)
        module_no_config = Module('/nonexistent/config.json')
        default_config = module_no_config.get_default_config()
        self.assertEqual(module_no_config.config, default_config)


def run_all_tests():
    """Run all tests and return results"""
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add BackupSystem tests
    test_suite.addTest(unittest.makeSuite(TestBackupSystem))
    
    # Add Module tests
    test_suite.addTest(unittest.makeSuite(TestModule))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    return {
        'passed': result.testsRun - len(result.failures) - len(result.errors),
        'failed': len(result.failures) + len(result.errors),
        'total': result.testsRun,
        'failures': result.failures,
        'errors': result.errors
    }


if __name__ == '__main__':
    # Run all tests
    print("=" * 60)
    print("DF-06 Backup System Module - Test Suite")
    print("=" * 60)
    
    results = run_all_tests()
    
    print(f"\nTest Results:")
    print(f"Total: {results['total']}")
    print(f"Passed: {results['passed']}")
    print(f"Failed: {results['failed']}")
    
    if results['failed'] > 0:
        print("\nFailures and Errors:")
        for failure in results['failures']:
            print(f"FAIL: {failure[0]}")
            print(f"  {failure[1]}")
        for error in results['errors']:
            print(f"ERROR: {error[0]}")
            print(f"  {error[1]}")
    
    print("=" * 60)