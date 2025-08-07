#!/usr/bin/env python3
"""
DF-04: Markdown Chat Importer
Phoenix Memory System - Data Foundation Layer

Provides Markdown chat import functionality with support for multiple formats:
- Exported markdown chat logs
- Obsidian conversation notes
- GitHub discussions
- Reddit threads
- Generic markdown conversations
"""

from .df_04 import MarkdownChatImporter, ChatMessage, ChatSession
from .module import Module

__all__ = ['MarkdownChatImporter', 'ChatMessage', 'ChatSession', 'Module']
__version__ = '1.0.0'