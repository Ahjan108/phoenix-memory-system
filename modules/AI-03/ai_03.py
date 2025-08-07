#!/usr/bin/env python3
"""
AI-03: Evolution Tracker
Phoenix Memory System - Change detection and evolution monitoring
"""

import logging
import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
import statistics
import math

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class EvolutionEvent:
    """Represents an evolution event in the system"""
    timestamp: datetime
    entity_id: str
    entity_type: str
    change_type: str
    old_value: Any
    new_value: Any
    magnitude: float
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class Trend:
    """Represents a detected trend"""
    trend_id: str
    entity_id: str
    trend_type: str
    direction: str  # 'increasing', 'decreasing', 'stable', 'volatile'
    strength: float  # 0.0 to 1.0
    start_time: datetime
    end_time: datetime
    data_points: int
    confidence: float


class EvolutionTracker:
    """Advanced evolution tracking for Phoenix Memory System"""
    
    def __init__(self, db_path: str = "evolution_tracker.db"):
        """Initialize evolution tracker"""
        self.db_path = db_path
        self.connection = None
        self.trend_cache = {}
        self.evolution_window = timedelta(hours=24)
        self.min_data_points = 3
        self._setup_database()
        logger.info("Evolution Tracker initialized")
    
    def _setup_database(self):
        """Setup database for evolution storage"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            
            cursor = self.connection.cursor()
            
            # Create evolution_events table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS evolution_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    entity_id TEXT NOT NULL,
                    entity_type TEXT NOT NULL,
                    change_type TEXT NOT NULL,
                    old_value TEXT,
                    new_value TEXT,
                    magnitude REAL NOT NULL,
                    metadata TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create trends table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS trends (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trend_id TEXT UNIQUE NOT NULL,
                    entity_id TEXT NOT NULL,
                    trend_type TEXT NOT NULL,
                    direction TEXT NOT NULL,
                    strength REAL NOT NULL,
                    start_time TEXT NOT NULL,
                    end_time TEXT NOT NULL,
                    data_points INTEGER NOT NULL,
                    confidence REAL NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create evolution_metrics table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS evolution_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    entity_id TEXT NOT NULL,
                    metric_name TEXT NOT NULL,
                    metric_value REAL NOT NULL,
                    timestamp TEXT NOT NULL,
                    metadata TEXT,
                    INDEX(entity_id, metric_name, timestamp)
                )
            """)
            
            # Create indexes for performance
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_events_entity_time 
                ON evolution_events(entity_id, timestamp)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_trends_entity 
                ON trends(entity_id, trend_type)
            """)
            
            self.connection.commit()
            logger.info("Evolution tracking database initialized")
            
        except Exception as e:
            logger.error(f"Database setup failed: {e}")
            raise
    
    def track_change(self, entity_id: str, entity_type: str, change_type: str,
                    old_value: Any, new_value: Any, metadata: Dict = None) -> EvolutionEvent:
        """Track a change event"""
        try:
            # Calculate change magnitude
            magnitude = self._calculate_magnitude(old_value, new_value, change_type)
            
            # Create evolution event
            event = EvolutionEvent(
                timestamp=datetime.now(),
                entity_id=entity_id,
                entity_type=entity_type,
                change_type=change_type,
                old_value=old_value,
                new_value=new_value,
                magnitude=magnitude,
                metadata=metadata or {}
            )
            
            # Store in database
            self._store_event(event)
            
            # Update trends
            self._update_trends(entity_id, entity_type, change_type, magnitude, event.timestamp)
            
            logger.info(f"Tracked change for {entity_id}: {change_type} (magnitude: {magnitude:.3f})")
            return event
            
        except Exception as e:
            logger.error(f"Change tracking failed: {e}")
            raise
    
    def _calculate_magnitude(self, old_value: Any, new_value: Any, change_type: str) -> float:
        """Calculate the magnitude of change"""
        try:
            if old_value is None or new_value is None:
                return 1.0
            
            # Numeric values
            if isinstance(old_value, (int, float)) and isinstance(new_value, (int, float)):
                if old_value == 0:
                    return abs(new_value)
                return abs((new_value - old_value) / old_value)
            
            # String values
            if isinstance(old_value, str) and isinstance(new_value, str):
                if old_value == new_value:
                    return 0.0
                # Simple string distance measure
                max_len = max(len(old_value), len(new_value))
                if max_len == 0:
                    return 0.0
                
                # Calculate Levenshtein-like distance
                changes = sum(c1 != c2 for c1, c2 in zip(old_value, new_value))
                changes += abs(len(old_value) - len(new_value))
                return changes / max_len
            
            # List/dict values
            if isinstance(old_value, (list, dict)) and isinstance(new_value, (list, dict)):
                old_str = json.dumps(old_value, sort_keys=True)
                new_str = json.dumps(new_value, sort_keys=True)
                return self._calculate_magnitude(old_str, new_str, change_type)
            
            # Boolean values
            if isinstance(old_value, bool) and isinstance(new_value, bool):
                return 1.0 if old_value != new_value else 0.0
            
            # Default for different types
            return 1.0 if old_value != new_value else 0.0
            
        except Exception as e:
            logger.warning(f"Magnitude calculation failed: {e}")
            return 0.5  # Default moderate magnitude
    
    def _store_event(self, event: EvolutionEvent):
        """Store evolution event in database"""
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO evolution_events 
                (timestamp, entity_id, entity_type, change_type, old_value, new_value, magnitude, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                event.timestamp.isoformat(),
                event.entity_id,
                event.entity_type,
                event.change_type,
                json.dumps(event.old_value) if event.old_value is not None else None,
                json.dumps(event.new_value) if event.new_value is not None else None,
                event.magnitude,
                json.dumps(event.metadata)
            ))
            
            self.connection.commit()
            
        except Exception as e:
            logger.error(f"Event storage failed: {e}")
            raise
    
    def _update_trends(self, entity_id: str, entity_type: str, change_type: str, 
                      magnitude: float, timestamp: datetime):
        """Update trend analysis for entity"""
        try:
            # Get recent events for trend analysis
            recent_events = self._get_recent_events(entity_id, change_type, self.evolution_window)
            
            if len(recent_events) >= self.min_data_points:
                trend = self._detect_trend(entity_id, change_type, recent_events)
                if trend:
                    self._store_trend(trend)
                    
        except Exception as e:
            logger.warning(f"Trend update failed: {e}")
    
    def _get_recent_events(self, entity_id: str, change_type: str, 
                          window: timedelta) -> List[Dict]:
        """Get recent events for an entity"""
        try:
            cursor = self.connection.cursor()
            cutoff_time = (datetime.now() - window).isoformat()
            
            cursor.execute("""
                SELECT * FROM evolution_events 
                WHERE entity_id = ? AND change_type = ? AND timestamp >= ?
                ORDER BY timestamp ASC
            """, (entity_id, change_type, cutoff_time))
            
            return [dict(row) for row in cursor.fetchall()]
            
        except Exception as e:
            logger.error(f"Recent events retrieval failed: {e}")
            return []
    
    def _detect_trend(self, entity_id: str, change_type: str, events: List[Dict]) -> Optional[Trend]:
        """Detect trend from events"""
        try:
            if len(events) < self.min_data_points:
                return None
            
            # Extract magnitudes and timestamps
            magnitudes = [event['magnitude'] for event in events]
            timestamps = [datetime.fromisoformat(event['timestamp']) for event in events]
            
            # Calculate trend metrics
            direction = self._calculate_direction(magnitudes)
            strength = self._calculate_strength(magnitudes, timestamps)
            confidence = self._calculate_confidence(magnitudes, len(events))
            
            # Determine trend type
            trend_type = self._classify_trend_type(magnitudes, direction)
            
            trend_id = f"{entity_id}_{change_type}_{timestamps[0].strftime('%Y%m%d_%H%M%S')}"
            
            return Trend(
                trend_id=trend_id,
                entity_id=entity_id,
                trend_type=trend_type,
                direction=direction,
                strength=strength,
                start_time=timestamps[0],
                end_time=timestamps[-1],
                data_points=len(events),
                confidence=confidence
            )
            
        except Exception as e:
            logger.error(f"Trend detection failed: {e}")
            return None
    
    def _calculate_direction(self, magnitudes: List[float]) -> str:
        """Calculate trend direction"""
        if len(magnitudes) < 2:
            return "stable"
        
        # Linear regression slope
        n = len(magnitudes)
        x = list(range(n))
        
        sum_x = sum(x)
        sum_y = sum(magnitudes)
        sum_xy = sum(xi * yi for xi, yi in zip(x, magnitudes))
        sum_x2 = sum(xi * xi for xi in x)
        
        if n * sum_x2 - sum_x * sum_x == 0:
            return "stable"
        
        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
        
        if abs(slope) < 0.01:
            return "stable"
        elif slope > 0:
            return "increasing"
        else:
            return "decreasing"
    
    def _calculate_strength(self, magnitudes: List[float], timestamps: List[datetime]) -> float:
        """Calculate trend strength"""
        if len(magnitudes) < 2:
            return 0.0
        
        # Calculate rate of change
        time_span = (timestamps[-1] - timestamps[0]).total_seconds()
        if time_span == 0:
            return 0.0
        
        magnitude_change = abs(magnitudes[-1] - magnitudes[0])
        rate = magnitude_change / time_span
        
        # Normalize to 0-1 scale
        return min(rate * 3600, 1.0)  # Per hour rate, capped at 1.0
    
    def _calculate_confidence(self, magnitudes: List[float], data_points: int) -> float:
        """Calculate trend confidence"""
        if len(magnitudes) < 2:
            return 0.0
        
        # Factor in data points
        point_confidence = min(data_points / 10.0, 1.0)
        
        # Factor in variance (lower variance = higher confidence)
        variance = statistics.variance(magnitudes) if len(magnitudes) > 1 else 0
        variance_confidence = 1.0 / (1.0 + variance)
        
        return (point_confidence + variance_confidence) / 2.0
    
    def _classify_trend_type(self, magnitudes: List[float], direction: str) -> str:
        """Classify the type of trend"""
        if len(magnitudes) < 2:
            return "unknown"
        
        variance = statistics.variance(magnitudes) if len(magnitudes) > 1 else 0
        mean_magnitude = statistics.mean(magnitudes)
        
        # High variance indicates volatility
        if variance > mean_magnitude:
            return "volatile"
        
        # Check for patterns
        if direction == "stable":
            return "steady"
        elif direction in ["increasing", "decreasing"]:
            return "linear"
        
        return "irregular"
    
    def _store_trend(self, trend: Trend):
        """Store trend in database"""
        try:
            cursor = self.connection.cursor()
            
            # Update existing trend or insert new
            cursor.execute("""
                INSERT OR REPLACE INTO trends 
                (trend_id, entity_id, trend_type, direction, strength, start_time, end_time, data_points, confidence)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                trend.trend_id,
                trend.entity_id,
                trend.trend_type,
                trend.direction,
                trend.strength,
                trend.start_time.isoformat(),
                trend.end_time.isoformat(),
                trend.data_points,
                trend.confidence
            ))
            
            self.connection.commit()
            
        except Exception as e:
            logger.error(f"Trend storage failed: {e}")
    
    def get_evolution_history(self, entity_id: str, days: int = 7) -> List[Dict]:
        """Get evolution history for an entity"""
        try:
            cursor = self.connection.cursor()
            cutoff_time = (datetime.now() - timedelta(days=days)).isoformat()
            
            cursor.execute("""
                SELECT * FROM evolution_events 
                WHERE entity_id = ? AND timestamp >= ?
                ORDER BY timestamp ASC
            """, (entity_id, cutoff_time))
            
            events = []
            for row in cursor.fetchall():
                event = dict(row)
                event['metadata'] = json.loads(event['metadata']) if event['metadata'] else {}
                if event['old_value']:
                    event['old_value'] = json.loads(event['old_value'])
                if event['new_value']:
                    event['new_value'] = json.loads(event['new_value'])
                events.append(event)
            
            return events
            
        except Exception as e:
            logger.error(f"Evolution history retrieval failed: {e}")
            return []
    
    def get_trends(self, entity_id: str = None, trend_type: str = None) -> List[Dict]:
        """Get detected trends"""
        try:
            cursor = self.connection.cursor()
            
            query = "SELECT * FROM trends WHERE 1=1"
            params = []
            
            if entity_id:
                query += " AND entity_id = ?"
                params.append(entity_id)
            
            if trend_type:
                query += " AND trend_type = ?"
                params.append(trend_type)
            
            query += " ORDER BY confidence DESC, strength DESC"
            
            cursor.execute(query, params)
            
            trends = []
            for row in cursor.fetchall():
                trend = dict(row)
                trend['start_time'] = datetime.fromisoformat(trend['start_time'])
                trend['end_time'] = datetime.fromisoformat(trend['end_time'])
                trends.append(trend)
            
            return trends
            
        except Exception as e:
            logger.error(f"Trends retrieval failed: {e}")
            return []
    
    def predict_future_state(self, entity_id: str, horizon_hours: int = 24) -> Dict[str, Any]:
        """Predict future state based on trends"""
        try:
            trends = self.get_trends(entity_id=entity_id)
            
            if not trends:
                return {"prediction": "insufficient_data", "confidence": 0.0}
            
            # Get the most confident trend
            primary_trend = max(trends, key=lambda t: t['confidence'])
            
            prediction = {
                "entity_id": entity_id,
                "prediction_time": (datetime.now() + timedelta(hours=horizon_hours)).isoformat(),
                "primary_trend": {
                    "direction": primary_trend['direction'],
                    "strength": primary_trend['strength'],
                    "confidence": primary_trend['confidence']
                },
                "predicted_change": self._extrapolate_change(primary_trend, horizon_hours),
                "risk_factors": self._identify_risk_factors(trends),
                "reliability": self._calculate_prediction_reliability(trends)
            }
            
            return prediction
            
        except Exception as e:
            logger.error(f"Future state prediction failed: {e}")
            return {"prediction": "error", "error": str(e)}
    
    def _extrapolate_change(self, trend: Dict, horizon_hours: int) -> Dict[str, Any]:
        """Extrapolate change based on trend"""
        direction = trend['direction']
        strength = trend['strength']
        
        if direction == "stable":
            return {"type": "minimal", "magnitude": 0.1}
        elif direction == "increasing":
            return {"type": "growth", "magnitude": strength * horizon_hours / 24}
        elif direction == "decreasing":
            return {"type": "decline", "magnitude": strength * horizon_hours / 24}
        else:
            return {"type": "volatile", "magnitude": strength * 0.5}
    
    def _identify_risk_factors(self, trends: List[Dict]) -> List[str]:
        """Identify risk factors from trends"""
        risks = []
        
        for trend in trends:
            if trend['direction'] == "decreasing" and trend['strength'] > 0.7:
                risks.append("rapid_decline")
            elif trend['trend_type'] == "volatile" and trend['strength'] > 0.8:
                risks.append("high_volatility")
            elif trend['confidence'] < 0.3:
                risks.append("low_confidence_prediction")
        
        return risks
    
    def _calculate_prediction_reliability(self, trends: List[Dict]) -> float:
        """Calculate prediction reliability"""
        if not trends:
            return 0.0
        
        avg_confidence = sum(t['confidence'] for t in trends) / len(trends)
        data_factor = min(len(trends) / 5.0, 1.0)
        
        return (avg_confidence + data_factor) / 2.0
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get evolution tracking statistics"""
        try:
            cursor = self.connection.cursor()
            
            # Total events
            cursor.execute("SELECT COUNT(*) FROM evolution_events")
            total_events = cursor.fetchone()[0]
            
            # Events by type
            cursor.execute("""
                SELECT entity_type, COUNT(*) as count 
                FROM evolution_events 
                GROUP BY entity_type
            """)
            events_by_type = {row[0]: row[1] for row in cursor.fetchall()}
            
            # Total trends
            cursor.execute("SELECT COUNT(*) FROM trends")
            total_trends = cursor.fetchone()[0]
            
            # High confidence trends
            cursor.execute("SELECT COUNT(*) FROM trends WHERE confidence >= 0.7")
            high_confidence_trends = cursor.fetchone()[0]
            
            # Recent activity (last 24 hours)
            cutoff_time = (datetime.now() - timedelta(hours=24)).isoformat()
            cursor.execute("SELECT COUNT(*) FROM evolution_events WHERE timestamp >= ?", (cutoff_time,))
            recent_events = cursor.fetchone()[0]
            
            return {
                "total_events": total_events,
                "total_trends": total_trends,
                "high_confidence_trends": high_confidence_trends,
                "recent_activity": recent_events,
                "events_by_type": events_by_type,
                "confidence_rate": high_confidence_trends / total_trends if total_trends > 0 else 0,
                "activity_rate": recent_events / 24 if recent_events > 0 else 0  # Events per hour
            }
            
        except Exception as e:
            logger.error(f"Statistics retrieval failed: {e}")
            return {}
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()


def generate_test_data() -> Dict[str, Any]:
    """Generate test data for evolution tracking"""
    return {
        "sample_changes": [
            {
                "entity_id": "user_123",
                "entity_type": "user",
                "change_type": "activity_level",
                "old_value": 5,
                "new_value": 8
            },
            {
                "entity_id": "system_performance",
                "entity_type": "system",
                "change_type": "response_time",
                "old_value": 250.5,
                "new_value": 180.2
            },
            {
                "entity_id": "feature_usage",
                "entity_type": "feature",
                "change_type": "adoption_rate",
                "old_value": 0.25,
                "new_value": 0.45
            }
        ]
    }