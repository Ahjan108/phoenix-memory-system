"""
UI-01 Module - Web Dashboard
Phoenix Memory System

A React-based web dashboard for the Phoenix Memory System providing:
- Real-time memory search and analytics
- Interactive dashboard with charts and metrics
- Alert system for system notifications
- RESTful API endpoints for integration
"""

from .module import Module
from .ui_01 import WebDashboard, generate_test_data

__version__ = "1.0.0"
__author__ = "Phoenix Memory System"
__all__ = ["Module", "WebDashboard", "generate_test_data"] 