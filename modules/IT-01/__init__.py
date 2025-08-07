"""
IT-01 Module - Integration Hub
Phoenix Memory System - Message Bus for Inter-Module Communication
"""

from .module import Module
from .it_01 import IntegrationHub, Message, MessageBus, generate_test_data

__version__ = "1.0.0"
__author__ = "Phoenix Memory System"
__description__ = "Integration Hub - Message Bus for Inter-Module Communication"

__all__ = [
    'Module',
    'IntegrationHub', 
    'Message',
    'MessageBus',
    'generate_test_data'
]
