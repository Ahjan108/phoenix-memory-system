"""
DF-07 Export System Module
Phoenix Memory System - Data Foundation Layer

Provides data export functionality with:
- Multiple export formats (CSV, JSON, XML, YAML, etc.)
- Filtered exports with query support
- Batch export operations
- Scheduled exports
- Custom export templates
"""

from .module import Module
from .df_07 import ExportSystem

__version__ = "1.0.0"
__author__ = "Phoenix Memory System"
__all__ = ["Module", "ExportSystem"]