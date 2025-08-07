#!/usr/bin/env python3
"""
DF-05: Integration Example
Phoenix Memory System - Data Validator Integration
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from df_05 import DataValidator
from module import Module


def integration_example():
    """Demonstrate DF-05 integration"""
    print("=== DF-05: Integration Example ===\n")
    
    # Test module interface integration
    module = Module()
    health = module.health_check()
    print(f"Module Health: {health['status']}")
    
    # Test direct validator integration  
    validator = DataValidator("phoenix_memory.db")
    if validator.connect_database():
        print("Database connection: ✓")
        
        # Generate integration report
        report = validator.generate_validation_report()
        print(f"Integration Report: {len(report)} sections")
        
        validator.close()
    else:
        print("Database connection: ✗")
    
    print("\n=== Integration Example Complete ===")


if __name__ == "__main__":
    integration_example()
