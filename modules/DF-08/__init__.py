"""
DF-08 Search Engine Module
Phoenix Memory System - Data Foundation Layer

Provides advanced search functionality with:
- Full-text search across all data
- Fuzzy matching and semantic search
- Advanced query operators
- Search result ranking and filtering
- Search analytics and optimization
"""

from .module import Module
from .df_08 import SearchEngine

__version__ = "1.0.0"
__author__ = "Phoenix Memory System"
__all__ = ["Module", "SearchEngine"]