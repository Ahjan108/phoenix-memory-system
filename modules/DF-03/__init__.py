"""
DF-03: JSON Chat Importer
Phoenix Memory System - Data Foundation Layer

Provides JSON chat import functionality with support for multiple formats:
- Slack
- Discord  
- Telegram
- WhatsApp
- Generic JSON
"""

from .df_03 import JSONChatImporter, ChatMessage, ChatSession
from .module import Module

__all__ = ['JSONChatImporter', 'ChatMessage', 'ChatSession', 'Module']
__version__ = '1.0.0'
