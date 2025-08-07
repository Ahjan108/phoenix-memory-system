#!/usr/bin/env python3
"""
DF-02 Module - Text Chat Importer
Phoenix Memory System - Parse .txt chat exports to JSON format
"""

import json
import logging
import re
import os
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ChatImporter:
    """Text Chat Importer for parsing .txt chat exports to JSON format"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the chat importer"""
        self.config = config or {}
        self.supported_formats = ['whatsapp', 'telegram', 'discord', 'generic']
        self.default_format = self.config.get('default_format', 'generic')
        
        # Common timestamp patterns
        self.timestamp_patterns = [
            r'\[(\d{1,2}/\d{1,2}/\d{2,4})\s+(\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AP]M)?)\]',  # [MM/DD/YYYY HH:MM:SS]
            r'(\d{1,2}/\d{1,2}/\d{2,4})\s+(\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AP]M)?)',  # MM/DD/YYYY HH:MM:SS
            r'\[(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2}:\d{2})\]',  # [YYYY-MM-DD HH:MM:SS]
            r'(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2}:\d{2})',  # YYYY-MM-DD HH:MM:SS
        ]
        
        # Common username patterns
        self.username_patterns = [
            r'^([^:]+):\s*(.+)$',  # Username: Message
            r'^\[([^\]]+)\]\s*(.+)$',  # [Username] Message
            r'^([^<]+)\s*<([^>]+)>\s*(.+)$',  # Username <email> Message
        ]
        
        logger.info("ChatImporter initialized successfully")
    
    def detect_format(self, content: str) -> str:
        """Detect the chat format based on content patterns"""
        lines = content.split('\n')
        sample_lines = lines[:min(10, len(lines))]
        
        # Check for Discord format first (most specific)
        if any(re.search(r'\[.*\]\s*[^#]+#\d+:', line) for line in sample_lines):
            return 'discord'
        
        # Check for Telegram format (look for forwarded messages)
        if any('forwarded' in line.lower() for line in sample_lines):
            return 'telegram'
        
        # Check for WhatsApp format (timestamp with username)
        if any(re.search(r'\[.*\]\s*[^:]+:', line) for line in sample_lines):
            return 'whatsapp'
        
        return 'generic'
    
    def parse_timestamp(self, timestamp_str: str) -> Optional[datetime]:
        """Parse timestamp string to datetime object"""
        timestamp_str = timestamp_str.strip()
        
        # Try different timestamp formats
        formats = [
            '%m/%d/%Y %H:%M:%S',
            '%m/%d/%Y %H:%M',
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
            '%m/%d/%y %H:%M:%S',
            '%m/%d/%y %H:%M',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(timestamp_str, fmt)
            except ValueError:
                continue
        
        # Try with AM/PM
        if 'AM' in timestamp_str or 'PM' in timestamp_str:
            formats_12h = [
                '%m/%d/%Y %I:%M:%S %p',
                '%m/%d/%Y %I:%M %p',
                '%Y-%m-%d %I:%M:%S %p',
                '%Y-%m-%d %I:%M %p',
            ]
            for fmt in formats_12h:
                try:
                    return datetime.strptime(timestamp_str, fmt)
                except ValueError:
                    continue
        
        return None
    
    def extract_message_info(self, line: str, format_type: str = 'generic') -> Optional[Dict[str, Any]]:
        """Extract message information from a single line"""
        line = line.strip()
        if not line:
            return None
        
        # Try different patterns based on format
        if format_type == 'whatsapp':
            # WhatsApp format: [timestamp] Username: message
            match = re.match(r'\[([^\]]+)\]\s*([^:]+):\s*(.+)$', line)
            if match:
                timestamp_str, username, message = match.groups()
                timestamp = self.parse_timestamp(timestamp_str)
                return {
                    'timestamp': timestamp.isoformat() if timestamp else None,
                    'username': username.strip(),
                    'message': message.strip(),
                    'format': 'whatsapp'
                }
        
        elif format_type == 'telegram':
            # Telegram format: [timestamp] Username: message
            match = re.match(r'\[([^\]]+)\]\s*([^:]+):\s*(.+)$', line)
            if match:
                timestamp_str, username, message = match.groups()
                timestamp = self.parse_timestamp(timestamp_str)
                return {
                    'timestamp': timestamp.isoformat() if timestamp else None,
                    'username': username.strip(),
                    'message': message.strip(),
                    'format': 'telegram'
                }
        
        elif format_type == 'discord':
            # Discord format: [timestamp] Username#1234: message
            match = re.match(r'\[([^\]]+)\]\s*([^#]+#\d+):\s*(.+)$', line)
            if match:
                timestamp_str, username, message = match.groups()
                timestamp = self.parse_timestamp(timestamp_str)
                return {
                    'timestamp': timestamp.isoformat() if timestamp else None,
                    'username': username.strip(),
                    'message': message.strip(),
                    'format': 'discord'
                }
        
        else:  # generic format
            # Try common patterns
            for pattern in self.username_patterns:
                match = re.match(pattern, line)
                if match:
                    if len(match.groups()) == 2:
                        username, message = match.groups()
                        return {
                            'timestamp': None,
                            'username': username.strip(),
                            'message': message.strip(),
                            'format': 'generic'
                        }
                    elif len(match.groups()) == 3:
                        username, email, message = match.groups()
                        return {
                            'timestamp': None,
                            'username': username.strip(),
                            'message': message.strip(),
                            'email': email.strip(),
                            'format': 'generic'
                        }
        
        # If no pattern matches, treat as system message
        return {
            'timestamp': None,
            'username': 'System',
            'message': line,
            'format': 'generic',
            'type': 'system'
        }
    
    def parse_chat_file(self, file_path: str, format_type: Optional[str] = None) -> Dict[str, Any]:
        """Parse a chat file and return structured JSON data"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except FileNotFoundError:
            raise ValueError(f"File not found: {file_path}")
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    content = f.read()
            except Exception as e:
                raise ValueError(f"Could not read file {file_path}: {e}")
        
        # Detect format if not specified
        if not format_type:
            format_type = self.detect_format(content)
        
        # Parse messages
        messages = []
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            message_info = self.extract_message_info(line, format_type)
            if message_info:
                message_info['line_number'] = line_num
                messages.append(message_info)
        
        # Generate metadata
        metadata = {
            'file_path': file_path,
            'file_size': len(content),
            'total_lines': len(lines),
            'total_messages': len(messages),
            'format_detected': format_type,
            'parsed_at': datetime.now().isoformat(),
            'unique_users': list(set(msg['username'] for msg in messages if msg['username'] != 'System'))
        }
        
        return {
            'metadata': metadata,
            'messages': messages
        }
    
    def batch_parse(self, directory_path: str, output_file: Optional[str] = None) -> List[Dict[str, Any]]:
        """Parse all .txt files in a directory"""
        results = []
        directory = Path(directory_path)
        
        if not directory.exists():
            raise ValueError(f"Directory {directory_path} does not exist")
        
        txt_files = list(directory.glob('*.txt'))
        
        for file_path in txt_files:
            try:
                result = self.parse_chat_file(str(file_path))
                results.append(result)
                logger.info(f"Successfully parsed {file_path}")
            except Exception as e:
                logger.error(f"Failed to parse {file_path}: {e}")
                results.append({
                    'metadata': {
                        'file_path': str(file_path),
                        'error': str(e),
                        'parsed_at': datetime.now().isoformat()
                    },
                    'messages': []
                })
        
        # Save to output file if specified
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
        
        return results
    
    def validate_parsed_data(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate parsed chat data"""
        validation_result = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
            'stats': {}
        }
        
        messages = parsed_data.get('messages', [])
        metadata = parsed_data.get('metadata', {})
        
        # Check for required fields
        for i, msg in enumerate(messages):
            if 'username' not in msg:
                validation_result['errors'].append(f"Message {i}: Missing username")
                validation_result['is_valid'] = False
            
            if 'message' not in msg:
                validation_result['errors'].append(f"Message {i}: Missing message")
                validation_result['is_valid'] = False
        
        # Generate statistics
        validation_result['stats'] = {
            'total_messages': len(messages),
            'messages_with_timestamp': len([m for m in messages if m.get('timestamp')]),
            'unique_users': len(set(m.get('username', '') for m in messages)),
            'avg_message_length': sum(len(m.get('message', '')) for m in messages) / max(len(messages), 1)
        }
        
        return validation_result


def generate_test_data() -> List[Dict[str, Any]]:
    """Generate test chat data for testing"""
    test_data = [
        {
            'filename': 'whatsapp_chat.txt',
            'content': '''[12/25/2023 10:30:15] John: Merry Christmas everyone!
[12/25/2023 10:31:22] Sarah: Merry Christmas! 🎄
[12/25/2023 10:32:05] Mike: Happy holidays!'''
        },
        {
            'filename': 'telegram_chat.txt',
            'content': '''[2023-12-25 10:30:15] Alice: Hello everyone!
[2023-12-25 10:31:22] Bob: Hi Alice!
[2023-12-25 10:32:05] Charlie: How's everyone doing?'''
        },
        {
            'filename': 'discord_chat.txt',
            'content': '''[12/25/2023 10:30:15] User#1234: Hello Discord!
[12/25/2023 10:31:22] Admin#5678: Welcome!
[12/25/2023 10:32:05] Mod#9999: Great to see you!'''
        }
    ]
    
    return test_data 