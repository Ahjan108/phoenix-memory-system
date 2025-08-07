#!/usr/bin/env python3
"""
AI-01 Conflict Detector Module
Phoenix Memory System - AI Intelligence Layer

Provides NLP-based conflict detection:
- Semantic similarity analysis
- Logical contradiction detection  
- Severity scoring system
- Output conflict pairs with explanations
"""

import json
import logging
import re
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import spacy
import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Download required NLTK data
try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
    nltk.download('averaged_perceptron_tagger', quiet=True)
except:
    pass

@dataclass
class Conflict:
    """Represents a detected conflict between rules"""
    rule1_id: str
    rule2_id: str
    rule1_text: str
    rule2_text: str
    conflict_type: str
    severity: float
    description: str
    evidence: List[str]
    confidence: float
    detected_at: datetime

class ConflictDetector:
    """NLP-based conflict detection system"""
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize conflict detector
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
        # Load spaCy model for advanced NLP
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            logger.warning("spaCy model not available, using basic NLP")
            self.nlp = None
        
        # Conflict detection patterns
        self.contradiction_patterns = [
            r'\b(never|always|impossible|required|forbidden)\b',
            r'\b(should|must|cannot|must not)\b',
            r'\b(only|exclusively|solely)\b',
            r'\b(prohibited|allowed|permitted)\b'
        ]
        
        # Semantic opposites
        self.semantic_opposites = {
            'allow': 'forbid', 'permit': 'prohibit', 'require': 'forbid',
            'must': 'cannot', 'should': 'should not', 'always': 'never',
            'only': 'not only', 'exclusively': 'inclusively'
        }
        
        logger.info("ConflictDetector initialized successfully")
    
    def preprocess_text(self, text: str) -> str:
        """Preprocess text for analysis"""
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep important punctuation
        text = re.sub(r'[^\w\s\.\!\?]', ' ', text)
        
        # Tokenize and lemmatize
        tokens = word_tokenize(text)
        tokens = [self.lemmatizer.lemmatize(token) for token in tokens 
                 if token not in self.stop_words and len(token) > 2]
        
        return ' '.join(tokens)
    
    def extract_entities(self, text: str) -> List[str]:
        """Extract named entities and key concepts"""
        if self.nlp:
            doc = self.nlp(text)
            entities = [ent.text.lower() for ent in doc.ents]
            return entities
        else:
            # Basic entity extraction using patterns
            entities = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
            return [ent.lower() for ent in entities]
    
    def calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts"""
        if not text1 or not text2:
            return 0.0
        
        # Preprocess texts
        processed1 = self.preprocess_text(text1)
        processed2 = self.preprocess_text(text2)
        
        if not processed1 or not processed2:
            return 0.0
        
        try:
            # Create TF-IDF vectors
            vectors = self.vectorizer.fit_transform([processed1, processed2])
            
            # Calculate cosine similarity
            similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
            
            return float(similarity)
        except Exception as e:
            logger.warning(f"Similarity calculation failed: {e}")
            return 0.0
    
    def detect_logical_contradictions(self, rule1: str, rule2: str) -> List[Dict[str, Any]]:
        """Detect logical contradictions between rules"""
        contradictions = []
        
        # Extract entities from both rules
        entities1 = self.extract_entities(rule1)
        entities2 = self.extract_entities(rule2)
        
        # Check for entity overlap
        common_entities = set(entities1) & set(entities2)
        
        if not common_entities:
            return contradictions
        
        # Check for contradiction patterns
        for pattern in self.contradiction_patterns:
            matches1 = re.findall(pattern, rule1.lower())
            matches2 = re.findall(pattern, rule2.lower())
            
            if matches1 and matches2:
                # Check if they're about the same entities
                for entity in common_entities:
                    if entity in rule1.lower() and entity in rule2.lower():
                        contradiction = {
                            'type': 'logical_contradiction',
                            'entity': entity,
                            'rule1_matches': matches1,
                            'rule2_matches': matches2,
                            'severity': 0.8
                        }
                        contradictions.append(contradiction)
        
        return contradictions
    
    def detect_semantic_opposites(self, rule1: str, rule2: str) -> List[Dict[str, Any]]:
        """Detect semantic opposites between rules"""
        opposites = []
        
        # Preprocess rules
        words1 = set(word_tokenize(rule1.lower()))
        words2 = set(word_tokenize(rule2.lower()))
        
        for word1 in words1:
            if word1 in self.semantic_opposites:
                opposite = self.semantic_opposites[word1]
                if opposite in words2:
                    # Check if they're about the same context
                    entities1 = self.extract_entities(rule1)
                    entities2 = self.extract_entities(rule2)
                    common_entities = set(entities1) & set(entities2)
                    
                    if common_entities:
                        opposite_detected = {
                            'type': 'semantic_opposite',
                            'word1': word1,
                            'word2': opposite,
                            'entities': list(common_entities),
                            'severity': 0.9
                        }
                        opposites.append(opposite_detected)
        
        return opposites
    
    def calculate_conflict_severity(self, rule1: str, rule2: str, 
                                  contradictions: List[Dict], opposites: List[Dict]) -> float:
        """Calculate overall conflict severity score"""
        base_severity = 0.0
        
        # Add severity from contradictions
        for contradiction in contradictions:
            base_severity += contradiction.get('severity', 0.0)
        
        # Add severity from opposites
        for opposite in opposites:
            base_severity += opposite.get('severity', 0.0)
        
        # Normalize by number of conflicts
        total_conflicts = len(contradictions) + len(opposites)
        if total_conflicts > 0:
            base_severity /= total_conflicts
        
        # Boost severity if rules are semantically similar
        similarity = self.calculate_semantic_similarity(rule1, rule2)
        if similarity > 0.7:
            base_severity *= 1.5
        
        return min(base_severity, 1.0)
    
    def detect_conflicts(self, rules: List[Dict[str, Any]]) -> List[Conflict]:
        """Detect conflicts between a list of rules"""
        conflicts = []
        
        for i, rule1 in enumerate(rules):
            for j, rule2 in enumerate(rules[i+1:], i+1):
                rule1_text = rule1.get('text', '')
                rule2_text = rule2.get('text', '')
                rule1_id = rule1.get('id', f'rule_{i}')
                rule2_id = rule2.get('id', f'rule_{j}')
                
                # Skip if rules are identical
                if rule1_text.strip() == rule2_text.strip():
                    continue
                
                # Detect contradictions
                contradictions = self.detect_logical_contradictions(rule1_text, rule2_text)
                
                # Detect semantic opposites
                opposites = self.detect_semantic_opposites(rule1_text, rule2_text)
                
                # Calculate overall severity
                severity = self.calculate_conflict_severity(rule1_text, rule2_text, 
                                                          contradictions, opposites)
                
                # Only report conflicts above threshold
                if severity > 0.3:
                    # Determine conflict type
                    conflict_type = "mixed"
                    if contradictions and not opposites:
                        conflict_type = "logical_contradiction"
                    elif opposites and not contradictions:
                        conflict_type = "semantic_opposite"
                    
                    # Generate description
                    description = self._generate_conflict_description(
                        contradictions, opposites, rule1_text, rule2_text
                    )
                    
                    # Collect evidence
                    evidence = []
                    for contradiction in contradictions:
                        evidence.append(f"Logical contradiction: {contradiction.get('entity', 'unknown')}")
                    for opposite in opposites:
                        evidence.append(f"Semantic opposite: {opposite.get('word1')} vs {opposite.get('word2')}")
                    
                    conflict = Conflict(
                        rule1_id=rule1_id,
                        rule2_id=rule2_id,
                        rule1_text=rule1_text,
                        rule2_text=rule2_text,
                        conflict_type=conflict_type,
                        severity=severity,
                        description=description,
                        evidence=evidence,
                        confidence=min(severity + 0.2, 1.0),
                        detected_at=datetime.now()
                    )
                    
                    conflicts.append(conflict)
        
        return conflicts
    
    def _generate_conflict_description(self, contradictions: List[Dict], 
                                    opposites: List[Dict], rule1: str, rule2: str) -> str:
        """Generate human-readable conflict description"""
        description_parts = []
        
        if contradictions:
            entities = set()
            for contradiction in contradictions:
                entities.add(contradiction.get('entity', 'unknown'))
            description_parts.append(f"Logical contradictions detected for entities: {', '.join(entities)}")
        
        if opposites:
            opposite_pairs = []
            for opposite in opposites:
                pair = f"{opposite.get('word1')} vs {opposite.get('word2')}"
                opposite_pairs.append(pair)
            description_parts.append(f"Semantic opposites detected: {', '.join(opposite_pairs)}")
        
        if description_parts:
            return "; ".join(description_parts)
        else:
            return "General conflict detected between rules"
    
    def analyze_rule_set(self, rules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze a set of rules for conflicts"""
        conflicts = self.detect_conflicts(rules)
        
        # Calculate statistics
        total_rules = len(rules)
        total_conflicts = len(conflicts)
        avg_severity = np.mean([c.severity for c in conflicts]) if conflicts else 0.0
        
        # Group conflicts by type
        conflict_types = {}
        for conflict in conflicts:
            conflict_type = conflict.conflict_type
            if conflict_type not in conflict_types:
                conflict_types[conflict_type] = []
            conflict_types[conflict_type].append(conflict)
        
        return {
            'total_rules': total_rules,
            'total_conflicts': total_conflicts,
            'conflict_rate': total_conflicts / max(total_rules, 1),
            'average_severity': avg_severity,
            'conflicts_by_type': {k: len(v) for k, v in conflict_types.items()},
            'conflicts': [self._conflict_to_dict(c) for c in conflicts]
        }
    
    def _conflict_to_dict(self, conflict: Conflict) -> Dict[str, Any]:
        """Convert Conflict object to dictionary"""
        return {
            'rule1_id': conflict.rule1_id,
            'rule2_id': conflict.rule2_id,
            'rule1_text': conflict.rule1_text,
            'rule2_text': conflict.rule2_text,
            'conflict_type': conflict.conflict_type,
            'severity': conflict.severity,
            'description': conflict.description,
            'evidence': conflict.evidence,
            'confidence': conflict.confidence,
            'detected_at': conflict.detected_at.isoformat()
        }
    
    def get_health_status(self) -> Dict[str, Any]:
        """Return health status of the detector"""
        try:
            # Test basic functionality
            test_rules = [
                {'id': 'test1', 'text': 'Users must always login'},
                {'id': 'test2', 'text': 'Users cannot login'}
            ]
            
            conflicts = self.detect_conflicts(test_rules)
            
            return {
                'status': 'healthy',
                'nlp_model_loaded': self.nlp is not None,
                'test_conflicts_detected': len(conflicts) > 0,
                'vectorizer_ready': hasattr(self.vectorizer, 'vocabulary_'),
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }

def generate_test_rules(num_rules: int = 100) -> List[Dict[str, Any]]:
    """Generate test rules for validation"""
    test_rules = [
        # Conflicting rules
        {'id': 'rule_1', 'text': 'Users must always login before accessing the system'},
        {'id': 'rule_2', 'text': 'Users cannot login during maintenance hours'},
        {'id': 'rule_3', 'text': 'All data must be encrypted'},
        {'id': 'rule_4', 'text': 'Data should not be encrypted for performance reasons'},
        {'id': 'rule_5', 'text': 'Only administrators can delete files'},
        {'id': 'rule_6', 'text': 'Regular users can delete their own files'},
        {'id': 'rule_7', 'text': 'System backups are required daily'},
        {'id': 'rule_8', 'text': 'Backups are forbidden on weekends'},
        
        # Non-conflicting rules
        {'id': 'rule_9', 'text': 'Passwords must be at least 8 characters'},
        {'id': 'rule_10', 'text': 'Users should change passwords monthly'},
        {'id': 'rule_11', 'text': 'System logs must be maintained'},
        {'id': 'rule_12', 'text': 'Error messages should be user-friendly'},
    ]
    
    # Add more rules if needed
    for i in range(len(test_rules), num_rules):
        test_rules.append({
            'id': f'rule_{i+1}',
            'text': f'Test rule {i+1} for validation purposes'
        })
    
    return test_rules 