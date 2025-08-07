#!/usr/bin/env python3
"""Validate all modules are properly completed"""

import os
import sys
from pathlib import Path
import importlib.util

REQUIRED_FILES = [
    '__init__.py',
    'module.py',
    'README.md',
    'requirements.txt'
]

REQUIRED_DIRS = ['examples']
MODULES_PATH = Path('/Users/geoffreymalone/Phoenix_Aurora_Empire/phoenix-memory/modules')

def validate_module(module_path):
    """Validate a single module"""
    module_name = module_path.name
    issues = []
    
    print(f"DEBUG: Validating {module_name}")
    
    # Check required files
    for file in REQUIRED_FILES:
        if not (module_path / file).exists():
            issues.append(f"Missing {file}")
    
    # Check implementation file (using underscore format)
    impl_files = list(module_path.glob(f"{module_name.lower().replace('-', '_')}.py"))
    print(f"DEBUG: {module_name} - Implementation files found: {impl_files}")
    if not impl_files:
        issues.append(f"Missing implementation file {module_name.lower().replace('-', '_')}.py")
    
    # Check test file (using underscore format)
    test_files = list(module_path.glob(f"test_{module_name.lower().replace('-', '_')}.py"))
    print(f"DEBUG: {module_name} - Test files found: {test_files}")
    if not test_files:
        issues.append(f"Missing test file test_{module_name.lower().replace('-', '_')}.py")
    
    # Check examples directory
    examples_dir = module_path / 'examples'
    if not examples_dir.exists():
        issues.append("Missing examples directory")
    elif len(list(examples_dir.glob('*.py'))) < 3:
        issues.append("Less than 3 examples")
    
    # Test module import and health check
    try:
        # Add module path to sys.path for imports
        sys.path.insert(0, str(module_path))
        
        spec = importlib.util.spec_from_file_location("module", module_path / "module.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        instance = module.Module()
        health = instance.health_check()
        
        if health.get('status') != 'healthy':
            issues.append(f"Health check failed: {health}")
            
        # Remove module path from sys.path
        sys.path.pop(0)
    except Exception as e:
        issues.append(f"Module import/health check failed: {e}")
        # Clean up sys.path if there was an error
        if str(module_path) in sys.path:
            sys.path.remove(str(module_path))
    
    return issues

def main():
    """Validate all modules"""
    all_modules = sorted([d for d in MODULES_PATH.iterdir() if d.is_dir()])
    
    complete = []
    incomplete = {}
    
    for module_path in all_modules:
        issues = validate_module(module_path)
        if issues:
            incomplete[module_path.name] = issues
        else:
            complete.append(module_path.name)
    
    # Report results
    print("=" * 60)
    print("PHOENIX MEMORY SYSTEM - MODULE VALIDATION REPORT")
    print("=" * 60)
    
    print(f"\n✅ COMPLETE MODULES ({len(complete)}/48):")
    for module in complete:
        print(f"  ✓ {module}")
    
    if incomplete:
        print(f"\n❌ INCOMPLETE MODULES ({len(incomplete)}/48):")
        for module, issues in incomplete.items():
            print(f"\n  ✗ {module}:")
            for issue in issues:
                print(f"    - {issue}")
    
    print("\n" + "=" * 60)
    print(f"SUMMARY: {len(complete)}/48 modules complete")
    print("=" * 60)
    
    return 0 if len(complete) == 48 else 1

if __name__ == "__main__":
    sys.exit(main()) 