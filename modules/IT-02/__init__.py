"""
IT-02 Module - Test Generator
Phoenix Memory System - Generate Realistic Test Data
"""

from .module import Module
from .it_02 import TestDataGenerator, TestRecord, generate_test_data

__version__ = "1.0.0"
__author__ = "Phoenix Memory System"
__description__ = "Test Generator - Generate Realistic Test Data"

__all__ = [
    'Module',
    'TestDataGenerator',
    'TestRecord',
    'generate_test_data'
]
