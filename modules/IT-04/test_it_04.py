#!/usr/bin/env python3
"""
IT-04 Module Tests
Phoenix Memory System - Documentation System Tests
"""

import unittest
import tempfile
import os
import json
from pathlib import Path

from it_04 import DocumentationGenerator
from module import Module


class TestDocumentationGenerator(unittest.TestCase):
    """Test DocumentationGenerator class functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.generator = DocumentationGenerator()
    
    def test_01_initialization(self):
        """Test DocumentationGenerator initialization"""
        generator = DocumentationGenerator()
        self.assertIsNotNone(generator)
        self.assertIn('markdown', generator.supported_formats)
        self.assertIn('html', generator.supported_formats)
    
    def test_02_generate_api_docs(self):
        """Test API documentation generation"""
        # Create a simple Python module for testing
        with tempfile.TemporaryDirectory() as temp_dir:
            test_module = os.path.join(temp_dir, 'test_module.py')
            with open(test_module, 'w') as f:
                f.write('''
def hello_world():
    """Say hello to the world."""
    return "Hello, World!"

class TestClass:
    """A test class."""
    
    def test_method(self, param):
        """A test method.
        
        Args:
            param: A test parameter
            
        Returns:
            str: A test result
        """
        return f"Result: {param}"
''')
            
            result = self.generator.generate_api_docs(temp_dir)
            self.assertIsNotNone(result)
            self.assertIn('functions', result)
            self.assertIn('classes', result)
    
    def test_03_extract_examples(self):
        """Test code example extraction"""
        with tempfile.TemporaryDirectory() as temp_dir:
            example_file = os.path.join(temp_dir, 'example.py')
            with open(example_file, 'w') as f:
                f.write('''
# Example: Basic usage
def example_function():
    """Example function."""
    print("This is an example")

# Example: Advanced usage
class ExampleClass:
    """Example class."""
    pass
''')
            
            examples = self.generator.extract_examples(temp_dir)
            self.assertIsInstance(examples, list)
            self.assertGreater(len(examples), 0)
    
    def test_04_validate_documentation(self):
        """Test documentation validation"""
        with tempfile.TemporaryDirectory() as temp_dir:
            doc_file = os.path.join(temp_dir, 'test.md')
            with open(doc_file, 'w') as f:
                f.write('# Test Documentation\n\nThis is valid markdown.')
            
            result = self.generator.validate_documentation(temp_dir)
            self.assertTrue(result['is_valid'])
            self.assertEqual(len(result['errors']), 0)
    
    def test_05_generate_user_guide(self):
        """Test user guide generation"""
        with tempfile.TemporaryDirectory() as temp_dir:
            template_dir = os.path.join(temp_dir, 'templates')
            os.makedirs(template_dir)
            
            template_file = os.path.join(template_dir, 'guide.md')
            with open(template_file, 'w') as f:
                f.write('# User Guide\n\n{{ content }}')
            
            result = self.generator.generate_user_guide(template_dir)
            self.assertIsNotNone(result)
            self.assertIn('content', result)


class TestModule(unittest.TestCase):
    """Test Module class functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.module = Module()
    
    def test_06_module_initialization(self):
        """Test Module initialization"""
        self.assertEqual(self.module.name, "IT-04")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertIsNotNone(self.module.doc_generator)
    
    def test_07_health_check(self):
        """Test module health check"""
        health = self.module.health_check()
        self.assertEqual(health['status'], 'healthy')
        self.assertEqual(health['module'], 'IT-04')
    
    def test_08_generate_api_docs_operation(self):
        """Test generate_api_docs operation"""
        with tempfile.TemporaryDirectory() as temp_dir:
            test_file = os.path.join(temp_dir, 'test.py')
            with open(test_file, 'w') as f:
                f.write('def test_function():\n    """Test function."""\n    pass')
            
            result = self.module.process({
                "operation": "generate_api_docs",
                "params": {"source_path": temp_dir}
            })
            
            self.assertEqual(result['status'], 'success')
            self.assertIn('result', result)
    
    def test_09_generate_user_guide_operation(self):
        """Test generate_user_guide operation"""
        result = self.module.process({
            "operation": "generate_user_guide",
            "params": {"template_type": "basic"}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIn('result', result)
    
    def test_10_extract_examples_operation(self):
        """Test extract_examples operation"""
        with tempfile.TemporaryDirectory() as temp_dir:
            example_file = os.path.join(temp_dir, 'example.py')
            with open(example_file, 'w') as f:
                f.write('# Example code\nprint("Hello")')
            
            result = self.module.process({
                "operation": "extract_examples",
                "params": {"source_path": temp_dir}
            })
            
            self.assertEqual(result['status'], 'success')
            self.assertIn('result', result)
    
    def test_11_validate_docs_operation(self):
        """Test validate_docs operation"""
        with tempfile.TemporaryDirectory() as temp_dir:
            doc_file = os.path.join(temp_dir, 'test.md')
            with open(doc_file, 'w') as f:
                f.write('# Valid Documentation')
            
            result = self.module.process({
                "operation": "validate_docs",
                "params": {"docs_path": temp_dir}
            })
            
            self.assertEqual(result['status'], 'success')
            self.assertIn('result', result)
    
    def test_12_get_schema(self):
        """Test get_schema method"""
        schema = self.module.get_schema()
        self.assertIn('input', schema)
        self.assertIn('output', schema)
    
    def test_13_error_handling(self):
        """Test error handling"""
        result = self.module.process({
            "operation": "generate_api_docs",
            "params": {"source_path": "nonexistent_path"}
        })
        
        self.assertEqual(result['status'], 'error')
        self.assertIn('error', result)
    
    def test_14_unknown_operation(self):
        """Test unknown operation handling"""
        result = self.module.process({
            "operation": "unknown_operation",
            "params": {}
        })
        
        self.assertEqual(result['status'], 'error')
        self.assertIn('error', result)
    
    def test_15_module_context_manager(self):
        """Test module context manager"""
        with Module() as module:
            self.assertEqual(module.status, 'ready')
        
        self.assertEqual(module.status, 'closed')
    
    def test_16_batch_documentation_generation(self):
        """Test batch documentation generation"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create multiple source files
            for i in range(3):
                test_file = os.path.join(temp_dir, f'module_{i}.py')
                with open(test_file, 'w') as f:
                    f.write(f'def function_{i}():\n    """Function {i}."""\n    pass')
            
            result = self.module.process({
                "operation": "generate_full_docs",
                "params": {"project_path": temp_dir}
            })
            
            self.assertEqual(result['status'], 'success')
            self.assertIn('result', result)
    
    def test_17_documentation_formats(self):
        """Test different documentation formats"""
        formats = ['markdown', 'html', 'json']
        
        with tempfile.TemporaryDirectory() as temp_dir:
            test_file = os.path.join(temp_dir, 'test.py')
            with open(test_file, 'w') as f:
                f.write('def test():\n    """Test."""\n    pass')
            
            for fmt in formats:
                result = self.module.process({
                    "operation": "generate_api_docs",
                    "params": {
                        "source_path": temp_dir,
                        "output_format": fmt
                    }
                })
                
                self.assertEqual(result['status'], 'success')
                self.assertIn('result', result)
    
    def test_18_template_processing(self):
        """Test template processing functionality"""
        result = self.module.process({
            "operation": "process_template",
            "params": {
                "template_content": "# {{ title }}\n\n{{ content }}",
                "variables": {
                    "title": "Test Documentation",
                    "content": "This is test content."
                }
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIn('result', result)
    
    def test_19_documentation_metrics(self):
        """Test documentation metrics calculation"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create documented code
            test_file = os.path.join(temp_dir, 'documented.py')
            with open(test_file, 'w') as f:
                f.write('''
def documented_function():
    """This function is documented."""
    pass

def undocumented_function():
    pass

class DocumentedClass:
    """This class is documented."""
    
    def documented_method(self):
        """This method is documented."""
        pass
    
    def undocumented_method(self):
        pass
''')
            
            result = self.module.process({
                "operation": "calculate_metrics",
                "params": {"source_path": temp_dir}
            })
            
            self.assertEqual(result['status'], 'success')
            metrics = result['result']
            self.assertIn('documentation_coverage', metrics)
            self.assertIn('total_functions', metrics)
            self.assertIn('documented_functions', metrics)
    
    def test_20_integration_documentation(self):
        """Test integration documentation generation"""
        result = self.module.process({
            "operation": "generate_integration_docs",
            "params": {
                "modules": ["DF-01", "DF-02", "AI-01"],
                "include_examples": True
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIn('result', result)


if __name__ == '__main__':
    unittest.main(verbosity=2)