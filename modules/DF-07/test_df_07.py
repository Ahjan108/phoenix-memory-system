#!/usr/bin/env python3
"""
Test suite for DF-07 Export System Module
Phoenix Memory System - Data Foundation Layer
"""

import unittest
import tempfile
import os
import json
import csv
from pathlib import Path
from unittest.mock import patch, MagicMock

import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from df_07 import ExportSystem, ExportConfig, ExportResult
from module import Module


class TestExportSystem(unittest.TestCase):
    """Test ExportSystem functionality"""
    
    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.test_db = os.path.join(self.temp_dir, 'test.db')
        self.export_dir = os.path.join(self.temp_dir, 'exports')
        
        # Create test database with sample data
        import sqlite3
        conn = sqlite3.connect(self.test_db)
        
        # Create test table
        conn.execute('''
            CREATE TABLE test_data (
                id INTEGER PRIMARY KEY,
                name TEXT,
                value INTEGER,
                created_at TEXT
            )
        ''')
        
        # Insert test data
        test_records = [
            (1, 'Record 1', 100, '2024-01-01 10:00:00'),
            (2, 'Record 2', 200, '2024-01-02 11:00:00'),
            (3, 'Record 3', 300, '2024-01-03 12:00:00')
        ]
        
        conn.executemany(
            'INSERT INTO test_data (id, name, value, created_at) VALUES (?, ?, ?, ?)',
            test_records
        )
        
        conn.commit()
        conn.close()
        
        self.config = {
            'db_path': self.test_db,
            'export_dir': self.export_dir,
            'max_records_per_file': 100000,
            'compression_enabled': True
        }
        
        self.export_system = ExportSystem(self.config)
    
    def tearDown(self):
        """Clean up test environment"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_initialization(self):
        """Test ExportSystem initialization"""
        self.assertIsNotNone(self.export_system)
        self.assertTrue(Path(self.export_dir).exists())
    
    def test_get_available_tables(self):
        """Test getting available tables"""
        tables = self.export_system.get_available_tables()
        self.assertIn('test_data', tables)
    
    def test_get_table_schema(self):
        """Test getting table schema"""
        schema = self.export_system.get_table_schema('test_data')
        
        self.assertEqual(schema['table_name'], 'test_data')
        self.assertEqual(schema['row_count'], 3)
        self.assertGreater(len(schema['columns']), 0)
        
        # Check specific columns
        column_names = [col['name'] for col in schema['columns']]
        self.assertIn('id', column_names)
        self.assertIn('name', column_names)
        self.assertIn('value', column_names)
    
    def test_export_csv(self):
        """Test CSV export"""
        output_path = os.path.join(self.export_dir, 'test_export.csv')
        
        config = ExportConfig(
            format='csv',
            output_path=output_path,
            include_metadata=False
        )
        
        result = self.export_system.export_data('test_data', config)
        
        self.assertTrue(result.success)
        self.assertEqual(result.record_count, 3)
        self.assertTrue(os.path.exists(output_path))
        
        # Verify CSV content
        with open(output_path, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            self.assertEqual(len(rows), 3)
            self.assertEqual(rows[0]['name'], 'Record 1')
    
    def test_export_json(self):
        """Test JSON export"""
        output_path = os.path.join(self.export_dir, 'test_export.json')
        
        config = ExportConfig(
            format='json',
            output_path=output_path,
            include_metadata=True
        )
        
        result = self.export_system.export_data('test_data', config)
        
        self.assertTrue(result.success)
        self.assertTrue(os.path.exists(output_path))
        
        # Verify JSON content
        with open(output_path, 'r') as f:
            data = json.load(f)
            self.assertIn('data', data)
            self.assertIn('record_count', data)
            self.assertEqual(len(data['data']), 3)
    
    def test_export_xml(self):
        """Test XML export"""
        output_path = os.path.join(self.export_dir, 'test_export.xml')
        
        config = ExportConfig(
            format='xml',
            output_path=output_path,
            include_metadata=True
        )
        
        result = self.export_system.export_data('test_data', config)
        
        self.assertTrue(result.success)
        self.assertTrue(os.path.exists(output_path))
        
        # Verify XML is valid
        import xml.etree.ElementTree as ET
        tree = ET.parse(output_path)
        root = tree.getroot()
        self.assertEqual(root.tag, 'export')
    
    def test_export_yaml(self):
        """Test YAML export"""
        output_path = os.path.join(self.export_dir, 'test_export.yaml')
        
        config = ExportConfig(
            format='yaml',
            output_path=output_path,
            include_metadata=True
        )
        
        result = self.export_system.export_data('test_data', config)
        
        self.assertTrue(result.success)
        self.assertTrue(os.path.exists(output_path))
        
        # Verify YAML content
        import yaml
        with open(output_path, 'r') as f:
            data = yaml.safe_load(f)
            self.assertIn('data', data)
            self.assertEqual(len(data['data']), 3)
    
    def test_export_with_filters(self):
        """Test export with data filters"""
        output_path = os.path.join(self.export_dir, 'filtered_export.json')
        
        config = ExportConfig(
            format='json',
            output_path=output_path,
            filters={'value': {'gt': 150}}
        )
        
        result = self.export_system.export_data('test_data', config)
        
        self.assertTrue(result.success)
        self.assertEqual(result.record_count, 2)  # Only records with value > 150
    
    def test_export_with_compression(self):
        """Test export with compression"""
        output_path = os.path.join(self.export_dir, 'compressed_export.json')
        
        config = ExportConfig(
            format='json',
            output_path=output_path,
            compress=True
        )
        
        result = self.export_system.export_data('test_data', config)
        
        self.assertTrue(result.success)
        self.assertTrue(result.output_path.endswith('.zip'))
        self.assertTrue(os.path.exists(result.output_path))
    
    def test_export_filtered_data_with_query(self):
        """Test export using custom SQL query"""
        output_path = os.path.join(self.export_dir, 'query_export.json')
        
        config = ExportConfig(
            format='json',
            output_path=output_path
        )
        
        query = "SELECT name, value FROM test_data WHERE value > 100"
        result = self.export_system.export_filtered_data(query, config)
        
        self.assertTrue(result.success)
        self.assertEqual(result.record_count, 2)
    
    def test_batch_export(self):
        """Test batch export of multiple tables"""
        # Create another test table
        import sqlite3
        conn = sqlite3.connect(self.test_db)
        conn.execute('''
            CREATE TABLE test_data2 (
                id INTEGER PRIMARY KEY,
                description TEXT
            )
        ''')
        conn.execute("INSERT INTO test_data2 (id, description) VALUES (1, 'Test')")
        conn.commit()
        conn.close()
        
        base_config = ExportConfig(
            format='json',
            output_path=os.path.join(self.export_dir, '{table}.json')
        )
        
        results = self.export_system.batch_export(['test_data', 'test_data2'], base_config)
        
        self.assertEqual(len(results), 2)
        self.assertTrue(all(r.success for r in results))
    
    def test_export_transformations(self):
        """Test data transformations during export"""
        output_path = os.path.join(self.export_dir, 'transformed_export.json')
        
        transformations = [
            {'type': 'rename_field', 'old_name': 'value', 'new_name': 'amount'},
            {'type': 'add_field', 'field': 'exported', 'value': True}
        ]
        
        config = ExportConfig(
            format='json',
            output_path=output_path,
            transformations=transformations,
            include_metadata=False
        )
        
        result = self.export_system.export_data('test_data', config)
        
        self.assertTrue(result.success)
        
        # Verify transformations were applied
        with open(output_path, 'r') as f:
            data = json.load(f)
            first_record = data[0]
            self.assertIn('amount', first_record)
            self.assertNotIn('value', first_record)
            self.assertEqual(first_record['exported'], True)
    
    def test_create_export_template(self):
        """Test creating custom export templates"""
        template_content = "<html><body>{{data}}</body></html>"
        
        success = self.export_system.create_export_template(
            'test_template', template_content, 'html'
        )
        
        self.assertTrue(success)
        
        # Verify template file was created
        template_path = self.export_system.template_dir / 'test_template.html'
        self.assertTrue(template_path.exists())
    
    def test_export_statistics(self):
        """Test export statistics tracking"""
        # Perform some exports
        config = ExportConfig(
            format='json',
            output_path=os.path.join(self.export_dir, 'stats_test.json')
        )
        
        self.export_system.export_data('test_data', config)
        
        stats = self.export_system.get_export_statistics()
        
        self.assertGreater(stats['total_exports'], 0)
        self.assertGreater(stats['successful_exports'], 0)
        self.assertIn('supported_formats', stats)


class TestModule(unittest.TestCase):
    """Test Module interface for DF-07"""
    
    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.test_db = os.path.join(self.temp_dir, 'test.db')
        
        # Create test database
        import sqlite3
        conn = sqlite3.connect(self.test_db)
        conn.execute('''
            CREATE TABLE test_table (
                id INTEGER PRIMARY KEY,
                data TEXT
            )
        ''')
        conn.execute("INSERT INTO test_table (id, data) VALUES (1, 'test')")
        conn.commit()
        conn.close()
        
        # Create config
        config = {
            'db_path': self.test_db,
            'export_dir': os.path.join(self.temp_dir, 'exports')
        }
        
        config_path = os.path.join(self.temp_dir, 'config.json')
        with open(config_path, 'w') as f:
            json.dump(config, f)
        
        self.module = Module(config_path)
    
    def tearDown(self):
        """Clean up test environment"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_module_initialization(self):
        """Test module initialization"""
        self.assertEqual(self.module.name, "DF-07")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertTrue(self.module.initialized)
    
    def test_health_check(self):
        """Test module health check"""
        health = self.module.health_check()
        self.assertEqual(health['status'], 'healthy')
        self.assertEqual(health['module'], 'DF-07')
    
    def test_process_list_tables(self):
        """Test list tables operation"""
        result = self.module.process({'operation': 'list_tables'})
        
        self.assertEqual(result['status'], 'success')
        self.assertIn('tables', result['data'])
        self.assertIn('test_table', result['data']['tables'])
    
    def test_process_export_table(self):
        """Test export table operation"""
        output_path = os.path.join(self.temp_dir, 'export_test.json')
        
        result = self.module.process({
            'operation': 'export_table',
            'params': {
                'table_name': 'test_table',
                'format': 'json',
                'output_path': output_path
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertTrue(result['data']['success'])
        self.assertTrue(os.path.exists(output_path))
    
    def test_get_schema(self):
        """Test schema retrieval"""
        schema = self.module.get_schema()
        self.assertIn('input', schema)
        self.assertIn('output', schema)
    
    def test_self_test(self):
        """Test module self-test functionality"""
        test_result = self.module.test()
        
        self.assertIn('passed', test_result)
        self.assertIn('failed', test_result)
        self.assertIsInstance(test_result['results'], list)


def run_all_tests():
    """Run all tests and return results"""
    test_suite = unittest.TestSuite()
    
    # Add ExportSystem tests
    test_suite.addTest(unittest.makeSuite(TestExportSystem))
    
    # Add Module tests
    test_suite.addTest(unittest.makeSuite(TestModule))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    return {
        'passed': result.testsRun - len(result.failures) - len(result.errors),
        'failed': len(result.failures) + len(result.errors),
        'total': result.testsRun
    }


if __name__ == '__main__':
    print("=" * 60)
    print("DF-07 Export System Module - Test Suite")
    print("=" * 60)
    
    results = run_all_tests()
    
    print(f"\nTest Results:")
    print(f"Total: {results['total']}")
    print(f"Passed: {results['passed']}")
    print(f"Failed: {results['failed']}")
    print("=" * 60)