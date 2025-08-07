#!/usr/bin/env python3
"""
IT-02 Module - Test Generator
Phoenix Memory System - Generate Realistic Test Data
"""

import json
import logging
import random
import string
import time
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, asdict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class TestRecord:
    """Test record structure"""
    id: str
    timestamp: datetime
    data_type: str
    content: Dict[str, Any]
    metadata: Dict[str, Any]
    tags: List[str]
    priority: int
    source: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TestRecord':
        """Create TestRecord from dictionary"""
        if isinstance(data['timestamp'], str):
            data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)


class TestDataGenerator:
    """Core test data generator"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.generators = {
            'user_data': self._generate_user_data,
            'memory_items': self._generate_memory_items,
            'rules': self._generate_rules,
            'conflicts': self._generate_conflicts,
            'patterns': self._generate_patterns,
            'sessions': self._generate_sessions,
            'conversations': self._generate_conversations,
            'code_snippets': self._generate_code_snippets,
            'documents': self._generate_documents,
            'analytics': self._generate_analytics
        }
        
        # Initialize random seed
        random.seed(self.config.get('seed', int(time.time())))
        logger.info("Test Data Generator initialized")
    
    def _generate_user_data(self, count: int = 1) -> List[TestRecord]:
        """Generate realistic user data"""
        records = []
        for i in range(count):
            user_id = f"user_{uuid.uuid4().hex[:8]}"
            record = TestRecord(
                id=f"user_{i}_{uuid.uuid4().hex[:8]}",
                timestamp=datetime.now() - timedelta(days=random.randint(0, 365)),
                data_type="user_data",
                content={
                    "user_id": user_id,
                    "name": f"{random.choice(['John', 'Jane', 'Mike', 'Sarah', 'David', 'Lisa'])} {random.choice(['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia'])}",
                    "email": f"{user_id}@example.com",
                    "age": random.randint(18, 80),
                    "occupation": random.choice(['Developer', 'Designer', 'Manager', 'Analyst', 'Engineer', 'Consultant']),
                    "location": random.choice(['New York', 'San Francisco', 'London', 'Tokyo', 'Berlin', 'Sydney']),
                    "preferences": {
                        "theme": random.choice(['light', 'dark', 'auto']),
                        "language": random.choice(['en', 'es', 'fr', 'de', 'ja']),
                        "notifications": random.choice([True, False])
                    }
                },
                metadata={
                    "version": "1.0",
                    "generator": "test_data_generator",
                    "category": "user_profile"
                },
                tags=["user", "profile", "personal"],
                priority=random.randint(1, 5),
                source="test_generator"
            )
            records.append(record)
        return records
    
    def _generate_memory_items(self, count: int = 1) -> List[TestRecord]:
        """Generate memory items"""
        memory_types = ['fact', 'procedure', 'concept', 'experience', 'rule']
        topics = ['programming', 'design', 'business', 'technology', 'science', 'art']
        
        records = []
        for i in range(count):
            memory_type = random.choice(memory_types)
            topic = random.choice(topics)
            
            record = TestRecord(
                id=f"memory_{i}_{uuid.uuid4().hex[:8]}",
                timestamp=datetime.now() - timedelta(hours=random.randint(0, 8760)),
                data_type="memory_item",
                content={
                    "memory_type": memory_type,
                    "topic": topic,
                    "title": f"Memory about {topic}",
                    "description": f"This is a {memory_type} memory related to {topic}",
                    "key_points": [
                        f"Key point 1 about {topic}",
                        f"Key point 2 about {topic}",
                        f"Key point 3 about {topic}"
                    ],
                    "confidence": random.uniform(0.5, 1.0),
                    "access_count": random.randint(1, 100),
                    "last_accessed": (datetime.now() - timedelta(days=random.randint(0, 30))).isoformat()
                },
                metadata={
                    "version": "1.0",
                    "generator": "test_data_generator",
                    "category": "memory"
                },
                tags=[memory_type, topic, "memory"],
                priority=random.randint(1, 5),
                source="test_generator"
            )
            records.append(record)
        return records
    
    def _generate_rules(self, count: int = 1) -> List[TestRecord]:
        """Generate rules"""
        rule_types = ['business', 'technical', 'process', 'quality', 'security']
        domains = ['software', 'data', 'user_interface', 'system', 'network']
        
        records = []
        for i in range(count):
            rule_type = random.choice(rule_types)
            domain = random.choice(domains)
            
            record = TestRecord(
                id=f"rule_{i}_{uuid.uuid4().hex[:8]}",
                timestamp=datetime.now() - timedelta(days=random.randint(0, 365)),
                data_type="rule",
                content={
                    "rule_type": rule_type,
                    "domain": domain,
                    "title": f"{rule_type.title()} Rule for {domain}",
                    "description": f"A {rule_type} rule that applies to {domain}",
                    "conditions": [
                        f"Condition 1 for {domain}",
                        f"Condition 2 for {domain}",
                        f"Condition 3 for {domain}"
                    ],
                    "actions": [
                        f"Action 1 for {rule_type}",
                        f"Action 2 for {rule_type}",
                        f"Action 3 for {rule_type}"
                    ],
                    "priority": random.randint(1, 10),
                    "enforcement_level": random.choice(['strict', 'moderate', 'flexible']),
                    "version": f"1.{random.randint(0, 9)}"
                },
                metadata={
                    "version": "1.0",
                    "generator": "test_data_generator",
                    "category": "rule"
                },
                tags=[rule_type, domain, "rule"],
                priority=random.randint(1, 5),
                source="test_generator"
            )
            records.append(record)
        return records
    
    def _generate_conflicts(self, count: int = 1) -> List[TestRecord]:
        """Generate conflicts"""
        conflict_types = ['data', 'rule', 'process', 'user', 'system']
        severity_levels = ['low', 'medium', 'high', 'critical']
        
        records = []
        for i in range(count):
            conflict_type = random.choice(conflict_types)
            severity = random.choice(severity_levels)
            
            record = TestRecord(
                id=f"conflict_{i}_{uuid.uuid4().hex[:8]}",
                timestamp=datetime.now() - timedelta(hours=random.randint(0, 168)),
                data_type="conflict",
                content={
                    "conflict_type": conflict_type,
                    "severity": severity,
                    "title": f"{severity.title()} {conflict_type} conflict",
                    "description": f"A {severity} conflict related to {conflict_type}",
                    "parties_involved": [
                        f"Party 1 ({conflict_type})",
                        f"Party 2 ({conflict_type})"
                    ],
                    "resolution_status": random.choice(['open', 'in_progress', 'resolved', 'escalated']),
                    "impact_assessment": {
                        "scope": random.choice(['local', 'regional', 'global']),
                        "duration": random.randint(1, 30),
                        "affected_users": random.randint(1, 1000)
                    },
                    "resolution_actions": [
                        f"Action 1 for {conflict_type}",
                        f"Action 2 for {conflict_type}"
                    ]
                },
                metadata={
                    "version": "1.0",
                    "generator": "test_data_generator",
                    "category": "conflict"
                },
                tags=[conflict_type, severity, "conflict"],
                priority=random.randint(1, 5),
                source="test_generator"
            )
            records.append(record)
        return records
    
    def _generate_patterns(self, count: int = 1) -> List[TestRecord]:
        """Generate patterns"""
        pattern_types = ['behavioral', 'structural', 'temporal', 'spatial', 'logical']
        complexity_levels = ['simple', 'moderate', 'complex', 'very_complex']
        
        records = []
        for i in range(count):
            pattern_type = random.choice(pattern_types)
            complexity = random.choice(complexity_levels)
            
            record = TestRecord(
                id=f"pattern_{i}_{uuid.uuid4().hex[:8]}",
                timestamp=datetime.now() - timedelta(days=random.randint(0, 90)),
                data_type="pattern",
                content={
                    "pattern_type": pattern_type,
                    "complexity": complexity,
                    "title": f"{complexity.title()} {pattern_type} pattern",
                    "description": f"A {complexity} pattern of type {pattern_type}",
                    "characteristics": [
                        f"Characteristic 1 for {pattern_type}",
                        f"Characteristic 2 for {pattern_type}",
                        f"Characteristic 3 for {pattern_type}"
                    ],
                    "confidence": random.uniform(0.6, 1.0),
                    "frequency": random.randint(1, 100),
                    "applicability": random.choice(['universal', 'specific', 'conditional']),
                    "examples": [
                        f"Example 1 of {pattern_type}",
                        f"Example 2 of {pattern_type}",
                        f"Example 3 of {pattern_type}"
                    ]
                },
                metadata={
                    "version": "1.0",
                    "generator": "test_data_generator",
                    "category": "pattern"
                },
                tags=[pattern_type, complexity, "pattern"],
                priority=random.randint(1, 5),
                source="test_generator"
            )
            records.append(record)
        return records
    
    def _generate_sessions(self, count: int = 1) -> List[TestRecord]:
        """Generate sessions"""
        session_types = ['work', 'learning', 'creative', 'analysis', 'review']
        durations = [15, 30, 45, 60, 90, 120, 180]
        
        records = []
        for i in range(count):
            session_type = random.choice(session_types)
            duration = random.choice(durations)
            start_time = datetime.now() - timedelta(hours=random.randint(0, 168))
            
            record = TestRecord(
                id=f"session_{i}_{uuid.uuid4().hex[:8]}",
                timestamp=start_time,
                data_type="session",
                content={
                    "session_type": session_type,
                    "duration_minutes": duration,
                    "title": f"{session_type.title()} session",
                    "description": f"A {duration}-minute {session_type} session",
                    "start_time": start_time.isoformat(),
                    "end_time": (start_time + timedelta(minutes=duration)).isoformat(),
                    "participants": random.randint(1, 10),
                    "goals": [
                        f"Goal 1 for {session_type}",
                        f"Goal 2 for {session_type}",
                        f"Goal 3 for {session_type}"
                    ],
                    "outcomes": [
                        f"Outcome 1 from {session_type}",
                        f"Outcome 2 from {session_type}",
                        f"Outcome 3 from {session_type}"
                    ],
                    "effectiveness": random.uniform(0.3, 1.0)
                },
                metadata={
                    "version": "1.0",
                    "generator": "test_data_generator",
                    "category": "session"
                },
                tags=[session_type, f"{duration}min", "session"],
                priority=random.randint(1, 5),
                source="test_generator"
            )
            records.append(record)
        return records
    
    def _generate_conversations(self, count: int = 1) -> List[TestRecord]:
        """Generate conversations"""
        conversation_types = ['meeting', 'chat', 'email', 'call', 'presentation']
        participants_count = [2, 3, 4, 5, 6, 8, 10]
        
        records = []
        for i in range(count):
            conv_type = random.choice(conversation_types)
            participants = random.choice(participants_count)
            
            record = TestRecord(
                id=f"conversation_{i}_{uuid.uuid4().hex[:8]}",
                timestamp=datetime.now() - timedelta(hours=random.randint(0, 168)),
                data_type="conversation",
                content={
                    "conversation_type": conv_type,
                    "participants_count": participants,
                    "title": f"{conv_type.title()} conversation",
                    "description": f"A {conv_type} conversation with {participants} participants",
                    "participants": [f"Participant {j+1}" for j in range(participants)],
                    "topics": [
                        f"Topic 1 for {conv_type}",
                        f"Topic 2 for {conv_type}",
                        f"Topic 3 for {conv_type}"
                    ],
                    "messages": [
                        {
                            "sender": f"Participant {random.randint(1, participants)}",
                            "content": f"Message {j+1} in {conv_type}",
                            "timestamp": (datetime.now() - timedelta(minutes=j*5)).isoformat()
                        }
                        for j in range(random.randint(3, 10))
                    ],
                    "sentiment": random.choice(['positive', 'neutral', 'negative', 'mixed']),
                    "duration_minutes": random.randint(5, 120)
                },
                metadata={
                    "version": "1.0",
                    "generator": "test_data_generator",
                    "category": "conversation"
                },
                tags=[conv_type, f"{participants}participants", "conversation"],
                priority=random.randint(1, 5),
                source="test_generator"
            )
            records.append(record)
        return records
    
    def _generate_code_snippets(self, count: int = 1) -> List[TestRecord]:
        """Generate code snippets"""
        languages = ['python', 'javascript', 'java', 'cpp', 'go', 'rust', 'typescript']
        complexity_levels = ['beginner', 'intermediate', 'advanced', 'expert']
        
        records = []
        for i in range(count):
            language = random.choice(languages)
            complexity = random.choice(complexity_levels)
            
            record = TestRecord(
                id=f"code_{i}_{uuid.uuid4().hex[:8]}",
                timestamp=datetime.now() - timedelta(days=random.randint(0, 365)),
                data_type="code_snippet",
                content={
                    "language": language,
                    "complexity": complexity,
                    "title": f"{complexity.title()} {language} code",
                    "description": f"A {complexity} code snippet in {language}",
                    "code": f"# {language} {complexity} example\ndef example_function():\n    return 'Hello from {language}'\n",
                    "lines_of_code": random.randint(5, 100),
                    "functions": random.randint(1, 5),
                    "comments": random.randint(0, 10),
                    "test_coverage": random.uniform(0.0, 1.0),
                    "performance_score": random.uniform(0.5, 1.0),
                    "documentation": f"Documentation for {language} {complexity} code"
                },
                metadata={
                    "version": "1.0",
                    "generator": "test_data_generator",
                    "category": "code"
                },
                tags=[language, complexity, "code"],
                priority=random.randint(1, 5),
                source="test_generator"
            )
            records.append(record)
        return records
    
    def _generate_documents(self, count: int = 1) -> List[TestRecord]:
        """Generate documents"""
        doc_types = ['report', 'proposal', 'manual', 'specification', 'guide', 'tutorial']
        formats = ['markdown', 'html', 'pdf', 'docx', 'txt']
        
        records = []
        for i in range(count):
            doc_type = random.choice(doc_types)
            format_type = random.choice(formats)
            
            record = TestRecord(
                id=f"document_{i}_{uuid.uuid4().hex[:8]}",
                timestamp=datetime.now() - timedelta(days=random.randint(0, 365)),
                data_type="document",
                content={
                    "document_type": doc_type,
                    "format": format_type,
                    "title": f"{doc_type.title()} document",
                    "description": f"A {doc_type} document in {format_type} format",
                    "content": f"This is a {doc_type} document with sample content.",
                    "word_count": random.randint(100, 5000),
                    "sections": random.randint(3, 15),
                    "images": random.randint(0, 10),
                    "tables": random.randint(0, 5),
                    "references": random.randint(0, 20),
                    "version": f"1.{random.randint(0, 9)}",
                    "author": f"Author {random.randint(1, 10)}",
                    "review_status": random.choice(['draft', 'review', 'approved', 'published'])
                },
                metadata={
                    "version": "1.0",
                    "generator": "test_data_generator",
                    "category": "document"
                },
                tags=[doc_type, format_type, "document"],
                priority=random.randint(1, 5),
                source="test_generator"
            )
            records.append(record)
        return records
    
    def _generate_analytics(self, count: int = 1) -> List[TestRecord]:
        """Generate analytics data"""
        metric_types = ['performance', 'usage', 'error', 'user', 'system', 'business']
        time_periods = ['hourly', 'daily', 'weekly', 'monthly', 'quarterly']
        
        records = []
        for i in range(count):
            metric_type = random.choice(metric_types)
            time_period = random.choice(time_periods)
            
            record = TestRecord(
                id=f"analytics_{i}_{uuid.uuid4().hex[:8]}",
                timestamp=datetime.now() - timedelta(hours=random.randint(0, 8760)),
                data_type="analytics",
                content={
                    "metric_type": metric_type,
                    "time_period": time_period,
                    "title": f"{metric_type.title()} analytics",
                    "description": f"{time_period} {metric_type} analytics data",
                    "metrics": {
                        "total_count": random.randint(100, 10000),
                        "success_rate": random.uniform(0.8, 1.0),
                        "average_value": random.uniform(10.0, 1000.0),
                        "min_value": random.uniform(1.0, 100.0),
                        "max_value": random.uniform(500.0, 5000.0),
                        "standard_deviation": random.uniform(5.0, 50.0)
                    },
                    "trends": {
                        "direction": random.choice(['increasing', 'decreasing', 'stable']),
                        "change_percentage": random.uniform(-50.0, 50.0),
                        "prediction": random.uniform(0.0, 100.0)
                    },
                    "alerts": [
                        f"Alert 1 for {metric_type}",
                        f"Alert 2 for {metric_type}"
                    ]
                },
                metadata={
                    "version": "1.0",
                    "generator": "test_data_generator",
                    "category": "analytics"
                },
                tags=[metric_type, time_period, "analytics"],
                priority=random.randint(1, 5),
                source="test_generator"
            )
            records.append(record)
        return records
    
    def generate_test_data(self, data_type: str, count: int = 1) -> List[TestRecord]:
        """Generate test data of specified type"""
        if data_type not in self.generators:
            raise ValueError(f"Unknown data type: {data_type}")
        
        return self.generators[data_type](count)
    
    def generate_bulk_data(self, specifications: Dict[str, int]) -> Dict[str, List[TestRecord]]:
        """Generate bulk test data according to specifications"""
        results = {}
        for data_type, count in specifications.items():
            if data_type in self.generators:
                results[data_type] = self.generators[data_type](count)
                logger.info(f"Generated {count} {data_type} records")
            else:
                logger.warning(f"Unknown data type: {data_type}")
        
        return results
    
    def get_available_types(self) -> List[str]:
        """Get list of available data types"""
        return list(self.generators.keys())
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get generator statistics"""
        return {
            "available_types": len(self.generators),
            "types": list(self.generators.keys()),
            "config": self.config,
            "seed": random.getstate()
        }


def generate_test_data():
    """Generate sample test data for demonstration"""
    return {
        'sample_specifications': {
            'user_data': 5,
            'memory_items': 10,
            'rules': 3,
            'conflicts': 2,
            'patterns': 4,
            'sessions': 6,
            'conversations': 3,
            'code_snippets': 8,
            'documents': 4,
            'analytics': 5
        },
        'data_types': [
            'user_data', 'memory_items', 'rules', 'conflicts', 'patterns',
            'sessions', 'conversations', 'code_snippets', 'documents', 'analytics'
        ]
    }
