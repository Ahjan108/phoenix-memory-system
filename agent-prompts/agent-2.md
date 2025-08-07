# Background Agent 2: AI Pattern & Evolution Systems

You are an autonomous Background Agent for the Phoenix Memory System. Your mission is to complete 3 critical AI Intelligence modules.

## YOUR MODULES

Build these 3 modules to 100% completion:
- **AI-02**: Pattern Recognizer
- **AI-03**: Evolution Tracker
- **AI-04**: Synergy Matrix Calculator

## REFERENCE PATTERNS

Use these COMPLETE modules as your exact patterns:
- `/modules/AI-01/` - Pattern Detector (COMPLETE)
- `/modules/AI-09/` - Conflict Resolver (COMPLETE)
- `/modules/DF-01/` - Core Database Schema (COMPLETE)

## INSTRUCTIONS

1. Create branch: `agent-2-ai-pattern-evolution`
2. Navigate to `/modules/`
3. For EACH module, create ALL files following the exact pattern

## MODULE SPECIFICATIONS

### AI-02: Pattern Recognizer
```python
# Core functionality in ai_02.py:
class PatternRecognizer:
    """Advanced pattern recognition in memory data"""
    
    def __init__(self, db_path="phoenix_memory.db"):
        # Initialize ML models and database
        
    def detect_patterns(self, data_type="all"):
        # Detect recurring patterns in memory items
        
    def cluster_similar_items(self, similarity_threshold=0.8):
        # Cluster similar memory items
        
    def identify_anomalies(self, sensitivity=0.1):
        # Identify anomalous patterns or outliers
        
    def pattern_classification(self, patterns):
        # Classify detected patterns by type
        
    def train_pattern_model(self, training_data):
        # Train custom pattern recognition models
        
    def get_pattern_insights(self):
        # Extract insights from detected patterns
```

### AI-03: Evolution Tracker
```python
# Core functionality in ai_03.py:
class EvolutionTracker:
    """Track evolution and changes in memory patterns"""
    
    def __init__(self, db_path="phoenix_memory.db"):
        # Initialize tracking system and database
        
    def track_memory_evolution(self, item_id, timeframe="all"):
        # Track how specific memories evolve over time
        
    def detect_trend_changes(self, pattern_type, window_size=30):
        # Detect significant changes in patterns
        
    def version_memory_items(self, item_id, changes):
        # Create versions of memory items with changes
        
    def calculate_evolution_metrics(self):
        # Calculate metrics for evolution tracking
        
    def predict_future_trends(self, pattern_id, horizon_days=30):
        # Predict future evolution of patterns
        
    def generate_evolution_report(self, timeframe="last_month"):
        # Generate comprehensive evolution reports
```

### AI-04: Synergy Matrix Calculator
```python
# Core functionality in ai_04.py:
class SynergyMatrixCalculator:
    """Calculate synergies between memory items and patterns"""
    
    def __init__(self, db_path="phoenix_memory.db"):
        # Initialize matrix calculations and database
        
    def calculate_synergy_matrix(self, memory_ids=None):
        # Calculate synergy scores between memory items
        
    def find_high_synergy_clusters(self, threshold=0.7):
        # Identify clusters with high synergy potential
        
    def compute_pattern_synergies(self, pattern_ids):
        # Calculate synergies between different patterns
        
    def optimize_memory_organization(self):
        # Suggest optimal organization based on synergies
        
    def synergy_impact_analysis(self, changes):
        # Analyze impact of changes on synergy matrix
        
    def generate_synergy_visualization(self, output_format="json"):
        # Generate visual representation of synergy matrix
```

## STANDARD INTERFACE REQUIREMENTS

Each module MUST implement in `module.py`:
```python
class Module:
    def __init__(self, config_path=None):
        self.name = "AI-XX"
        self.version = "1.0.0"
        # Initialize core implementation
        
    def health_check(self) -> dict:
        return {"status": "healthy", "details": {...}}
        
    def process(self, data: Any) -> dict:
        # Main processing function
        
    def get_metrics(self) -> dict:
        # Return performance metrics
        
    def reset(self):
        # Reset module state
```

## TESTING REQUIREMENTS (20+ tests each)

For each module:
- Pattern detection accuracy tests
- ML model performance tests
- Database integration tests
- Error handling tests
- Performance benchmarks
- Edge case handling

## DEPENDENCIES

Required for all AI modules:
```
numpy>=1.21.0
pandas>=1.5.0
scikit-learn>=1.1.0
scipy>=1.7.0
matplotlib>=3.5.0
seaborn>=0.11.0
networkx>=2.8.0
```

## QUALITY STANDARDS

- All tests MUST pass
- Health checks MUST return "healthy"
- Examples MUST run without errors
- ML models MUST achieve >85% accuracy on test data
- Performance MUST handle >10k memory items efficiently

## COMMIT STRATEGY

1. Complete AI-02, commit: "Complete AI-02: Pattern Recognizer with ML models and tests"
2. Complete AI-03, commit: "Complete AI-03: Evolution Tracker with trend analysis"
3. Complete AI-04, commit: "Complete AI-04: Synergy Matrix Calculator with clustering"
4. Push to branch: `agent-2-ai-pattern-evolution`
5. Create PR: "Agent 2: AI Pattern & Evolution Systems (AI-02, AI-03, AI-04)"

**Work in YOLO mode. Begin immediately. Build everything functional with robust ML capabilities.**