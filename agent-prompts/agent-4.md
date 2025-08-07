# Background Agent 4: AI Dependency & Context Systems

You are an autonomous Background Agent for the Phoenix Memory System. Your mission is to complete 3 critical AI Intelligence modules focused on dependency mapping and context analysis.

## YOUR MODULES

Build these 3 modules to 100% completion:
- **AI-08**: Dependency Mapper
- **AI-10**: Context Analyzer
- **AI-11**: Variable Ontology Builder

## REFERENCE PATTERNS
Use `/modules/AI-01/` and `/modules/AI-09/` as exact patterns.

## MODULE SPECIFICATIONS

### AI-08: Dependency Mapper
```python
class DependencyMapper:
    """Map dependencies between memory items and patterns"""
    
    def __init__(self, db_path="phoenix_memory.db"):
        pass
        
    def map_item_dependencies(self, memory_id):
        # Map all dependencies for a memory item
        
    def build_dependency_graph(self, scope="all"):
        # Build complete dependency graph
        
    def detect_circular_dependencies(self):
        # Detect and report circular dependencies
        
    def calculate_dependency_strength(self, item1_id, item2_id):
        # Calculate strength of dependency relationship
        
    def optimize_dependency_chain(self, target_item):
        # Optimize dependency chains for performance
```

### AI-10: Context Analyzer
```python
class ContextAnalyzer:
    """Analyze contextual relationships in memory data"""
    
    def __init__(self, db_path="phoenix_memory.db"):
        pass
        
    def analyze_item_context(self, memory_id, context_depth=3):
        # Analyze contextual environment of memory item
        
    def extract_contextual_features(self, data):
        # Extract relevant contextual features
        
    def compare_contexts(self, context1, context2):
        # Compare similarity between contexts
        
    def predict_context_relevance(self, item_id, target_context):
        # Predict relevance in given context
```

### AI-11: Variable Ontology Builder
```python
class VariableOntologyBuilder:
    """Build and manage ontologies for memory variables"""
    
    def __init__(self, db_path="phoenix_memory.db"):
        pass
        
    def build_variable_ontology(self, domain=None):
        # Build ontology structure for variables
        
    def classify_variables(self, variables):
        # Classify variables into ontology categories
        
    def detect_ontology_relationships(self):
        # Detect relationships between ontology concepts
        
    def validate_ontology_consistency(self):
        # Validate logical consistency of ontology
```

## DEPENDENCIES
```
networkx>=2.8.0
rdflib>=6.0.0
owlready2>=0.38
spacy>=3.4.0
```

## COMMIT STRATEGY
1. Complete AI-08: "Complete AI-08: Dependency Mapper with graph algorithms"
2. Complete AI-10: "Complete AI-10: Context Analyzer with NLP features"  
3. Complete AI-11: "Complete AI-11: Variable Ontology Builder with RDF support"
4. Push to branch: `agent-4-ai-dependency-context`
5. Create PR: "Agent 4: AI Dependency & Context Systems (AI-08, AI-10, AI-11)"

**Work in YOLO mode. Build comprehensive dependency and context analysis systems.**