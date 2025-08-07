#!/usr/bin/env python3
"""
EN-01 Core Implementation - Prompt Tracker
Phoenix Memory System - Engine Layer

Tracks all prompts and outcomes for analysis and optimization.
"""

import json
import logging
import time
import hashlib
from datetime import datetime
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
import sqlite3
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PromptTracker:
    """Core Prompt Tracking System for Phoenix Memory System"""
    
    def __init__(self, db_path: str = "prompt_tracker.db"):
        """
        Initialize prompt tracker
        
        Args:
            db_path: Path to database file
        """
        self.db_path = db_path
        self.connection = None
        self.cursor = None
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database connection and create tables"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            self.cursor = self.connection.cursor()
            self._create_tables()
            self._create_indexes()
            logger.info(f"Prompt tracker initialized: {self.db_path}")
            
        except Exception as e:
            logger.error(f"Prompt tracker initialization failed: {e}")
            raise
    
    def _create_tables(self):
        """Create all required tables"""
        tables = {
            "prompts": """
                CREATE TABLE IF NOT EXISTS prompts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    prompt_id VARCHAR(64) UNIQUE NOT NULL,
                    prompt_text TEXT NOT NULL,
                    prompt_type VARCHAR(50),
                    prompt_version VARCHAR(20),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata JSON,
                    tags TEXT,
                    source VARCHAR(100)
                )
            """,
            "outcomes": """
                CREATE TABLE IF NOT EXISTS outcomes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    prompt_id VARCHAR(64) NOT NULL,
                    outcome_id VARCHAR(64) UNIQUE NOT NULL,
                    outcome_text TEXT,
                    outcome_type VARCHAR(50),
                    success_score REAL DEFAULT 0.0,
                    quality_score REAL DEFAULT 0.0,
                    response_time REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata JSON,
                    feedback TEXT,
                    FOREIGN KEY (prompt_id) REFERENCES prompts (prompt_id)
                )
            """,
            "prompt_versions": """
                CREATE TABLE IF NOT EXISTS prompt_versions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    prompt_id VARCHAR(64) NOT NULL,
                    version_number INTEGER NOT NULL,
                    prompt_text TEXT NOT NULL,
                    changes_description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    created_by VARCHAR(100),
                    FOREIGN KEY (prompt_id) REFERENCES prompts (prompt_id)
                )
            """,
            "analytics": """
                CREATE TABLE IF NOT EXISTS analytics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    prompt_id VARCHAR(64),
                    metric_name VARCHAR(50) NOT NULL,
                    metric_value REAL,
                    metric_unit VARCHAR(20),
                    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata JSON,
                    FOREIGN KEY (prompt_id) REFERENCES prompts (prompt_id)
                )
            """
        }
        
        for table_name, table_sql in tables.items():
            try:
                self.cursor.execute(table_sql)
                logger.info(f"Created table: {table_name}")
            except Exception as e:
                logger.error(f"Failed to create table {table_name}: {e}")
                raise
        
        self.connection.commit()
    
    def _create_indexes(self):
        """Create indexes for performance"""
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_prompts_prompt_id ON prompts (prompt_id)",
            "CREATE INDEX IF NOT EXISTS idx_prompts_type ON prompts (prompt_type)",
            "CREATE INDEX IF NOT EXISTS idx_prompts_created_at ON prompts (created_at)",
            "CREATE INDEX IF NOT EXISTS idx_outcomes_prompt_id ON outcomes (prompt_id)",
            "CREATE INDEX IF NOT EXISTS idx_outcomes_success_score ON outcomes (success_score)",
            "CREATE INDEX IF NOT EXISTS idx_outcomes_quality_score ON outcomes (quality_score)",
            "CREATE INDEX IF NOT EXISTS idx_analytics_prompt_id ON analytics (prompt_id)",
            "CREATE INDEX IF NOT EXISTS idx_analytics_metric_name ON analytics (metric_name)"
        ]
        
        for index_sql in indexes:
            try:
                self.cursor.execute(index_sql)
            except Exception as e:
                logger.warning(f"Failed to create index: {e}")
        
        self.connection.commit()
    
    def create_prompt(self, prompt_text: str, prompt_type: str = "general", 
                     prompt_version: str = "1.0", metadata: Dict = None, 
                     tags: str = None, source: str = None) -> str:
        """
        Create a new prompt record
        
        Args:
            prompt_text: The prompt text
            prompt_type: Type of prompt (e.g., 'general', 'specific', 'creative')
            prompt_version: Version of the prompt
            metadata: Additional metadata
            tags: Comma-separated tags
            source: Source of the prompt
            
        Returns:
            prompt_id: Unique identifier for the prompt
        """
        try:
            prompt_id = str(uuid.uuid4())
            
            self.cursor.execute("""
                INSERT INTO prompts (prompt_id, prompt_text, prompt_type, prompt_version, 
                                  metadata, tags, source)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                prompt_id,
                prompt_text,
                prompt_type,
                prompt_version,
                json.dumps(metadata) if metadata else None,
                tags,
                source
            ))
            
            self.connection.commit()
            logger.info(f"Created prompt: {prompt_id}")
            return prompt_id
            
        except Exception as e:
            logger.error(f"Failed to create prompt: {e}")
            raise
    
    def get_prompt(self, prompt_id: str) -> Optional[Dict]:
        """
        Get a prompt by ID
        
        Args:
            prompt_id: Unique identifier for the prompt
            
        Returns:
            Prompt data or None if not found
        """
        try:
            self.cursor.execute("""
                SELECT * FROM prompts WHERE prompt_id = ?
            """, (prompt_id,))
            
            row = self.cursor.fetchone()
            if row:
                return dict(row)
            return None
            
        except Exception as e:
            logger.error(f"Failed to get prompt {prompt_id}: {e}")
            return None
    
    def update_prompt(self, prompt_id: str, **kwargs) -> bool:
        """
        Update a prompt record
        
        Args:
            prompt_id: Unique identifier for the prompt
            **kwargs: Fields to update
            
        Returns:
            True if successful, False otherwise
        """
        try:
            valid_fields = ['prompt_text', 'prompt_type', 'prompt_version', 
                          'metadata', 'tags', 'source']
            
            update_fields = []
            update_values = []
            
            for field, value in kwargs.items():
                if field in valid_fields:
                    update_fields.append(f"{field} = ?")
                    if field == 'metadata' and isinstance(value, dict):
                        update_values.append(json.dumps(value))
                    else:
                        update_values.append(value)
            
            if not update_fields:
                return False
            
            update_values.append(prompt_id)
            
            sql = f"""
                UPDATE prompts 
                SET {', '.join(update_fields)}
                WHERE prompt_id = ?
            """
            
            self.cursor.execute(sql, update_values)
            self.connection.commit()
            
            logger.info(f"Updated prompt: {prompt_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update prompt {prompt_id}: {e}")
            return False
    
    def record_outcome(self, prompt_id: str, outcome_text: str = None, 
                      outcome_type: str = "response", success_score: float = 0.0,
                      quality_score: float = 0.0, response_time: float = None,
                      metadata: Dict = None, feedback: str = None) -> str:
        """
        Record an outcome for a prompt
        
        Args:
            prompt_id: ID of the prompt
            outcome_text: The outcome text
            outcome_type: Type of outcome
            success_score: Success score (0.0 to 1.0)
            quality_score: Quality score (0.0 to 1.0)
            response_time: Response time in seconds
            metadata: Additional metadata
            feedback: Feedback text
            
        Returns:
            outcome_id: Unique identifier for the outcome
        """
        try:
            outcome_id = str(uuid.uuid4())
            
            self.cursor.execute("""
                INSERT INTO outcomes (prompt_id, outcome_id, outcome_text, outcome_type,
                                   success_score, quality_score, response_time, 
                                   metadata, feedback)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                prompt_id,
                outcome_id,
                outcome_text,
                outcome_type,
                success_score,
                quality_score,
                response_time,
                json.dumps(metadata) if metadata else None,
                feedback
            ))
            
            self.connection.commit()
            logger.info(f"Recorded outcome: {outcome_id} for prompt: {prompt_id}")
            return outcome_id
            
        except Exception as e:
            logger.error(f"Failed to record outcome for prompt {prompt_id}: {e}")
            raise
    
    def get_outcomes(self, prompt_id: str = None, limit: int = 100) -> List[Dict]:
        """
        Get outcomes, optionally filtered by prompt_id
        
        Args:
            prompt_id: Optional prompt ID to filter by
            limit: Maximum number of results
            
        Returns:
            List of outcome records
        """
        try:
            if prompt_id:
                self.cursor.execute("""
                    SELECT * FROM outcomes WHERE prompt_id = ? ORDER BY created_at DESC LIMIT ?
                """, (prompt_id, limit))
            else:
                self.cursor.execute("""
                    SELECT * FROM outcomes ORDER BY created_at DESC LIMIT ?
                """, (limit,))
            
            rows = self.cursor.fetchall()
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get outcomes: {e}")
            return []
    
    def create_prompt_version(self, prompt_id: str, prompt_text: str, 
                            version_number: int, changes_description: str = None,
                            created_by: str = None) -> bool:
        """
        Create a new version of a prompt
        
        Args:
            prompt_id: ID of the prompt
            prompt_text: New prompt text
            version_number: Version number
            changes_description: Description of changes
            created_by: Who created this version
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.cursor.execute("""
                INSERT INTO prompt_versions (prompt_id, version_number, prompt_text,
                                          changes_description, created_by)
                VALUES (?, ?, ?, ?, ?)
            """, (
                prompt_id,
                version_number,
                prompt_text,
                changes_description,
                created_by
            ))
            
            self.connection.commit()
            logger.info(f"Created prompt version {version_number} for prompt: {prompt_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create prompt version: {e}")
            return False
    
    def get_prompt_versions(self, prompt_id: str) -> List[Dict]:
        """
        Get all versions of a prompt
        
        Args:
            prompt_id: ID of the prompt
            
        Returns:
            List of prompt versions
        """
        try:
            self.cursor.execute("""
                SELECT * FROM prompt_versions WHERE prompt_id = ? ORDER BY version_number
            """, (prompt_id,))
            
            rows = self.cursor.fetchall()
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get prompt versions: {e}")
            return []
    
    def record_analytics(self, prompt_id: str, metric_name: str, metric_value: float,
                        metric_unit: str = None, metadata: Dict = None) -> bool:
        """
        Record analytics for a prompt
        
        Args:
            prompt_id: ID of the prompt
            metric_name: Name of the metric
            metric_value: Value of the metric
            metric_unit: Unit of measurement
            metadata: Additional metadata
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.cursor.execute("""
                INSERT INTO analytics (prompt_id, metric_name, metric_value, metric_unit, metadata)
                VALUES (?, ?, ?, ?, ?)
            """, (
                prompt_id,
                metric_name,
                metric_value,
                metric_unit,
                json.dumps(metadata) if metadata else None
            ))
            
            self.connection.commit()
            logger.info(f"Recorded analytics: {metric_name} = {metric_value} for prompt: {prompt_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to record analytics: {e}")
            return False
    
    def get_analytics(self, prompt_id: str = None, metric_name: str = None, 
                     limit: int = 100) -> List[Dict]:
        """
        Get analytics data
        
        Args:
            prompt_id: Optional prompt ID to filter by
            metric_name: Optional metric name to filter by
            limit: Maximum number of results
            
        Returns:
            List of analytics records
        """
        try:
            conditions = []
            params = []
            
            if prompt_id:
                conditions.append("prompt_id = ?")
                params.append(prompt_id)
            
            if metric_name:
                conditions.append("metric_name = ?")
                params.append(metric_name)
            
            where_clause = " AND ".join(conditions) if conditions else "1=1"
            params.append(limit)
            
            sql = f"""
                SELECT * FROM analytics 
                WHERE {where_clause} 
                ORDER BY recorded_at DESC 
                LIMIT ?
            """
            
            self.cursor.execute(sql, params)
            rows = self.cursor.fetchall()
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get analytics: {e}")
            return []
    
    def search_prompts(self, query: str = None, prompt_type: str = None, 
                      tags: str = None, limit: int = 100) -> List[Dict]:
        """
        Search prompts with various filters
        
        Args:
            query: Text to search in prompt_text
            prompt_type: Filter by prompt type
            tags: Filter by tags
            limit: Maximum number of results
            
        Returns:
            List of matching prompts
        """
        try:
            conditions = []
            params = []
            
            if query:
                conditions.append("prompt_text LIKE ?")
                params.append(f"%{query}%")
            
            if prompt_type:
                conditions.append("prompt_type = ?")
                params.append(prompt_type)
            
            if tags:
                conditions.append("tags LIKE ?")
                params.append(f"%{tags}%")
            
            where_clause = " AND ".join(conditions) if conditions else "1=1"
            params.append(limit)
            
            sql = f"""
                SELECT * FROM prompts 
                WHERE {where_clause} 
                ORDER BY created_at DESC 
                LIMIT ?
            """
            
            self.cursor.execute(sql, params)
            rows = self.cursor.fetchall()
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to search prompts: {e}")
            return []
    
    def get_prompt_stats(self) -> Dict[str, Any]:
        """
        Get comprehensive statistics about prompts
        
        Returns:
            Dictionary with various statistics
        """
        try:
            stats = {}
            
            # Total prompts
            self.cursor.execute("SELECT COUNT(*) FROM prompts")
            stats['total_prompts'] = self.cursor.fetchone()[0]
            
            # Prompts by type
            self.cursor.execute("""
                SELECT prompt_type, COUNT(*) as count 
                FROM prompts 
                GROUP BY prompt_type
            """)
            stats['prompts_by_type'] = dict(self.cursor.fetchall())
            
            # Total outcomes
            self.cursor.execute("SELECT COUNT(*) FROM outcomes")
            stats['total_outcomes'] = self.cursor.fetchone()[0]
            
            # Average success score
            self.cursor.execute("SELECT AVG(success_score) FROM outcomes")
            result = self.cursor.fetchone()[0]
            stats['avg_success_score'] = result if result else 0.0
            
            # Average quality score
            self.cursor.execute("SELECT AVG(quality_score) FROM outcomes")
            result = self.cursor.fetchone()[0]
            stats['avg_quality_score'] = result if result else 0.0
            
            # Average response time
            self.cursor.execute("SELECT AVG(response_time) FROM outcomes WHERE response_time IS NOT NULL")
            result = self.cursor.fetchone()[0]
            stats['avg_response_time'] = result if result else 0.0
            
            # Recent activity (last 24 hours)
            self.cursor.execute("""
                SELECT COUNT(*) FROM prompts 
                WHERE created_at >= datetime('now', '-1 day')
            """)
            stats['prompts_last_24h'] = self.cursor.fetchone()[0]
            
            self.cursor.execute("""
                SELECT COUNT(*) FROM outcomes 
                WHERE created_at >= datetime('now', '-1 day')
            """)
            stats['outcomes_last_24h'] = self.cursor.fetchone()[0]
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get prompt stats: {e}")
            return {}
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Prompt tracker closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def generate_test_data(prompt_tracker: PromptTracker, num_prompts: int = 50):
    """
    Generate test data for the prompt tracker
    
    Args:
        prompt_tracker: PromptTracker instance
        num_prompts: Number of test prompts to create
    """
    import random
    
    prompt_types = ['general', 'creative', 'analytical', 'conversational', 'technical']
    outcome_types = ['response', 'error', 'partial', 'timeout']
    
    for i in range(num_prompts):
        # Create prompt
        prompt_text = f"Test prompt {i+1}: Generate a response about topic {random.randint(1, 10)}"
        prompt_type = random.choice(prompt_types)
        
        prompt_id = prompt_tracker.create_prompt(
            prompt_text=prompt_text,
            prompt_type=prompt_type,
            prompt_version="1.0",
            metadata={"test": True, "iteration": i},
            tags=f"test,topic-{random.randint(1, 10)}",
            source="test_suite"
        )
        
        # Create outcomes for this prompt
        num_outcomes = random.randint(1, 5)
        for j in range(num_outcomes):
            outcome_text = f"Test outcome {j+1} for prompt {i+1}"
            outcome_type = random.choice(outcome_types)
            success_score = random.uniform(0.0, 1.0)
            quality_score = random.uniform(0.0, 1.0)
            response_time = random.uniform(0.1, 5.0)
            
            prompt_tracker.record_outcome(
                prompt_id=prompt_id,
                outcome_text=outcome_text,
                outcome_type=outcome_type,
                success_score=success_score,
                quality_score=quality_score,
                response_time=response_time,
                metadata={"test": True, "outcome_num": j},
                feedback=f"Test feedback {j+1}"
            )
        
        # Record some analytics
        prompt_tracker.record_analytics(
            prompt_id=prompt_id,
            metric_name="usage_count",
            metric_value=num_outcomes,
            metric_unit="count"
        )
        
        prompt_tracker.record_analytics(
            prompt_id=prompt_id,
            metric_name="avg_success",
            metric_value=success_score,
            metric_unit="score"
        )
    
    logger.info(f"Generated {num_prompts} test prompts with outcomes and analytics") 