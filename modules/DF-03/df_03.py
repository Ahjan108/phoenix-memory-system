#!/usr/bin/env python3
"""
DF-03 JSON Chat Importer Module
Phoenix Memory System - Data Foundation Layer

Provides JSON chat import functionality with:
- Multiple JSON chat format support
- Validation and error handling
- Conversion to standard memory format
- Batch processing capabilities
- Database storage and retrieval
"""

import json
import logging
import tempfile
import os
import sqlite3
from datetime import datetime
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class JSONChatImporter:
    """JSON Chat Importer for Phoenix Memory System"""
    
    def __init__(self, config: Dict = None):
        """
        Initialize JSON chat importer
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.supported_formats = [
            'slack', 'discord', 'telegram', 'whatsapp', 'generic'
        ]
        self.default_format = 'generic'
        self.max_file_size = self.config.get('max_file_size', 100 * 1024 * 1024)  # 100MB
        self.encoding = self.config.get('encoding', 'utf-8')
        self.import_stats = {
            'total_imports': 0,
            'successful_imports': 0,
            'failed_imports': 0,
            'last_import': None
        }
        
        # Database setup
        self.db_path = self.config.get('db_path', 'json_importer.db')
        self.connection = None
        self._init_database()
        
        logger.info("JSONChatImporter initialized successfully")
    
    def _init_database(self):
        """Initialize SQLite database"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            
            # Create tables
            cursor = self.connection.cursor()
            
            # Sessions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT UNIQUE NOT NULL,
                    format_type TEXT NOT NULL,
                    import_date TEXT NOT NULL,
                    message_count INTEGER DEFAULT 0,
                    participant_count INTEGER DEFAULT 0,
                    metadata TEXT
                )
            ''')
            
            # Messages table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    message_id TEXT,
                    content TEXT NOT NULL,
                    author TEXT,
                    timestamp TEXT,
                    channel TEXT,
                    format_type TEXT,
                    metadata TEXT,
                    FOREIGN KEY (session_id) REFERENCES sessions (session_id)
                )
            ''')
            
            # Statistics table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS statistics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    stat_name TEXT UNIQUE NOT NULL,
                    stat_value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            ''')
            
            self.connection.commit()
            logger.info(f"Database initialized at {self.db_path}")
            
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            raise
    
    def list_sessions(self) -> List[Dict]:
        """List all imported sessions"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT * FROM sessions ORDER BY import_date DESC
            ''')
            sessions = []
            for row in cursor.fetchall():
                sessions.append(dict(row))
            return sessions
        except Exception as e:
            logger.error(f"Failed to list sessions: {e}")
            return []
    
    def get_session(self, session_id: str) -> Dict:
        """Get specific session data"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT * FROM sessions WHERE session_id = ?
            ''', (session_id,))
            session = cursor.fetchone()
            if session:
                return dict(session)
            return {}
        except Exception as e:
            logger.error(f"Failed to get session {session_id}: {e}")
            return {}
    
    def search_messages(self, query: str) -> List[Dict]:
        """Search messages by content"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT * FROM messages 
                WHERE content LIKE ? 
                ORDER BY timestamp DESC
            ''', (f'%{query}%',))
            messages = []
            for row in cursor.fetchall():
                messages.append(dict(row))
            return messages
        except Exception as e:
            logger.error(f"Failed to search messages: {e}")
            return []
    
    def get_statistics(self) -> Dict:
        """Get import statistics"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT COUNT(*) as total FROM sessions')
            session_count = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) as total FROM messages')
            message_count = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(DISTINCT author) as total FROM messages')
            author_count = cursor.fetchone()[0]
            
            return {
                'session_count': session_count,
                'message_count': message_count,
                'author_count': author_count,
                'import_stats': self.import_stats
            }
        except Exception as e:
            logger.error(f"Failed to get statistics: {e}")
            return {}
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
    
    def detect_format(self, data: Dict) -> str:
        """Detect JSON chat format based on structure"""
        try:
            # Discord format detection
            if isinstance(data, dict) and 'messages' in data:
                if any('author' in msg and 'content' in msg for msg in data['messages']):
                    return 'discord'
            
            # Slack format detection
            if isinstance(data, list) and len(data) > 0:
                first_msg = data[0]
                if isinstance(first_msg, dict) and 'user' in first_msg and 'text' in first_msg:
                    return 'slack'
            
            # Telegram format detection
            if isinstance(data, dict) and 'messages' in data:
                if any('from' in msg and 'text' in msg for msg in data['messages']):
                    return 'telegram'
            
            # WhatsApp format detection
            if isinstance(data, list) and len(data) > 0:
                first_msg = data[0]
                if isinstance(first_msg, dict) and 'sender' in first_msg and 'message' in first_msg:
                    return 'whatsapp'
            
            return 'generic'
            
        except Exception as e:
            logger.warning(f"Format detection failed: {e}")
            return 'generic'
    
    def parse_discord_format(self, data: Dict) -> Dict:
        """Parse Discord JSON format"""
        messages = []
        participants = set()
        
        for msg in data.get('messages', []):
            try:
                if isinstance(msg, str):
                    logger.warning("Failed to parse Discord message: 'str' object has no attribute 'get'")
                    continue
                    
                message = {
                    'id': msg.get('id', ''),
                    'content': msg.get('content', ''),
                    'author': msg.get('author', {}).get('name', 'Unknown') if isinstance(msg.get('author'), dict) else str(msg.get('author', 'Unknown')),
                    'timestamp': msg.get('timestamp', ''),
                    'channel': msg.get('channel', {}).get('name', '') if isinstance(msg.get('channel'), dict) else str(msg.get('channel', '')),
                    'attachments': msg.get('attachments', []),
                    'mentions': msg.get('mentions', [])
                }
                messages.append(message)
                participants.add(message['author'])
            except Exception as e:
                logger.warning(f"Failed to parse Discord message: {e}")
                continue
        
        return {
            'format': 'discord',
            'messages': messages,
            'participants': list(participants),
            'message_count': len(messages),
            'participant_count': len(participants)
        }
    
    def parse_slack_format(self, data: List) -> Dict:
        """Parse Slack JSON format"""
        messages = []
        participants = set()
        
        for msg in data:
            try:
                message = {
                    'id': msg.get('id', ''),
                    'content': msg.get('text', msg.get('content', '')),
                    'author': msg.get('user', msg.get('author', 'Unknown')),
                    'timestamp': msg.get('ts', msg.get('timestamp', '')),
                    'channel': msg.get('channel', ''),
                    'attachments': msg.get('attachments', []),
                    'reactions': msg.get('reactions', [])
                }
                messages.append(message)
                participants.add(message['author'])
            except Exception as e:
                logger.warning(f"Failed to parse Slack message: {e}")
                continue
        
        return {
            'format': 'slack',
            'messages': messages,
            'participants': list(participants),
            'message_count': len(messages),
            'participant_count': len(participants)
        }
    
    def parse_telegram_format(self, data: Dict) -> Dict:
        """Parse Telegram JSON format"""
        messages = []
        participants = set()
        
        for msg in data.get('messages', []):
            try:
                message = {
                    'id': msg.get('id', ''),
                    'content': msg.get('text', ''),
                    'author': msg.get('from', {}).get('first_name', 'Unknown') if isinstance(msg.get('from'), dict) else str(msg.get('from', 'Unknown')),
                    'timestamp': msg.get('date', ''),
                    'chat': msg.get('chat', {}).get('title', '') if isinstance(msg.get('chat'), dict) else str(msg.get('chat', '')),
                    'forward_from': msg.get('forward_from', None),
                    'reply_to_message': msg.get('reply_to_message', None)
                }
                messages.append(message)
                participants.add(message['author'])
            except Exception as e:
                logger.warning(f"Failed to parse Telegram message: {e}")
                continue
        
        return {
            'format': 'telegram',
            'messages': messages,
            'participants': list(participants),
            'message_count': len(messages),
            'participant_count': len(participants)
        }
    
    def parse_whatsapp_format(self, data: List) -> Dict:
        """Parse WhatsApp JSON format"""
        messages = []
        participants = set()
        
        for msg in data:
            try:
                message = {
                    'id': msg.get('id', ''),
                    'content': msg.get('message', msg.get('text', '')),
                    'author': msg.get('sender', msg.get('author', 'Unknown')),
                    'timestamp': msg.get('timestamp', ''),
                    'chat': msg.get('chat', ''),
                    'type': msg.get('type', 'text'),
                    'status': msg.get('status', 'sent')
                }
                messages.append(message)
                participants.add(message['author'])
            except Exception as e:
                logger.warning(f"Failed to parse WhatsApp message: {e}")
                continue
        
        return {
            'format': 'whatsapp',
            'messages': messages,
            'participants': list(participants),
            'message_count': len(messages),
            'participant_count': len(participants)
        }
    
    def parse_generic_format(self, data: Any) -> Dict:
        """Parse generic JSON format"""
        messages = []
        participants = set()
        
        try:
            # Try to extract messages from various structures
            if isinstance(data, dict):
                if 'messages' in data:
                    message_list = data['messages']
                elif 'conversations' in data:
                    message_list = []
                    for conv in data['conversations']:
                        if 'messages' in conv:
                            message_list.extend(conv['messages'])
                else:
                    # Try to find any list that might contain messages
                    for key, value in data.items():
                        if isinstance(value, list) and len(value) > 0:
                            if isinstance(value[0], dict) and any(k in value[0] for k in ['content', 'text', 'message']):
                                message_list = value
                                break
                    else:
                        message_list = []
            elif isinstance(data, list):
                message_list = data
            else:
                message_list = []
            
            for msg in message_list:
                try:
                    if isinstance(msg, dict):
                        message = {
                            'id': msg.get('id', ''),
                            'content': msg.get('content', msg.get('text', msg.get('message', ''))),
                            'author': msg.get('author', msg.get('user', msg.get('sender', 'Unknown'))),
                            'timestamp': msg.get('timestamp', msg.get('date', msg.get('time', ''))),
                            'channel': msg.get('channel', msg.get('chat', '')),
                            'metadata': {k: v for k, v in msg.items() if k not in ['id', 'content', 'text', 'message', 'author', 'user', 'sender', 'timestamp', 'date', 'time', 'channel', 'chat']}
                        }
                        messages.append(message)
                        participants.add(message['author'])
                except Exception as e:
                    logger.warning(f"Failed to parse generic message: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Failed to parse generic format: {e}")
        
        return {
            'format': 'generic',
            'messages': messages,
            'participants': list(participants),
            'message_count': len(messages),
            'participant_count': len(participants)
        }
    
    def import_json_data(self, json_data: Dict) -> Dict[str, Any]:
        """Import JSON data directly"""
        try:
            format_type = self.detect_format(json_data)
            
            if format_type == 'discord':
                parsed_data = self.parse_discord_format(json_data)
            elif format_type == 'slack':
                parsed_data = self.parse_slack_format(json_data)
            elif format_type == 'telegram':
                parsed_data = self.parse_telegram_format(json_data)
            elif format_type == 'whatsapp':
                parsed_data = self.parse_whatsapp_format(json_data)
            else:
                parsed_data = self.parse_generic_format(json_data)
            
            # Store in database with unique session ID
            session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            self._store_session(session_id, parsed_data, format_type)
            
            self.import_stats['total_imports'] += 1
            self.import_stats['successful_imports'] += 1
            self.import_stats['last_import'] = datetime.now().isoformat()
            
            return {
                'status': 'success',
                'session_id': session_id,
                'format_type': format_type,
                'message_count': parsed_data['message_count'],
                'participant_count': parsed_data['participant_count'],
                'data': parsed_data
            }
            
        except Exception as e:
            logger.error(f"Failed to import JSON data: {e}")
            self.import_stats['total_imports'] += 1
            self.import_stats['failed_imports'] += 1
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def import_json_file(self, file_path: str) -> Dict[str, Any]:
        """Import JSON file"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            # Check file size
            file_size = os.path.getsize(file_path)
            if file_size > self.max_file_size:
                raise ValueError(f"File too large: {file_size} bytes (max: {self.max_file_size})")
            
            # Read and parse JSON
            with open(file_path, 'r', encoding=self.encoding) as f:
                json_data = json.load(f)
            
            return self.import_json_data(json_data)
            
        except (FileNotFoundError, json.JSONDecodeError):
            # Re-raise these exceptions for tests that expect them
            raise
        except Exception as e:
            logger.error(f"Failed to import JSON file {file_path}: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def _store_session(self, session_id: str, parsed_data: Dict, format_type: str):
        """Store session data in database"""
        try:
            cursor = self.connection.cursor()
            
            # Insert session
            cursor.execute('''
                INSERT INTO sessions (session_id, format_type, import_date, message_count, participant_count, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                session_id,
                format_type,
                datetime.now().isoformat(),
                parsed_data['message_count'],
                parsed_data['participant_count'],
                json.dumps(parsed_data.get('metadata', {}))
            ))
            
            # Insert messages
            for msg in parsed_data['messages']:
                cursor.execute('''
                    INSERT INTO messages (session_id, message_id, content, author, timestamp, channel, format_type, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    session_id,
                    msg.get('id', ''),
                    msg.get('content', ''),
                    msg.get('author', ''),
                    msg.get('timestamp', ''),
                    msg.get('channel', ''),
                    format_type,
                    json.dumps(msg.get('metadata', {}))
                ))
            
            self.connection.commit()
            logger.info(f"Stored session {session_id} with {parsed_data['message_count']} messages")
            
        except Exception as e:
            logger.error(f"Failed to store session {session_id}: {e}")
            self.connection.rollback()
            raise
    
    def validate_json(self, json_data: Dict = None, file_path: str = None) -> Dict[str, Any]:
        """Validate JSON data or file"""
        try:
            if file_path:
                with open(file_path, 'r', encoding=self.encoding) as f:
                    json_data = json.load(f)
            
            if not json_data:
                return {
                    'valid': False,
                    'error': 'No data provided'
                }
            
            # Basic structure validation
            if not isinstance(json_data, (dict, list)):
                return {
                    'valid': False,
                    'error': 'Data must be a dictionary or list'
                }
            
            # Check for required fields based on detected format
            format_type = self.detect_format(json_data)
            
            validation_result = {
                'valid': True,
                'format_type': format_type,
                'message_count': 0,
                'participant_count': 0,
                'warnings': []
            }
            
            # Parse to get actual counts
            if format_type == 'discord':
                parsed = self.parse_discord_format(json_data)
            elif format_type == 'slack':
                parsed = self.parse_slack_format(json_data)
            elif format_type == 'telegram':
                parsed = self.parse_telegram_format(json_data)
            elif format_type == 'whatsapp':
                parsed = self.parse_whatsapp_format(json_data)
            else:
                parsed = self.parse_generic_format(json_data)
            
            validation_result['message_count'] = parsed['message_count']
            validation_result['participant_count'] = parsed['participant_count']
            
            if parsed['message_count'] == 0:
                validation_result['warnings'].append('No valid messages found')
            
            return validation_result
            
        except Exception as e:
            return {
                'valid': False,
                'error': str(e)
            }
    
    def convert_to_memory(self, json_data: Dict = None, file_path: str = None) -> Dict[str, Any]:
        """Convert JSON data to Phoenix Memory format"""
        try:
            if file_path:
                with open(file_path, 'r', encoding=self.encoding) as f:
                    json_data = json.load(f)
            
            if not json_data:
                return {
                    'status': 'error',
                    'error': 'No data provided'
                }
            
            # Import the data
            import_result = self.import_json_data(json_data)
            
            if import_result['status'] == 'success':
                # Convert to memory format
                memory_data = {
                    'type': 'chat_import',
                    'source': 'json_importer',
                    'session_id': import_result['session_id'],
                    'format_type': import_result['format_type'],
                    'timestamp': datetime.now().isoformat(),
                    'metadata': {
                        'message_count': import_result['message_count'],
                        'participant_count': import_result['participant_count'],
                        'import_stats': self.import_stats
                    },
                    'data': import_result['data']
                }
                
                return {
                    'status': 'success',
                    'memory_data': memory_data
                }
            else:
                return import_result
                
        except Exception as e:
            logger.error(f"Failed to convert to memory format: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def parse_json_chat_file(self, file_path: str, format_type: str = None) -> Dict[str, Any]:
        """Parse JSON chat file with optional format specification"""
        try:
            result = self.import_json_file(file_path)
            return result
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def validate_parsed_data(self, parsed_data: Dict) -> Dict[str, Any]:
        """Validate parsed data structure"""
        try:
            required_fields = ['format', 'messages', 'participants', 'message_count', 'participant_count']
            
            for field in required_fields:
                if field not in parsed_data:
                    return {
                        'valid': False,
                        'error': f'Missing required field: {field}'
                    }
            
            if not isinstance(parsed_data['messages'], list):
                return {
                    'valid': False,
                    'error': 'Messages must be a list'
                }
            
            if not isinstance(parsed_data['participants'], list):
                return {
                    'valid': False,
                    'error': 'Participants must be a list'
                }
            
            if parsed_data['message_count'] != len(parsed_data['messages']):
                return {
                    'valid': False,
                    'error': 'Message count mismatch'
                }
            
            if parsed_data['participant_count'] != len(parsed_data['participants']):
                return {
                    'valid': False,
                    'error': 'Participant count mismatch'
                }
            
            return {
                'valid': True,
                'message_count': parsed_data['message_count'],
                'participant_count': parsed_data['participant_count']
            }
            
        except Exception as e:
            return {
                'valid': False,
                'error': str(e)
            }
    
    def batch_parse(self, directory_path: str, output_file: str = None) -> Dict[str, Any]:
        """Batch parse multiple JSON files"""
        try:
            if not os.path.exists(directory_path):
                return {
                    'status': 'error',
                    'error': f'Directory not found: {directory_path}'
                }
            
            results = []
            total_files = 0
            successful_files = 0
            
            for file_path in Path(directory_path).glob('*.json'):
                total_files += 1
                try:
                    result = self.import_json_file(str(file_path))
                    results.append({
                        'file': str(file_path),
                        'result': result
                    })
                    if result['status'] == 'success':
                        successful_files += 1
                except Exception as e:
                    results.append({
                        'file': str(file_path),
                        'result': {
                            'status': 'error',
                            'error': str(e)
                        }
                    })
            
            batch_result = {
                'status': 'success',
                'total_files': total_files,
                'successful_files': successful_files,
                'failed_files': total_files - successful_files,
                'results': results
            }
            
            if output_file:
                with open(output_file, 'w') as f:
                    json.dump(batch_result, f, indent=2)
            
            return batch_result
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def convert_to_memory_format(self, parsed_data: Dict) -> List[Dict]:
        """Convert parsed data to Phoenix Memory format"""
        try:
            memory_entries = []
            
            for msg in parsed_data['messages']:
                memory_entry = {
                    'type': 'chat_message',
                    'source': 'json_importer',
                    'session_id': f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'message_id': msg.get('id', ''),
                    'content': msg.get('content', ''),
                    'author': msg.get('author', ''),
                    'timestamp': msg.get('timestamp', ''),
                    'channel': msg.get('channel', ''),
                    'format_type': parsed_data['format'],
                    'metadata': msg.get('metadata', {}),
                    'created_at': datetime.now().isoformat()
                }
                memory_entries.append(memory_entry)
            
            return memory_entries
            
        except Exception as e:
            logger.error(f"Failed to convert to memory format: {e}")
            return []


def generate_test_data():
    """Generate test data for different formats"""
    return {
        'discord': {
            'messages': [
                {
                    'id': 'msg1',
                    'content': 'Hello Discord!',
                    'author': {'name': 'user1'},
                    'timestamp': '2023-01-01T10:00:00Z',
                    'channel': {'name': 'general'}
                }
            ]
        },
        'slack': [
            {
                'id': 'msg1',
                'text': 'Hello Slack!',
                'user': 'user1',
                'ts': '2023-01-01T10:00:00Z',
                'channel': 'general'
            }
        ],
        'generic': {
            'conversations': [
                {
                    'id': 'conv1',
                    'messages': [
                        {
                            'id': 'msg1',
                            'content': 'Hello',
                            'author': 'user1',
                            'timestamp': '2023-01-01T10:00:00Z'
                        }
                    ]
                }
            ]
        }
    } 