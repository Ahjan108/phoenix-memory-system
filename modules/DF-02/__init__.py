"""
DF-02 Module - Text Chat Importer
Phoenix Memory System

This module provides functionality to parse .txt chat exports to JSON format.
Supports multiple chat formats including WhatsApp, Telegram, Discord, and generic formats.
"""

from .module import Module
from .df_02 import ChatImporter, generate_test_data

__version__ = "1.0.0"
__author__ = "Phoenix Memory System"
__all__ = ["Module", "ChatImporter", "generate_test_data"] 