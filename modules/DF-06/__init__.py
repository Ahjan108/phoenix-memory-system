"""
DF-06 Backup System Module
Phoenix Memory System - Data Foundation Layer

Provides automated backup and restore functionality with:
- Scheduled backups
- Version control integration
- Incremental backups
- Restore functionality
"""

from .module import Module
from .df_06 import BackupSystem

__version__ = "1.0.0"
__author__ = "Phoenix Memory System"
__all__ = ["Module", "BackupSystem"]