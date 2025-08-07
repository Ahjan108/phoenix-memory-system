#!/usr/bin/env python3
"""
AI-02 Pattern Recognizer Module
Phoenix Memory System - AI Intelligence Layer
"""

import re
import logging
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from collections import Counter, defaultdict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PatternRecognizer:
    """Pattern recognition for text and behavioral data"""
    
    def __init__(self, config: Dict = None):
        """Initialize pattern recognizer"""
        self.config = config or {}
        self.patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'url': r'https?://[^\s]+',
            'phone': r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            'timestamp': r'\d{4}-\d{2}-\d{2}[T\s]\d{2}:\d{2}:\d{2}'
        }
        self.stats = {'patterns_detected': 0, 'analyses_performed': 0}
        logger.info("Pattern Recognizer initialized successfully")
    
    def detect_text_patterns(self, text: str) -> Dict[str, List[str]]:
        """Detect patterns in text"""
        results = {}
        for pattern_name, pattern in self.patterns.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                results[pattern_name] = matches
                self.stats['patterns_detected'] += len(matches)
        return results
    
    def analyze_behavior_patterns(self, events: List[Dict]) -> Dict[str, Any]:
        """Analyze behavioral patterns in events"""
        if not events:
            return {'status': 'no_data'}
        
        # User activity patterns
        users = [e.get('user', 'unknown') for e in events]
        user_activity = Counter(users)
        
        # Event type patterns
        event_types = [e.get('type', 'unknown') for e in events]
        type_patterns = Counter(event_types)
        
        # Time patterns
        times = []
        for event in events:
            if 'timestamp' in event:
                try:
                    dt = datetime.fromisoformat(event['timestamp'].replace('Z', '+00:00'))
                    times.append(dt.hour)
                except:
                    continue
        
        hour_patterns = Counter(times)
        
        self.stats['analyses_performed'] += 1
        
        return {
            'status': 'success',
            'user_activity': dict(user_activity),
            'event_types': dict(type_patterns),
            'hour_patterns': dict(hour_patterns),
            'total_events': len(events)
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get pattern recognition statistics"""
        return {
            'patterns_detected': self.stats['patterns_detected'],
            'analyses_performed': self.stats['analyses_performed'],
            'available_patterns': list(self.patterns.keys())
        }
    
    def close(self):
        """Cleanup resources"""
        logger.info("Pattern Recognizer closed")


def generate_test_data():
    """Generate test data for pattern recognition"""
    return {
        'text': "Contact john@example.com or visit https://example.com. Call (555) 123-4567.",
        'events': [
            {'type': 'login', 'user': 'alice', 'timestamp': '2024-01-20T09:00:00Z'},
            {'type': 'click', 'user': 'alice', 'timestamp': '2024-01-20T09:01:00Z'},
            {'type': 'login', 'user': 'bob', 'timestamp': '2024-01-20T10:00:00Z'}
        ]
    }