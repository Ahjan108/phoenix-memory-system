#!/usr/bin/env python3
"""
DF-01 Core Database Schema Module
Phoenix Memory System - Data Foundation Layer

Provides SQLite/PostgreSQL database foundation with:
- Tables: memory_items, rules, conflicts, patterns, sessions
- Full CRUD operations with transactions
- Indexing for performance on key fields
- Migration system for schema updates
"""

import sqlite3
import json
import logging
import time
from datetime import datetime
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseSchema:
    """Core Database Schema for Phoenix Memory System"""
    
    def __init__(self, db_path: str = "phoenix_memory.db", db_type: str = "sqlite"):
        """
        Initialize database schema
        
        Args:
            db_path: Path to database file or connection string
            db_type: Database type ('sqlite' or 'postgresql')
        """
        self.db_path = db_path
        self.db_type = db_type
        self.connection = None
        self.cursor = None
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database connection and create tables"""
        try:
            if self.db_type == "sqlite":
                self.connection = sqlite3.connect(self.db_path)
                self.connection.row_factory = sqlite3.Row
            else:
                # PostgreSQL connection would go here
                raise NotImplementedError("PostgreSQL support coming soon")
            
            self.cursor = self.connection.cursor()
            self._create_tables()
            self._create_indexes()
            logger.info(f"Database initialized: {self.db_path}")
            
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            raise
    
    def _create_tables(self):
        """Create all required tables"""
        tables = {
            "memory_items": """
                CREATE TABLE IF NOT EXISTS memory_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    type VARCHAR(50) NOT NULL,
                    source VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata JSON,
                    tags TEXT,
                    confidence REAL DEFAULT 1.0
                )
            """,
            "rules": """
                CREATE TABLE IF NOT EXISTS rules (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    rule_text TEXT NOT NULL,
                    category VARCHAR(50),
                    priority INTEGER DEFAULT 1,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata JSON
                )
            """,
            "conflicts": """
                CREATE TABLE IF NOT EXISTS conflicts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    rule1_id INTEGER,
                    rule2_id INTEGER,
                    conflict_type VARCHAR(50),
                    severity REAL DEFAULT 0.5,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    resolved_at TIMESTAMP,
                    status VARCHAR(20) DEFAULT 'open',
                    FOREIGN KEY (rule1_id) REFERENCES rules(id),
                    FOREIGN KEY (rule2_id) REFERENCES rules(id)
                )
            """,
            "patterns": """
                CREATE TABLE IF NOT EXISTS patterns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pattern_name VARCHAR(100) NOT NULL,
                    pattern_type VARCHAR(50),
                    description TEXT,
                    confidence REAL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata JSON
                )
            """,
            "sessions": """
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id VARCHAR(100) UNIQUE NOT NULL,
                    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    end_time TIMESTAMP,
                    status VARCHAR(20) DEFAULT 'active',
                    metadata JSON,
                    summary TEXT
                )
            """
        }
        
        for table_name, create_sql in tables.items():
            try:
                self.cursor.execute(create_sql)
                logger.info(f"Created table: {table_name}")
            except Exception as e:
                logger.error(f"Failed to create table {table_name}: {e}")
                raise
        
        self.connection.commit()
    
    def _create_indexes(self):
        """Create performance indexes on key fields"""
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_memory_items_type ON memory_items(type)",
            "CREATE INDEX IF NOT EXISTS idx_memory_items_created_at ON memory_items(created_at)",
            "CREATE INDEX IF NOT EXISTS idx_memory_items_tags ON memory_items(tags)",
            "CREATE INDEX IF NOT EXISTS idx_rules_category ON rules(category)",
            "CREATE INDEX IF NOT EXISTS idx_rules_priority ON rules(priority)",
            "CREATE INDEX IF NOT EXISTS idx_conflicts_status ON conflicts(status)",
            "CREATE INDEX IF NOT EXISTS idx_patterns_type ON patterns(pattern_type)",
            "CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions(status)"
        ]
        
        for index_sql in indexes:
            try:
                self.cursor.execute(index_sql)
            except Exception as e:
                logger.error(f"Failed to create index: {e}")
        
        self.connection.commit()
    
    # CRUD Operations for Memory Items
    def create_memory_item(self, content: str, item_type: str, source: str = None, 
                          metadata: Dict = None, tags: str = None, confidence: float = 1.0) -> int:
        """Create a new memory item"""
        try:
            sql = """
                INSERT INTO memory_items (content, type, source, metadata, tags, confidence)
                VALUES (?, ?, ?, ?, ?, ?)
            """
            metadata_json = json.dumps(metadata) if metadata else None
            self.cursor.execute(sql, (content, item_type, source, metadata_json, tags, confidence))
            # Don't auto-commit - let the caller control transactions
            return self.cursor.lastrowid
        except Exception as e:
            logger.error(f"Failed to create memory item: {e}")
            raise
    
    def get_memory_item(self, item_id: int) -> Optional[Dict]:
        """Get a memory item by ID"""
        try:
            sql = "SELECT * FROM memory_items WHERE id = ?"
            self.cursor.execute(sql, (item_id,))
            row = self.cursor.fetchone()
            return dict(row) if row else None
        except Exception as e:
            logger.error(f"Failed to get memory item: {e}")
            raise
    
    def update_memory_item(self, item_id: int, **kwargs) -> bool:
        """Update a memory item"""
        try:
            allowed_fields = ['content', 'type', 'source', 'metadata', 'tags', 'confidence']
            updates = []
            values = []
            
            for field, value in kwargs.items():
                if field in allowed_fields:
                    if field == 'metadata' and value is not None:
                        value = json.dumps(value)
                    updates.append(f"{field} = ?")
                    values.append(value)
            
            if not updates:
                return False
            
            updates.append("updated_at = CURRENT_TIMESTAMP")
            values.append(item_id)
            
            sql = f"UPDATE memory_items SET {', '.join(updates)} WHERE id = ?"
            self.cursor.execute(sql, values)
            # Don't auto-commit - let the caller control transactions
            return self.cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Failed to update memory item: {e}")
            raise
    
    def delete_memory_item(self, item_id: int) -> bool:
        """Delete a memory item"""
        try:
            sql = "DELETE FROM memory_items WHERE id = ?"
            self.cursor.execute(sql, (item_id,))
            # Don't auto-commit - let the caller control transactions
            return self.cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Failed to delete memory item: {e}")
            raise
    
    def search_memory_items(self, query: str = None, item_type: str = None, 
                           tags: str = None, limit: int = 100) -> List[Dict]:
        """Search memory items with filters"""
        try:
            sql = "SELECT * FROM memory_items WHERE 1=1"
            params = []
            
            if query:
                sql += " AND content LIKE ?"
                params.append(f"%{query}%")
            
            if item_type:
                sql += " AND type = ?"
                params.append(item_type)
            
            if tags:
                sql += " AND tags LIKE ?"
                params.append(f"%{tags}%")
            
            sql += " ORDER BY created_at DESC LIMIT ?"
            params.append(limit)
            
            self.cursor.execute(sql, params)
            rows = self.cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Failed to search memory items: {e}")
            raise
    
    # CRUD Operations for Rules
    def create_rule(self, rule_text: str, category: str = None, priority: int = 1,
                   metadata: Dict = None) -> int:
        """Create a new rule"""
        try:
            sql = """
                INSERT INTO rules (rule_text, category, priority, metadata)
                VALUES (?, ?, ?, ?)
            """
            metadata_json = json.dumps(metadata) if metadata else None
            self.cursor.execute(sql, (rule_text, category, priority, metadata_json))
            # Don't auto-commit - let the caller control transactions
            return self.cursor.lastrowid
        except Exception as e:
            logger.error(f"Failed to create rule: {e}")
            raise
    
    def get_rules(self, category: str = None, active_only: bool = True) -> List[Dict]:
        """Get rules with optional filtering"""
        try:
            sql = "SELECT * FROM rules WHERE 1=1"
            params = []
            
            if active_only:
                sql += " AND is_active = 1"
            
            if category:
                sql += " AND category = ?"
                params.append(category)
            
            sql += " ORDER BY priority DESC, created_at DESC"
            
            self.cursor.execute(sql, params)
            rows = self.cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Failed to get rules: {e}")
            raise
    
    # CRUD Operations for Sessions
    def create_session(self, session_id: str, metadata: Dict = None) -> bool:
        """Create a new session"""
        try:
            sql = """
                INSERT INTO sessions (session_id, metadata)
                VALUES (?, ?)
            """
            metadata_json = json.dumps(metadata) if metadata else None
            self.cursor.execute(sql, (session_id, metadata_json))
            # Don't auto-commit - let the caller control transactions
            return True
        except Exception as e:
            logger.error(f"Failed to create session: {e}")
            # If session already exists, return True (idempotent)
            if "UNIQUE constraint failed" in str(e):
                return True
            raise
    
    def end_session(self, session_id: str, summary: str = None) -> bool:
        """End a session"""
        try:
            sql = """
                UPDATE sessions 
                SET end_time = CURRENT_TIMESTAMP, status = 'ended', summary = ?
                WHERE session_id = ?
            """
            self.cursor.execute(sql, (summary, session_id))
            # Don't auto-commit - let the caller control transactions
            return self.cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Failed to end session: {e}")
            raise
    
    # Transaction Management
    def begin_transaction(self):
        """Begin a database transaction"""
        self.connection.execute("BEGIN TRANSACTION")
    
    def commit_transaction(self):
        """Commit the current transaction"""
        self.connection.commit()
    
    def rollback_transaction(self):
        """Rollback the current transaction"""
        self.connection.rollback()
    

    
    # Database Statistics
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        try:
            stats = {}
            tables = ['memory_items', 'rules', 'conflicts', 'patterns', 'sessions']
            
            for table in tables:
                self.cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = self.cursor.fetchone()[0]
                stats[f"{table}_count"] = count
            
            # Get recent activity
            self.cursor.execute("""
                SELECT COUNT(*) FROM memory_items 
                WHERE created_at >= datetime('now', '-24 hours')
            """)
            stats['recent_items_24h'] = self.cursor.fetchone()[0]
            
            return stats
        except Exception as e:
            logger.error(f"Failed to get database stats: {e}")
            raise
    
    # Migration System
    def run_migration(self, migration_sql: str) -> bool:
        """Run a database migration"""
        try:
            self.cursor.execute(migration_sql)
            self.connection.commit()
            logger.info("Migration executed successfully")
            return True
        except Exception as e:
            logger.error(f"Migration failed: {e}")
            self.connection.rollback()
            raise
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


# Test data generator for development
def generate_test_data(db_schema: DatabaseSchema, num_records: int = 1000):
    """Generate test data for development and testing"""
    import random
    
    # Sample data
    memory_types = ['fact', 'rule', 'experience', 'insight', 'pattern']
    rule_categories = ['writing', 'coding', 'decision', 'communication', 'learning']
    tags_samples = ['important', 'urgent', 'reference', 'tutorial', 'best-practice']
    
    try:
        # Generate memory items
        for i in range(num_records):
            content = f"Test memory item {i+1}: This is sample content for testing purposes."
            item_type = random.choice(memory_types)
            tags = random.choice(tags_samples)
            confidence = random.uniform(0.5, 1.0)
            
            db_schema.create_memory_item(
                content=content,
                item_type=item_type,
                source="test_generator",
                tags=tags,
                confidence=confidence
            )
        
        # Generate rules
        for i in range(50):
            rule_text = f"Test rule {i+1}: Always {random.choice(['check', 'verify', 'test', 'document'])} before proceeding."
            category = random.choice(rule_categories)
            priority = random.randint(1, 5)
            
            db_schema.create_rule(
                rule_text=rule_text,
                category=category,
                priority=priority
            )
        
        # Generate sessions
        for i in range(10):
            session_id = f"test_session_{i+1}_{int(time.time())}"
            db_schema.create_session(session_id, {"test": True})
        
        logger.info(f"Generated {num_records} test records successfully")
        
    except Exception as e:
        logger.error(f"Failed to generate test data: {e}")
        raise 