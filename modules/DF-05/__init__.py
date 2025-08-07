"""
DF-05: Data Validator Module
Phoenix Memory System - Data Validation and Integrity

This module provides comprehensive data validation capabilities for the Phoenix Memory System.
It validates imported data, checks schema compliance, and automatically fixes common issues.
"""

from .df_05 import DataValidator
from .module import Module

__version__ = "1.0.0"
__author__ = "Phoenix Memory System"
__all__ = ["DataValidator", "Module"] 