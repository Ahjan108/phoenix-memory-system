#!/usr/bin/env python3
"""
EN-02 Core Implementation - Mirror Mode
Phoenix Memory System - Engine Layer

Simulates user's decision style for personalized interactions.
"""

import json
import logging
import time
import random
from datetime import datetime
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
import sqlite3
import uuid
import hashlib

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MirrorMode:
    """Core Mirror Mode System for Phoenix Memory System"""
    
    def __init__(self, db_path: str = "mirror_mode.db"):
        """
        Initialize mirror mode system
        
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
            logger.info(f"Mirror mode initialized: {self.db_path}")
            
        except Exception as e:
            logger.error(f"Mirror mode initialization failed: {e}")
            raise
    
    def _create_tables(self):
        """Create all required tables"""
        tables = {
            "user_profiles": """
                CREATE TABLE IF NOT EXISTS user_profiles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id VARCHAR(64) UNIQUE NOT NULL,
                    decision_style VARCHAR(50),
                    personality_type VARCHAR(50),
                    communication_preference VARCHAR(50),
                    risk_tolerance REAL DEFAULT 0.5,
                    decision_speed REAL DEFAULT 0.5,
                    detail_oriented REAL DEFAULT 0.5,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata JSON
                )
            """,
            "decision_patterns": """
                CREATE TABLE IF NOT EXISTS decision_patterns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id VARCHAR(64) NOT NULL,
                    pattern_id VARCHAR(64) UNIQUE NOT NULL,
                    decision_type VARCHAR(50),
                    decision_context TEXT,
                    decision_outcome TEXT,
                    confidence_level REAL DEFAULT 0.5,
                    response_time REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata JSON,
                    FOREIGN KEY (user_id) REFERENCES user_profiles (user_id)
                )
            """,
            "mirror_sessions": """
                CREATE TABLE IF NOT EXISTS mirror_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id VARCHAR(64) UNIQUE NOT NULL,
                    user_id VARCHAR(64) NOT NULL,
                    session_type VARCHAR(50),
                    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    end_time TIMESTAMP,
                    success_score REAL DEFAULT 0.0,
                    prediction_accuracy REAL DEFAULT 0.0,
                    metadata JSON,
                    FOREIGN KEY (user_id) REFERENCES user_profiles (user_id)
                )
            """,
            "prediction_results": """
                CREATE TABLE IF NOT EXISTS prediction_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id VARCHAR(64) NOT NULL,
                    prediction_id VARCHAR(64) UNIQUE NOT NULL,
                    predicted_decision TEXT,
                    actual_decision TEXT,
                    accuracy_score REAL DEFAULT 0.0,
                    confidence_score REAL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata JSON,
                    FOREIGN KEY (session_id) REFERENCES mirror_sessions (session_id)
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
            "CREATE INDEX IF NOT EXISTS idx_user_profiles_user_id ON user_profiles (user_id)",
            "CREATE INDEX IF NOT EXISTS idx_user_profiles_decision_style ON user_profiles (decision_style)",
            "CREATE INDEX IF NOT EXISTS idx_decision_patterns_user_id ON decision_patterns (user_id)",
            "CREATE INDEX IF NOT EXISTS idx_decision_patterns_decision_type ON decision_patterns (decision_type)",
            "CREATE INDEX IF NOT EXISTS idx_mirror_sessions_user_id ON mirror_sessions (user_id)",
            "CREATE INDEX IF NOT EXISTS idx_mirror_sessions_session_type ON mirror_sessions (session_type)",
            "CREATE INDEX IF NOT EXISTS idx_prediction_results_session_id ON prediction_results (session_id)"
        ]
        
        for index_sql in indexes:
            try:
                self.cursor.execute(index_sql)
            except Exception as e:
                logger.warning(f"Failed to create index: {e}")
        
        self.connection.commit()
    
    def create_user_profile(self, user_id: str, decision_style: str = "balanced",
                           personality_type: str = "neutral", communication_preference: str = "direct",
                           risk_tolerance: float = 0.5, decision_speed: float = 0.5,
                           detail_oriented: float = 0.5, metadata: Dict = None) -> bool:
        """
        Create a user profile for mirror mode
        
        Args:
            user_id: Unique identifier for the user
            decision_style: Style of decision making (e.g., 'analytical', 'intuitive', 'balanced')
            personality_type: Personality type (e.g., 'introvert', 'extrovert', 'neutral')
            communication_preference: Communication preference (e.g., 'direct', 'diplomatic', 'detailed')
            risk_tolerance: Risk tolerance level (0.0 to 1.0)
            decision_speed: Decision speed preference (0.0 to 1.0)
            detail_oriented: Detail orientation level (0.0 to 1.0)
            metadata: Additional metadata
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.cursor.execute("""
                INSERT INTO user_profiles (user_id, decision_style, personality_type, 
                                        communication_preference, risk_tolerance, decision_speed,
                                        detail_oriented, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                decision_style,
                personality_type,
                communication_preference,
                risk_tolerance,
                decision_speed,
                detail_oriented,
                json.dumps(metadata) if metadata else None
            ))
            
            self.connection.commit()
            logger.info(f"Created user profile: {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create user profile {user_id}: {e}")
            return False
    
    def get_user_profile(self, user_id: str) -> Optional[Dict]:
        """
        Get a user profile by ID
        
        Args:
            user_id: Unique identifier for the user
            
        Returns:
            User profile data or None if not found
        """
        try:
            self.cursor.execute("""
                SELECT * FROM user_profiles WHERE user_id = ?
            """, (user_id,))
            
            row = self.cursor.fetchone()
            if row:
                return dict(row)
            return None
            
        except Exception as e:
            logger.error(f"Failed to get user profile {user_id}: {e}")
            return None
    
    def update_user_profile(self, user_id: str, **kwargs) -> bool:
        """
        Update a user profile
        
        Args:
            user_id: Unique identifier for the user
            **kwargs: Fields to update
            
        Returns:
            True if successful, False otherwise
        """
        try:
            valid_fields = ['decision_style', 'personality_type', 'communication_preference',
                          'risk_tolerance', 'decision_speed', 'detail_oriented', 'metadata']
            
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
            
            update_fields.append("updated_at = CURRENT_TIMESTAMP")
            update_values.append(user_id)
            
            sql = f"""
                UPDATE user_profiles 
                SET {', '.join(update_fields)}
                WHERE user_id = ?
            """
            
            self.cursor.execute(sql, update_values)
            self.connection.commit()
            
            logger.info(f"Updated user profile: {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update user profile {user_id}: {e}")
            return False
    
    def record_decision_pattern(self, user_id: str, decision_type: str, decision_context: str,
                              decision_outcome: str, confidence_level: float = 0.5,
                              response_time: float = None, metadata: Dict = None) -> str:
        """
        Record a decision pattern for a user
        
        Args:
            user_id: ID of the user
            decision_type: Type of decision (e.g., 'binary', 'multiple_choice', 'open_ended')
            decision_context: Context of the decision
            decision_outcome: The decision made
            confidence_level: Confidence level (0.0 to 1.0)
            response_time: Response time in seconds
            metadata: Additional metadata
            
        Returns:
            pattern_id: Unique identifier for the decision pattern
        """
        try:
            pattern_id = str(uuid.uuid4())
            
            self.cursor.execute("""
                INSERT INTO decision_patterns (user_id, pattern_id, decision_type, decision_context,
                                            decision_outcome, confidence_level, response_time, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                pattern_id,
                decision_type,
                decision_context,
                decision_outcome,
                confidence_level,
                response_time,
                json.dumps(metadata) if metadata else None
            ))
            
            self.connection.commit()
            logger.info(f"Recorded decision pattern: {pattern_id} for user: {user_id}")
            return pattern_id
            
        except Exception as e:
            logger.error(f"Failed to record decision pattern for user {user_id}: {e}")
            raise
    
    def get_decision_patterns(self, user_id: str = None, decision_type: str = None, 
                            limit: int = 100) -> List[Dict]:
        """
        Get decision patterns, optionally filtered
        
        Args:
            user_id: Optional user ID to filter by
            decision_type: Optional decision type to filter by
            limit: Maximum number of results
            
        Returns:
            List of decision pattern records
        """
        try:
            conditions = []
            params = []
            
            if user_id:
                conditions.append("user_id = ?")
                params.append(user_id)
            
            if decision_type:
                conditions.append("decision_type = ?")
                params.append(decision_type)
            
            where_clause = " AND ".join(conditions) if conditions else "1=1"
            params.append(limit)
            
            sql = f"""
                SELECT * FROM decision_patterns 
                WHERE {where_clause} 
                ORDER BY created_at DESC 
                LIMIT ?
            """
            
            self.cursor.execute(sql, params)
            rows = self.cursor.fetchall()
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get decision patterns: {e}")
            return []
    
    def start_mirror_session(self, user_id: str, session_type: str = "prediction",
                           metadata: Dict = None) -> str:
        """
        Start a mirror mode session
        
        Args:
            user_id: ID of the user
            session_type: Type of session (e.g., 'prediction', 'learning', 'validation')
            metadata: Additional metadata
            
        Returns:
            session_id: Unique identifier for the session
        """
        try:
            session_id = str(uuid.uuid4())
            
            self.cursor.execute("""
                INSERT INTO mirror_sessions (session_id, user_id, session_type, metadata)
                VALUES (?, ?, ?, ?)
            """, (
                session_id,
                user_id,
                session_type,
                json.dumps(metadata) if metadata else None
            ))
            
            self.connection.commit()
            logger.info(f"Started mirror session: {session_id} for user: {user_id}")
            return session_id
            
        except Exception as e:
            logger.error(f"Failed to start mirror session for user {user_id}: {e}")
            raise
    
    def end_mirror_session(self, session_id: str, success_score: float = 0.0,
                          prediction_accuracy: float = 0.0, metadata: Dict = None) -> bool:
        """
        End a mirror mode session
        
        Args:
            session_id: ID of the session
            success_score: Success score (0.0 to 1.0)
            prediction_accuracy: Prediction accuracy (0.0 to 1.0)
            metadata: Additional metadata
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.cursor.execute("""
                UPDATE mirror_sessions 
                SET end_time = CURRENT_TIMESTAMP, success_score = ?, prediction_accuracy = ?, metadata = ?
                WHERE session_id = ?
            """, (
                success_score,
                prediction_accuracy,
                json.dumps(metadata) if metadata else None,
                session_id
            ))
            
            self.connection.commit()
            logger.info(f"Ended mirror session: {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to end mirror session {session_id}: {e}")
            return False
    
    def predict_decision(self, user_id: str, decision_context: str, decision_type: str = "binary",
                        confidence_threshold: float = 0.7) -> Dict[str, Any]:
        """
        Predict a user's decision based on their patterns
        
        Args:
            user_id: ID of the user
            decision_context: Context of the decision
            decision_type: Type of decision to predict
            confidence_threshold: Minimum confidence threshold
            
        Returns:
            Prediction result with decision and confidence
        """
        try:
            # Get user profile
            profile = self.get_user_profile(user_id)
            if not profile:
                return {"predicted_decision": None, "confidence": 0.0, "error": "User profile not found"}
            
            # Get historical decision patterns
            patterns = self.get_decision_patterns(user_id=user_id, decision_type=decision_type, limit=50)
            
            if not patterns:
                # No patterns available, use profile-based prediction
                return self._predict_from_profile(profile, decision_context, decision_type)
            
            # Analyze patterns to predict decision
            prediction = self._analyze_patterns_for_prediction(patterns, decision_context, profile)
            
            if prediction['confidence'] >= confidence_threshold:
                return prediction
            else:
                # Fall back to profile-based prediction
                return self._predict_from_profile(profile, decision_context, decision_type)
            
        except Exception as e:
            logger.error(f"Failed to predict decision for user {user_id}: {e}")
            return {"predicted_decision": None, "confidence": 0.0, "error": str(e)}
    
    def _predict_from_profile(self, profile: Dict, decision_context: str, decision_type: str) -> Dict[str, Any]:
        """Predict decision based on user profile characteristics"""
        try:
            # Extract profile characteristics
            risk_tolerance = profile.get('risk_tolerance', 0.5)
            decision_speed = profile.get('decision_speed', 0.5)
            detail_oriented = profile.get('detail_oriented', 0.5)
            decision_style = profile.get('decision_style', 'balanced')
            
            # Simple prediction logic based on profile
            if decision_type == "binary":
                # For binary decisions, use risk tolerance as bias
                if risk_tolerance > 0.6:
                    predicted_decision = "yes"
                    confidence = min(0.8, risk_tolerance + 0.2)
                elif risk_tolerance < 0.4:
                    predicted_decision = "no"
                    confidence = min(0.8, (1 - risk_tolerance) + 0.2)
                else:
                    predicted_decision = "maybe"
                    confidence = 0.5
            else:
                # For other decision types, use decision style
                if decision_style == "analytical":
                    predicted_decision = "detailed_analysis"
                    confidence = detail_oriented
                elif decision_style == "intuitive":
                    predicted_decision = "quick_decision"
                    confidence = decision_speed
                else:
                    predicted_decision = "balanced_approach"
                    confidence = 0.6
            
            return {
                "predicted_decision": predicted_decision,
                "confidence": confidence,
                "method": "profile_based",
                "profile_characteristics": {
                    "risk_tolerance": risk_tolerance,
                    "decision_speed": decision_speed,
                    "detail_oriented": detail_oriented,
                    "decision_style": decision_style
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to predict from profile: {e}")
            return {"predicted_decision": None, "confidence": 0.0, "error": str(e)}
    
    def _analyze_patterns_for_prediction(self, patterns: List[Dict], decision_context: str, 
                                       profile: Dict) -> Dict[str, Any]:
        """Analyze decision patterns to make a prediction"""
        try:
            # Simple pattern analysis
            # Count outcomes and calculate confidence based on frequency
            outcome_counts = {}
            total_patterns = len(patterns)
            
            for pattern in patterns:
                outcome = pattern['decision_outcome']
                if outcome in outcome_counts:
                    outcome_counts[outcome] += 1
                else:
                    outcome_counts[outcome] = 1
            
            if not outcome_counts:
                return {"predicted_decision": None, "confidence": 0.0, "error": "No patterns to analyze"}
            
            # Find most common outcome
            most_common_outcome = max(outcome_counts.items(), key=lambda x: x[1])
            predicted_decision = most_common_outcome[0]
            frequency = most_common_outcome[1] / total_patterns
            
            # Calculate confidence based on frequency and pattern consistency
            confidence = min(0.9, frequency + 0.1)
            
            return {
                "predicted_decision": predicted_decision,
                "confidence": confidence,
                "method": "pattern_analysis",
                "pattern_count": total_patterns,
                "outcome_distribution": outcome_counts
            }
            
        except Exception as e:
            logger.error(f"Failed to analyze patterns: {e}")
            return {"predicted_decision": None, "confidence": 0.0, "error": str(e)}
    
    def record_prediction_result(self, session_id: str, predicted_decision: str,
                               actual_decision: str, accuracy_score: float = 0.0,
                               confidence_score: float = 0.0, metadata: Dict = None) -> str:
        """
        Record a prediction result
        
        Args:
            session_id: ID of the session
            predicted_decision: The predicted decision
            actual_decision: The actual decision made
            accuracy_score: Accuracy score (0.0 to 1.0)
            confidence_score: Confidence score (0.0 to 1.0)
            metadata: Additional metadata
            
        Returns:
            prediction_id: Unique identifier for the prediction result
        """
        try:
            prediction_id = str(uuid.uuid4())
            
            self.cursor.execute("""
                INSERT INTO prediction_results (session_id, prediction_id, predicted_decision,
                                            actual_decision, accuracy_score, confidence_score, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id,
                prediction_id,
                predicted_decision,
                actual_decision,
                accuracy_score,
                confidence_score,
                json.dumps(metadata) if metadata else None
            ))
            
            self.connection.commit()
            logger.info(f"Recorded prediction result: {prediction_id}")
            return prediction_id
            
        except Exception as e:
            logger.error(f"Failed to record prediction result: {e}")
            raise
    
    def get_prediction_results(self, session_id: str = None, limit: int = 100) -> List[Dict]:
        """
        Get prediction results
        
        Args:
            session_id: Optional session ID to filter by
            limit: Maximum number of results
            
        Returns:
            List of prediction result records
        """
        try:
            if session_id:
                self.cursor.execute("""
                    SELECT * FROM prediction_results WHERE session_id = ? ORDER BY created_at DESC LIMIT ?
                """, (session_id, limit))
            else:
                self.cursor.execute("""
                    SELECT * FROM prediction_results ORDER BY created_at DESC LIMIT ?
                """, (limit,))
            
            rows = self.cursor.fetchall()
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get prediction results: {e}")
            return []
    
    def get_mirror_stats(self) -> Dict[str, Any]:
        """
        Get comprehensive statistics about mirror mode
        
        Returns:
            Dictionary with various statistics
        """
        try:
            stats = {}
            
            # Total user profiles
            self.cursor.execute("SELECT COUNT(*) FROM user_profiles")
            stats['total_users'] = self.cursor.fetchone()[0]
            
            # Total decision patterns
            self.cursor.execute("SELECT COUNT(*) FROM decision_patterns")
            stats['total_patterns'] = self.cursor.fetchone()[0]
            
            # Total mirror sessions
            self.cursor.execute("SELECT COUNT(*) FROM mirror_sessions")
            stats['total_sessions'] = self.cursor.fetchone()[0]
            
            # Average prediction accuracy
            self.cursor.execute("SELECT AVG(prediction_accuracy) FROM mirror_sessions WHERE prediction_accuracy IS NOT NULL")
            result = self.cursor.fetchone()[0]
            stats['avg_prediction_accuracy'] = result if result else 0.0
            
            # Average success score
            self.cursor.execute("SELECT AVG(success_score) FROM mirror_sessions WHERE success_score IS NOT NULL")
            result = self.cursor.fetchone()[0]
            stats['avg_success_score'] = result if result else 0.0
            
            # Users by decision style
            self.cursor.execute("""
                SELECT decision_style, COUNT(*) as count 
                FROM user_profiles 
                GROUP BY decision_style
            """)
            stats['users_by_decision_style'] = dict(self.cursor.fetchall())
            
            # Recent activity (last 24 hours)
            self.cursor.execute("""
                SELECT COUNT(*) FROM mirror_sessions 
                WHERE start_time >= datetime('now', '-1 day')
            """)
            stats['sessions_last_24h'] = self.cursor.fetchone()[0]
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get mirror stats: {e}")
            return {}
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Mirror mode closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def generate_test_data(mirror_mode: MirrorMode, num_users: int = 10):
    """
    Generate test data for the mirror mode
    
    Args:
        mirror_mode: MirrorMode instance
        num_users: Number of test users to create
    """
    import random
    
    decision_styles = ['analytical', 'intuitive', 'balanced', 'cautious', 'impulsive']
    personality_types = ['introvert', 'extrovert', 'neutral', 'ambivert']
    communication_preferences = ['direct', 'diplomatic', 'detailed', 'concise']
    decision_types = ['binary', 'multiple_choice', 'open_ended', 'prioritization']
    
    for i in range(num_users):
        user_id = f"test_user_{i+1}"
        
        # Create user profile
        mirror_mode.create_user_profile(
            user_id=user_id,
            decision_style=random.choice(decision_styles),
            personality_type=random.choice(personality_types),
            communication_preference=random.choice(communication_preferences),
            risk_tolerance=random.uniform(0.1, 0.9),
            decision_speed=random.uniform(0.2, 0.8),
            detail_oriented=random.uniform(0.3, 0.9),
            metadata={"test": True, "user_num": i+1}
        )
        
        # Create decision patterns for each user
        num_patterns = random.randint(5, 15)
        for j in range(num_patterns):
            decision_type = random.choice(decision_types)
            decision_context = f"Test decision context {j+1}"
            
            if decision_type == "binary":
                decision_outcome = random.choice(["yes", "no", "maybe"])
            elif decision_type == "multiple_choice":
                decision_outcome = random.choice(["option_a", "option_b", "option_c"])
            else:
                decision_outcome = f"outcome_{j+1}"
            
            mirror_mode.record_decision_pattern(
                user_id=user_id,
                decision_type=decision_type,
                decision_context=decision_context,
                decision_outcome=decision_outcome,
                confidence_level=random.uniform(0.3, 0.9),
                response_time=random.uniform(1.0, 10.0),
                metadata={"test": True, "pattern_num": j+1}
            )
        
        # Create a mirror session
        session_id = mirror_mode.start_mirror_session(
            user_id=user_id,
            session_type="prediction",
            metadata={"test": True, "session_num": i+1}
        )
        
        # Record some prediction results
        for k in range(3):
            predicted = random.choice(["yes", "no", "maybe"])
            actual = random.choice(["yes", "no", "maybe"])
            accuracy = 1.0 if predicted == actual else 0.0
            
            mirror_mode.record_prediction_result(
                session_id=session_id,
                predicted_decision=predicted,
                actual_decision=actual,
                accuracy_score=accuracy,
                confidence_score=random.uniform(0.5, 0.9),
                metadata={"test": True, "prediction_num": k+1}
            )
        
        # End the session
        mirror_mode.end_mirror_session(
            session_id=session_id,
            success_score=random.uniform(0.6, 0.9),
            prediction_accuracy=random.uniform(0.5, 0.8),
            metadata={"test": True, "completed": True}
        )
    
    logger.info(f"Generated {num_users} test users with decision patterns and mirror sessions") 