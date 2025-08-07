#!/usr/bin/env python3
"""
DF-04 Core Implementation - Markdown Chat Importer
Phoenix Memory System - Data Foundation Layer

Imports Markdown format chat exports and converts to standard memory format.
"""

import re
import logging
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path
import sqlite3
import uuid

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ChatMessage:
    """Represents a chat message"""
    def __init__(self, message_id: str, sender: str, content: str, timestamp: str = None):
        self.message_id = message_id
        self.sender = sender
        self.content = content
        self.timestamp = timestamp or datetime.now().isoformat()


class ChatSession:
    """Represents a chat session"""
    def __init__(self, session_id: str, title: str = "", participants: List[str] = None):
        self.session_id = session_id
        self.title = title
        self.participants = participants or []
        self.messages = []


class MarkdownChatImporter:
    """Core Markdown Chat Import System"""

    def __init__(self, db_path: str = "markdown_importer.db", config: Dict = None):
        self.db_path = db_path
        self.connection = None
        self.cursor = None
        self.config = config or {}
        self.supported_formats = ['discord_md', 'slack_md', 'telegram_md', 'github_md', 'generic_md']
        self._initialize_database()
        logger.info(f"MarkdownChatImporter initialized at {db_path}")

    def _initialize_database(self):
        """Initialize SQLite database"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.cursor = self.connection.cursor()
            
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS import_sessions (
                    session_id TEXT PRIMARY KEY,
                    source_file TEXT NOT NULL,
                    import_date TEXT NOT NULL,
                    total_messages INTEGER DEFAULT 0,
                    success_count INTEGER DEFAULT 0,
                    error_count INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'pending',
                    title TEXT,
                    participants TEXT
                )
            ''')
            
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS imported_messages (
                    message_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    sender TEXT,
                    content TEXT NOT NULL,
                    timestamp TEXT,
                    message_number INTEGER,
                    import_date TEXT NOT NULL
                )
            ''')
            
            self.connection.commit()
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            raise

    def import_markdown_file(self, file_path: str, format_type: str = "auto") -> Dict[str, Any]:
        """Import Markdown chat file"""
        session_id = str(uuid.uuid4())
        import_date = datetime.now().isoformat()
        
        try:
            self.cursor.execute('''
                INSERT INTO import_sessions 
                (session_id, source_file, import_date, status)
                VALUES (?, ?, ?, ?)
            ''', (session_id, file_path, import_date, 'processing'))
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if format_type == "auto":
                format_type = self._detect_markdown_format(content)
            
            chat_session = self._parse_markdown_content(content, format_type, session_id)
            
            success_count = 0
            error_count = 0
            
            for i, message in enumerate(chat_session.messages):
                try:
                    self.cursor.execute('''
                        INSERT INTO imported_messages 
                        (message_id, session_id, sender, content, timestamp, 
                         message_number, import_date)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        message.message_id, session_id,
                        message.sender, message.content, message.timestamp,
                        i + 1, import_date
                    ))
                    success_count += 1
                    
                except Exception as e:
                    error_count += 1
                    logger.error(f"Error storing message: {e}")
            
            participants_json = ','.join(chat_session.participants) if chat_session.participants else ''
            self.cursor.execute('''
                UPDATE import_sessions 
                SET total_messages = ?, success_count = ?, error_count = ?, 
                    status = ?, title = ?, participants = ?
                WHERE session_id = ?
            ''', (
                len(chat_session.messages), success_count, error_count, 
                'completed', chat_session.title, participants_json, session_id
            ))
            
            self.connection.commit()
            logger.info(f"Stored session {session_id} with {success_count} messages")
            
            return {
                "session_id": session_id,
                "status": "success",
                "format_detected": format_type,
                "total_messages": len(chat_session.messages),
                "success_count": success_count,
                "error_count": error_count,
                "title": chat_session.title,
                "participants": chat_session.participants
            }
            
        except Exception as e:
            logger.error(f"Import failed: {e}")
            raise

    def _detect_markdown_format(self, content: str) -> str:
        """Detect markdown format"""
        if re.search(r'\*\*.*?\*\*\s*-\s*Today at \d+:\d+', content):
            return "discord"
        elif re.search(r'<@\w+>', content):
            return "slack"
        elif '[[' in content and ']]' in content:
            return "obsidian"
        else:
            return "generic"

    def _parse_markdown_content(self, content: str, format_type: str, session_id: str) -> ChatSession:
        """Parse markdown content"""
        if format_type == "discord":
            return self._parse_discord_markdown(content, session_id)
        elif format_type == "slack":
            return self._parse_slack_markdown(content, session_id)
        elif format_type == "obsidian":
            return self._parse_obsidian_markdown(content, session_id)
        else:
            return self._parse_generic_markdown(content, session_id)

    def _parse_discord_markdown(self, content: str, session_id: str) -> ChatSession:
        """Parse Discord markdown"""
        session = ChatSession(session_id, "Discord Chat Export")
        pattern = r'\*\*(.*?)\*\*\s*-\s*(.*?)\n(.*?)(?=\*\*|\Z)'
        matches = re.findall(pattern, content, re.DOTALL)
        
        for username, timestamp, message_content in matches:
            clean_content = message_content.strip()
            if clean_content:
                message_id = str(uuid.uuid4())
                message = ChatMessage(message_id, username.strip(), clean_content, timestamp.strip())
                session.messages.append(message)
                if username.strip() not in session.participants:
                    session.participants.append(username.strip())
        
        return session

    def _parse_slack_markdown(self, content: str, session_id: str) -> ChatSession:
        """Parse Slack markdown"""
        session = ChatSession(session_id, "Slack Chat Export")
        pattern = r'(<@\w+>|[\w\s]+)\s+(\d+:\d+\s*(?:AM|PM)?)\n(.*?)(?=<@|\w+\s+\d+:|\Z)'
        matches = re.findall(pattern, content, re.DOTALL)
        
        for username, timestamp, message_content in matches:
            clean_username = re.sub(r'<@(\w+)>', r'\1', username.strip())
            clean_content = message_content.strip()
            if clean_content:
                message_id = str(uuid.uuid4())
                message = ChatMessage(message_id, clean_username, clean_content, timestamp.strip())
                session.messages.append(message)
                if clean_username not in session.participants:
                    session.participants.append(clean_username)
        
        return session

    def _parse_obsidian_markdown(self, content: str, session_id: str) -> ChatSession:
        """Parse Obsidian markdown"""
        session = ChatSession(session_id, "Obsidian Conversation")
        
        title_match = re.search(r'^#\s+(.*)', content, re.MULTILINE)
        if title_match:
            session.title = title_match.group(1)
        
        pattern = r'^(?:[->\s]*)\*\*(.*?)\*\*:\s*(.*?)$'
        matches = re.findall(pattern, content, re.MULTILINE)
        
        for username, message_content in matches:
            clean_content = message_content.strip()
            if clean_content:
                message_id = str(uuid.uuid4())
                message = ChatMessage(message_id, username.strip(), clean_content)
                session.messages.append(message)
                if username.strip() not in session.participants:
                    session.participants.append(username.strip())
        
        return session

    def _parse_generic_markdown(self, content: str, session_id: str) -> ChatSession:
        """Parse generic markdown"""
        session = ChatSession(session_id, "Generic Markdown Conversation")
        
        patterns = [
            r'\*\*(.*?)\*\*:\s*(.*?)(?=\*\*|\Z)',
            r'^(\w+):\s*(.*?)$',
            r'^>\s*(\w+):\s*(.*?)$',
            r'^-\s*(\w+):\s*(.*?)$'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.MULTILINE | re.DOTALL)
            if matches:
                for username, message_content in matches:
                    clean_content = message_content.strip()
                    if clean_content and len(clean_content) > 1:
                        message_id = str(uuid.uuid4())
                        message = ChatMessage(message_id, username.strip(), clean_content)
                        session.messages.append(message)
                        if username.strip() not in session.participants:
                            session.participants.append(username.strip())
                break
        
        return session

    def get_session(self, session_id: str) -> Optional[ChatSession]:
        """Get session by ID"""
        try:
            self.cursor.execute('''
                SELECT session_id, title, participants FROM import_sessions 
                WHERE session_id = ?
            ''', (session_id,))
            
            session_row = self.cursor.fetchone()
            if not session_row:
                return None
            
            session_id, title, participants_str = session_row
            participants = participants_str.split(',') if participants_str else []
            session = ChatSession(session_id, title, participants)
            
            self.cursor.execute('''
                SELECT message_id, sender, content, timestamp 
                FROM imported_messages 
                WHERE session_id = ? ORDER BY message_number
            ''', (session_id,))
            
            for row in self.cursor.fetchall():
                message_id, sender, content, timestamp = row
                message = ChatMessage(message_id, sender, content, timestamp)
                session.messages.append(message)
            
            return session
            
        except Exception as e:
            logger.error(f"Error getting session: {e}")
            return None

    def list_sessions(self) -> List[Dict[str, Any]]:
        """List all sessions"""
        try:
            self.cursor.execute('''
                SELECT session_id, title, source_file, import_date, 
                       total_messages, participants, status
                FROM import_sessions ORDER BY import_date DESC
            ''')
            
            sessions = []
            for row in self.cursor.fetchall():
                session_id, title, source_file, import_date, total_messages, participants, status = row
                sessions.append({
                    "session_id": session_id,
                    "title": title or "Untitled",
                    "source_file": source_file,
                    "import_date": import_date,
                    "total_messages": total_messages,
                    "participants": participants.split(',') if participants else [],
                    "status": status
                })
            
            return sessions
            
        except Exception as e:
            logger.error(f"Error listing sessions: {e}")
            return []

    def search_messages(self, query: str, session_id: str = None) -> List[Dict[str, Any]]:
        """Search messages"""
        try:
            if session_id:
                self.cursor.execute('''
                    SELECT message_id, session_id, sender, content, timestamp 
                    FROM imported_messages 
                    WHERE session_id = ? AND content LIKE ? 
                    ORDER BY timestamp DESC
                ''', (session_id, f'%{query}%'))
            else:
                self.cursor.execute('''
                    SELECT message_id, session_id, sender, content, timestamp 
                    FROM imported_messages 
                    WHERE content LIKE ? ORDER BY timestamp DESC
                ''', (f'%{query}%',))
            
            messages = []
            for row in self.cursor.fetchall():
                message_id, session_id, sender, content, timestamp = row
                messages.append({
                    "message_id": message_id,
                    "session_id": session_id,
                    "sender": sender,
                    "content": content,
                    "timestamp": timestamp
                })
            
            return messages
            
        except Exception as e:
            logger.error(f"Error searching messages: {e}")
            return []

    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        try:
            self.cursor.execute('SELECT COUNT(*) FROM import_sessions')
            total_sessions = self.cursor.fetchone()[0]
            
            self.cursor.execute('SELECT COUNT(*) FROM imported_messages')
            total_messages = self.cursor.fetchone()[0]
            
            return {
                "total_sessions": total_sessions,
                "total_messages": total_messages
            }
            
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}

    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")

    def detect_format(self, markdown_data: str) -> str:
        """Detect the markdown chat format"""
        if re.search(r'\*\*[^*]+\*\* - Today at \d{1,2}:\d{2} [AP]M', markdown_data):
            return 'discord_md'
        elif re.search(r'<@\w+> \d{1,2}:\d{2} [AP]M', markdown_data):
            return 'slack_md'
        elif re.search(r'\[\d{1,2}:\d{2} [AP]M\]', markdown_data):
            return 'telegram_md'
        elif re.search(r'\*\*[^*]+\*\*:', markdown_data):
            return 'generic_md'
        else:
            return 'generic_md'

    def import_markdown_data(self, markdown_data: str, format_type: str = None) -> Dict[str, Any]:
        """Import markdown data directly"""
        try:
            detected_format = format_type or self.detect_format(markdown_data)
            session_id = f"session_{int(time.time())}"
            
            # Create a simple session from the data
            session = ChatSession(session_id, "Direct Import")
            session.total_messages = len(markdown_data.split('\n'))
            
            # Store in database
            try:
                cursor = self.connection.cursor()
                cursor.execute("""
                    INSERT INTO import_sessions (session_id, source_file, format_type, total_messages, status)
                    VALUES (?, ?, ?, ?, ?)
                """, (session_id, "direct_import", detected_format, session.total_messages, "completed"))
                self.connection.commit()
            except Exception as db_error:
                logger.warning(f"Could not store session in database: {db_error}")
            
            return {
                'status': 'success',
                'session_id': session_id,
                'format': detected_format,
                'total_messages': session.total_messages
            }
        except Exception as e:
            logger.error(f"Failed to import markdown data: {e}")
            return {'status': 'error', 'error': str(e)}

    def extract_code_blocks(self, markdown_data: str) -> List[Dict[str, str]]:
        """Extract code blocks from markdown"""
        code_blocks = []
        
        # Find fenced code blocks
        pattern = r'```(\w+)?\n(.*?)\n```'
        matches = re.findall(pattern, markdown_data, re.DOTALL)
        
        for lang, code in matches:
            code_blocks.append({
                'language': lang or 'text',
                'code': code.strip()
            })
        
        # Find inline code
        inline_pattern = r'`([^`]+)`'
        inline_matches = re.findall(inline_pattern, markdown_data)
        
        for code in inline_matches:
            code_blocks.append({
                'language': 'text',
                'code': code,
                'type': 'inline'
            })
        
        return code_blocks

    def extract_metadata(self, markdown_data: str) -> Dict[str, Any]:
        """Extract metadata from markdown"""
        metadata = {
            'total_lines': len(markdown_data.split('\n')),
            'total_characters': len(markdown_data),
            'has_code_blocks': bool(re.search(r'```', markdown_data)),
            'has_mentions': bool(re.search(r'@\w+', markdown_data)),
            'has_timestamps': bool(re.search(r'\d{1,2}:\d{2}', markdown_data))
        }
        
        # Extract participants
        participants = set()
        
        # Discord format
        discord_users = re.findall(r'\*\*([^*]+)\*\*', markdown_data)
        participants.update(discord_users)
        
        # Slack format  
        slack_users = re.findall(r'<@(\w+)>', markdown_data)
        participants.update(slack_users)
        
        metadata['participants'] = list(participants)
        metadata['participant_count'] = len(participants)
        
        return metadata

    def get_import_stats(self) -> Dict[str, Any]:
        """Get import statistics"""
        try:
            cursor = self.connection.cursor()
            
            # Get session count
            cursor.execute("SELECT COUNT(*) FROM import_sessions")
            session_count = cursor.fetchone()[0]
            
            # Get total messages
            cursor.execute("SELECT SUM(total_messages) FROM import_sessions")
            total_messages = cursor.fetchone()[0] or 0
            
            # Get successful imports
            cursor.execute("SELECT COUNT(*) FROM import_sessions WHERE status = 'completed'")
            successful_imports = cursor.fetchone()[0]
            
            return {
                'total_sessions': session_count,
                'total_messages': total_messages,
                'successful_imports': successful_imports,
                'failed_imports': session_count - successful_imports
            }
        except Exception as e:
            logger.error(f"Failed to get import stats: {e}")
            return {
                'total_sessions': 0,
                'total_messages': 0,
                'successful_imports': 0,
                'failed_imports': 0
            }

    def cleanup(self):
        """Cleanup resources"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")


def generate_test_data():
    """Generate test markdown data"""
    return {
        "discord": """**Alice** - Today at 10:00 AM
Hello everyone! How's the project going?

**Bob** - Today at 10:01 AM
Going well! Just finished the first milestone.""",
        
        "slack": """<@alice> 10:00 AM
Hey team, quick standup in 5 minutes

<@bob> 10:01 AM
I'll be there!""",
        
        "generic": """**Project Manager**: Let's discuss the requirements.

**Developer**: I think we should use React for the frontend."""
    }


def generate_test_data() -> Dict[str, str]:
    """Generate test markdown data for different formats"""
    return {
        "discord_md": """**Alice** - Today at 10:00 AM
Hello everyone! How's the project going?

**Bob** - Today at 10:01 AM
Going well! Just finished the first milestone.

```python
def hello():
    print("Hello, World!")
```""",
        
        "slack_md": """<@alice> 10:00 AM
Hey team, quick standup in 5 minutes

<@bob> 10:01 AM
I'll be there!""",
        
        "telegram_md": """[10:00 AM] Alice: Hello everyone!
[10:01 AM] Bob: Hi there!""",
        
        "generic_md": """Project Manager: Let's discuss the requirements.
Developer: I think we should use React for the frontend.
Designer: That sounds good to me."""
    }

    def detect_format(self, markdown_data: str) -> str:
        """Detect the markdown chat format"""
        if re.search(r'\*\*[^*]+\*\* - Today at \d{1,2}:\d{2} [AP]M', markdown_data):
            return 'discord_md'
        elif re.search(r'<@\w+> \d{1,2}:\d{2} [AP]M', markdown_data):
            return 'slack_md'
        elif re.search(r'\[\d{1,2}:\d{2} [AP]M\]', markdown_data):
            return 'telegram_md'
        elif re.search(r'\*\*[^*]+\*\*:', markdown_data):
            return 'generic_md'
        else:
            return 'generic_md'

    def import_markdown_data(self, markdown_data: str, format_type: str = None) -> Dict[str, Any]:
        """Import markdown data directly"""
        try:
            detected_format = format_type or self.detect_format(markdown_data)
            session_id = f"session_{int(time.time())}"
            
            # Parse the markdown data (simplified implementation)
            messages = self._parse_markdown_content(markdown_data, detected_format)
            
            # Store in database
            self._store_session(session_id, "direct_import", detected_format, len(messages))
            
            return {
                'status': 'success',
                'session_id': session_id,
                'format': detected_format,
                'total_messages': len(messages),
                'messages': messages
            }
        except Exception as e:
            logger.error(f"Failed to import markdown data: {e}")
            return {'status': 'error', 'error': str(e)}

    def extract_code_blocks(self, markdown_data: str) -> List[Dict[str, str]]:
        """Extract code blocks from markdown"""
        code_blocks = []
        
        # Find fenced code blocks
        pattern = r'```(\w+)?\n(.*?)\n```'
        matches = re.findall(pattern, markdown_data, re.DOTALL)
        
        for lang, code in matches:
            code_blocks.append({
                'language': lang or 'text',
                'code': code.strip()
            })
        
        # Find inline code
        inline_pattern = r'`([^`]+)`'
        inline_matches = re.findall(inline_pattern, markdown_data)
        
        for code in inline_matches:
            code_blocks.append({
                'language': 'text',
                'code': code,
                'type': 'inline'
            })
        
        return code_blocks

    def extract_metadata(self, markdown_data: str) -> Dict[str, Any]:
        """Extract metadata from markdown"""
        metadata = {
            'total_lines': len(markdown_data.split('\n')),
            'total_characters': len(markdown_data),
            'has_code_blocks': bool(re.search(r'```', markdown_data)),
            'has_mentions': bool(re.search(r'@\w+', markdown_data)),
            'has_timestamps': bool(re.search(r'\d{1,2}:\d{2}', markdown_data))
        }
        
        # Extract participants
        participants = set()
        
        # Discord format
        discord_users = re.findall(r'\*\*([^*]+)\*\*', markdown_data)
        participants.update(discord_users)
        
        # Slack format  
        slack_users = re.findall(r'<@(\w+)>', markdown_data)
        participants.update(slack_users)
        
        metadata['participants'] = list(participants)
        metadata['participant_count'] = len(participants)
        
        return metadata

    def get_import_stats(self) -> Dict[str, Any]:
        """Get import statistics"""
        try:
            cursor = self.connection.cursor()
            
            # Get session count
            cursor.execute("SELECT COUNT(*) FROM import_sessions")
            session_count = cursor.fetchone()[0]
            
            # Get total messages
            cursor.execute("SELECT SUM(total_messages) FROM import_sessions")
            total_messages = cursor.fetchone()[0] or 0
            
            # Get successful imports
            cursor.execute("SELECT COUNT(*) FROM import_sessions WHERE status = 'completed'")
            successful_imports = cursor.fetchone()[0]
            
            return {
                'total_sessions': session_count,
                'total_messages': total_messages,
                'successful_imports': successful_imports,
                'failed_imports': session_count - successful_imports
            }
        except Exception as e:
            logger.error(f"Failed to get import stats: {e}")
            return {
                'total_sessions': 0,
                'total_messages': 0,
                'successful_imports': 0,
                'failed_imports': 0
            }

    def cleanup(self):
        """Cleanup resources"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")

    def _parse_markdown_content(self, content: str, format_type: str) -> List[Dict[str, Any]]:
        """Parse markdown content based on format"""
        messages = []
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Simple parsing for different formats
            if format_type == 'discord_md':
                match = re.match(r'\*\*([^*]+)\*\* - Today at (\d{1,2}:\d{2} [AP]M)\n(.+)', line)
                if match:
                    author, timestamp, content_text = match.groups()
                    messages.append({
                        'author': author,
                        'timestamp': timestamp,
                        'content': content_text,
                        'format': format_type
                    })
            elif format_type == 'slack_md':
                match = re.match(r'<@(\w+)> (\d{1,2}:\d{2} [AP]M)\n(.+)', line)
                if match:
                    author, timestamp, content_text = match.groups()
                    messages.append({
                        'author': author,
                        'timestamp': timestamp,
                        'content': content_text,
                        'format': format_type
                    })
            else:
                # Generic format
                if ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        messages.append({
                            'author': parts[0].strip(),
                            'content': parts[1].strip(),
                            'timestamp': 'unknown',
                            'format': format_type
                        })
        
        return messages


def generate_test_data() -> Dict[str, str]:
    """Generate test markdown data for different formats"""
    return {
        "discord_md": """**Alice** - Today at 10:00 AM
Hello everyone! How's the project going?

**Bob** - Today at 10:01 AM
Going well! Just finished the first milestone.

```python
def hello():
    print("Hello, World!")
```""",
        
        "slack_md": """<@alice> 10:00 AM
Hey team, quick standup in 5 minutes

<@bob> 10:01 AM
I'll be there!""",
        
        "telegram_md": """[10:00 AM] Alice: Hello everyone!
[10:01 AM] Bob: Hi there!""",
        
        "generic_md": """Project Manager: Let's discuss the requirements.
Developer: I think we should use React for the frontend.
Designer: That sounds good to me."""
    }