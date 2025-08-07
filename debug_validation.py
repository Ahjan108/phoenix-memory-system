#!/usr/bin/env python3
"""Debug validation script"""

from pathlib import Path
import importlib.util
import sys

MODULES_PATH = Path('/Users/geoffreymalone/Phoenix_Aurora_Empire/phoenix-memory/modules')

def test_df_01():
    """Test DF-01 validation"""
    module_path = MODULES_PATH / 'DF-01'
    module_name = module_path.name
    
    print(f"Testing {module_name}")
    print(f"Module path: {module_path}")
    print(f"Module name: {module_name}")
    
    # Check implementation file
    impl_files = list(module_path.glob(f"{module_name.lower().replace('-', '_')}.py"))
    print(f"Implementation files: {impl_files}")
    
    # Check test file
    test_files = list(module_path.glob(f"test_{module_name.lower().replace('-', '_')}.py"))
    print(f"Test files: {test_files}")
    
    # Check required files
    required_files = ['__init__.py', 'module.py', 'README.md', 'requirements.txt']
    for file in required_files:
        exists = (module_path / file).exists()
        print(f"{file}: {'EXISTS' if exists else 'MISSING'}")
    
    # Check examples
    examples_dir = module_path / 'examples'
    if examples_dir.exists():
        examples = list(examples_dir.glob('*.py'))
        print(f"Examples: {len(examples)} files")
    else:
        print("Examples: MISSING")
    
    # Test import
    try:
        sys.path.insert(0, str(module_path))
        spec = importlib.util.spec_from_file_location("module", module_path / "module.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        instance = module.Module()
        health = instance.health_check()
        print(f"Health check: {health}")
        sys.path.pop(0)
    except Exception as e:
        print(f"Import error: {e}")

if __name__ == "__main__":
    test_df_01() 