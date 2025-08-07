#!/usr/bin/env python3
"""Integration example for AI-02 Pattern Recognizer with Phoenix Memory System"""

import sys
import os
import tempfile
import sqlite3
import json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_02 import PatternRecognizer


def simulate_phoenix_data():
    """Simulate data from other Phoenix Memory System modules"""
    
    # Simulate DF-01 database with memory items
    temp_db = tempfile.mktemp(suffix='_phoenix.db')
    conn = sqlite3.connect(temp_db)
    cursor = conn.cursor()
    
    # Create Phoenix memory schema
    cursor.execute('''
        CREATE TABLE memory_items (
            id INTEGER PRIMARY KEY,
            content TEXT,
            timestamp TEXT,
            session_id TEXT,
            metadata TEXT,
            source_module TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE sessions (
            id INTEGER PRIMARY KEY,
            session_id TEXT UNIQUE,
            start_time TEXT,
            end_time TEXT,
            quality_score REAL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE user_actions (
            id INTEGER PRIMARY KEY,
            session_id TEXT,
            action_type TEXT,
            action_data TEXT,
            timestamp TEXT
        )
    ''')
    
    # Insert simulated data
    sessions_data = [
        ('session_001', '2023-01-01T10:00:00Z', '2023-01-01T12:00:00Z', 0.85),
        ('session_002', '2023-01-01T14:00:00Z', '2023-01-01T16:00:00Z', 0.92),
        ('session_003', '2023-01-01T16:30:00Z', '2023-01-01T18:00:00Z', 0.78),
    ]
    
    for session in sessions_data:
        cursor.execute('INSERT INTO sessions (session_id, start_time, end_time, quality_score) VALUES (?, ?, ?, ?)', session)
    
    # Simulated user actions from UI-01
    actions_data = [
        ('session_001', 'page_view', 'home_page', '2023-01-01T10:00:00Z'),
        ('session_001', 'search', 'pattern recognition', '2023-01-01T10:05:00Z'),
        ('session_001', 'click', 'result_link', '2023-01-01T10:07:00Z'),
        ('session_001', 'scroll', 'page_content', '2023-01-01T10:10:00Z'),
        ('session_002', 'login', 'user_auth', '2023-01-01T14:00:00Z'),
        ('session_002', 'navigate', 'dashboard', '2023-01-01T14:02:00Z'),
        ('session_002', 'create', 'new_rule', '2023-01-01T14:10:00Z'),
        ('session_002', 'save', 'rule_data', '2023-01-01T14:15:00Z'),
        ('session_003', 'page_view', 'analytics', '2023-01-01T16:30:00Z'),
        ('session_003', 'filter', 'date_range', '2023-01-01T16:35:00Z'),
        ('session_003', 'export', 'report_data', '2023-01-01T16:40:00Z'),
    ]
    
    for action in actions_data:
        cursor.execute('INSERT INTO user_actions (session_id, action_type, action_data, timestamp) VALUES (?, ?, ?, ?)', action)
    
    # Simulated memory items from DF-02 chat imports
    memory_data = [
        ('User discussed pattern recognition techniques', '2023-01-01T10:00:00Z', 'session_001', '{"topic": "AI", "quality": "high"}', 'DF-02'),
        ('System suggested optimization approaches', '2023-01-01T10:05:00Z', 'session_001', '{"type": "suggestion", "confidence": 0.8}', 'AI-01'),
        ('User created rule for data validation', '2023-01-01T14:10:00Z', 'session_002', '{"rule_type": "validation", "priority": 1}', 'UI-01'),
        ('Pattern detected in user behavior', '2023-01-01T14:15:00Z', 'session_002', '{"pattern": "creation_sequence", "confidence": 0.9}', 'AI-01'),
        ('Export requested by user', '2023-01-01T16:40:00Z', 'session_003', '{"format": "CSV", "size": "large"}', 'UI-01'),
    ]
    
    for memory in memory_data:
        cursor.execute('INSERT INTO memory_items (content, timestamp, session_id, metadata, source_module) VALUES (?, ?, ?, ?, ?)', memory)
    
    conn.commit()
    conn.close()
    
    return temp_db


def extract_sequences_from_phoenix(db_path):
    """Extract behavioral sequences from Phoenix database"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Extract action sequences by session
    cursor.execute('''
        SELECT session_id, action_type, timestamp 
        FROM user_actions 
        ORDER BY session_id, timestamp
    ''')
    
    actions_by_session = {}
    for row in cursor.fetchall():
        session_id, action_type, timestamp = row
        if session_id not in actions_by_session:
            actions_by_session[session_id] = []
        actions_by_session[session_id].append(action_type)
    
    # Extract content patterns
    cursor.execute('''
        SELECT content, source_module, metadata 
        FROM memory_items 
        ORDER BY timestamp
    ''')
    
    content_sequences = []
    module_sequences = []
    
    for row in cursor.fetchall():
        content, source_module, metadata = row
        
        # Extract keywords from content
        keywords = content.lower().split()[:3]  # First 3 words as pattern
        content_sequences.append(keywords)
        
        # Track module interaction patterns
        module_sequences.append(source_module)
    
    conn.close()
    
    return {
        'action_sequences': list(actions_by_session.values()),
        'content_sequences': content_sequences,
        'module_sequences': [module_sequences]
    }


def analyze_phoenix_integration_patterns(recognizer, sequences):
    """Analyze patterns specific to Phoenix Memory System integration"""
    
    results = {}
    
    # 1. User behavior patterns
    print("   Analyzing user behavior patterns...")
    if sequences['action_sequences']:
        action_patterns = recognizer.mine_sequential_patterns(sequences['action_sequences'], min_support=0.3)
        results['user_behavior'] = {
            'patterns_found': len(action_patterns),
            'top_patterns': action_patterns[:5] if action_patterns else []
        }
        print(f"     Found {len(action_patterns)} user behavior patterns")
    
    # 2. Content interaction patterns
    print("   Analyzing content interaction patterns...")
    if sequences['content_sequences']:
        content_patterns = recognizer.mine_sequential_patterns(sequences['content_sequences'], min_support=0.2)
        results['content_interaction'] = {
            'patterns_found': len(content_patterns),
            'top_patterns': content_patterns[:3] if content_patterns else []
        }
        print(f"     Found {len(content_patterns)} content interaction patterns")
    
    # 3. Module usage patterns
    print("   Analyzing module usage patterns...")
    if sequences['module_sequences']:
        module_patterns = recognizer.mine_sequential_patterns(sequences['module_sequences'], min_support=0.1)
        results['module_usage'] = {
            'patterns_found': len(module_patterns),
            'top_patterns': module_patterns[:3] if module_patterns else []
        }
        print(f"     Found {len(module_patterns)} module usage patterns")
    
    # 4. Cross-module pattern analysis
    all_actions = [action for sequence in sequences['action_sequences'] for action in sequence]
    all_modules = sequences['module_sequences'][0] if sequences['module_sequences'] else []
    
    combined_analysis = recognizer.analyze_frequency_patterns(all_actions + all_modules)
    results['cross_module_analysis'] = combined_analysis
    
    return results


def simulate_real_time_integration(recognizer, phoenix_db):
    """Simulate real-time pattern detection as Phoenix system operates"""
    
    print("   Simulating real-time Phoenix integration...")
    
    # Simulate new user session
    new_session_actions = ['login', 'navigate', 'search', 'filter', 'analyze', 'export']
    
    # Update patterns with new session
    update_result = recognizer.update_patterns_realtime(new_session_actions)
    
    # Simulate AI-01 conflict detection triggering pattern analysis
    conflict_data = ['rule_conflict', 'pattern_mismatch', 'resolution_needed']
    conflict_update = recognizer.update_patterns_realtime(conflict_data)
    
    # Simulate DF-02 chat import triggering content analysis
    chat_keywords = ['user', 'question', 'system', 'response', 'solution']
    chat_update = recognizer.update_patterns_realtime(chat_keywords)
    
    return {
        'user_session_update': update_result,
        'conflict_detection_update': conflict_update,
        'chat_import_update': chat_update
    }


def generate_integration_insights(pattern_results, real_time_results):
    """Generate insights from integrated pattern analysis"""
    
    insights = []
    
    # User behavior insights
    if pattern_results.get('user_behavior', {}).get('top_patterns'):
        top_behavior = pattern_results['user_behavior']['top_patterns'][0]
        insights.append(f"Most common user flow: {' → '.join(top_behavior['pattern'])}")
        insights.append(f"User flow confidence: {top_behavior['confidence']:.3f}")
    
    # Content insights
    if pattern_results.get('content_interaction', {}).get('patterns_found', 0) > 0:
        insights.append(f"Content interaction patterns discovered: {pattern_results['content_interaction']['patterns_found']}")
    
    # Module usage insights
    if pattern_results.get('module_usage', {}).get('top_patterns'):
        module_pattern = pattern_results['module_usage']['top_patterns'][0]
        insights.append(f"Module usage pattern: {' → '.join(module_pattern['pattern'])}")
    
    # Real-time insights
    total_new_patterns = sum(
        result.get('new_patterns_count', 0) 
        for result in real_time_results.values()
    )
    insights.append(f"Real-time patterns detected: {total_new_patterns}")
    
    # Performance insights
    avg_update_time = sum(
        result.get('update_time', 0) 
        for result in real_time_results.values()
    ) / len(real_time_results)
    insights.append(f"Average real-time update time: {avg_update_time:.4f}s")
    
    return insights


def main():
    """Demonstrate AI-02 integration with Phoenix Memory System"""
    print("=== AI-02 Pattern Recognizer - Phoenix Integration Example ===\n")
    
    # Initialize pattern recognizer for integration
    print("1. Initializing Pattern Recognizer for Phoenix integration...")
    temp_db = tempfile.mktemp(suffix='_patterns.db')
    
    config = {
        'db_path': temp_db,
        'min_support': 0.2,
        'min_confidence': 0.5,
        'max_sequence_length': 6
    }
    
    recognizer = PatternRecognizer(config)
    print("✓ Pattern Recognizer configured for Phoenix integration\n")
    
    # Simulate Phoenix Memory System data
    print("2. Setting up simulated Phoenix Memory System...")
    phoenix_db = simulate_phoenix_data()
    print("✓ Phoenix database simulated with:")
    print("  - User sessions and actions")
    print("  - Memory items from multiple modules")
    print("  - Cross-module interactions\n")
    
    # Extract behavioral sequences from Phoenix data
    print("3. Extracting behavioral sequences from Phoenix data...")
    sequences = extract_sequences_from_phoenix(phoenix_db)
    print(f"✓ Extracted sequences:")
    print(f"  - Action sequences: {len(sequences['action_sequences'])}")
    print(f"  - Content sequences: {len(sequences['content_sequences'])}")
    print(f"  - Module sequences: {len(sequences['module_sequences'])}")
    print()
    
    # Analyze Phoenix-specific patterns
    print("4. Analyzing Phoenix integration patterns...")
    pattern_results = analyze_phoenix_integration_patterns(recognizer, sequences)
    print("✓ Pattern analysis complete")
    
    # Display key findings
    if pattern_results.get('user_behavior', {}).get('top_patterns'):
        print("\n   Key user behavior patterns:")
        for i, pattern in enumerate(pattern_results['user_behavior']['top_patterns'][:3]):
            print(f"     {i+1}. {' → '.join(pattern['pattern'])} (confidence: {pattern['confidence']:.3f})")
    
    if pattern_results.get('module_usage', {}).get('top_patterns'):
        print("\n   Module interaction patterns:")
        for i, pattern in enumerate(pattern_results['module_usage']['top_patterns'][:2]):
            print(f"     {i+1}. {' → '.join(pattern['pattern'])} (support: {pattern['support']:.3f})")
    print()
    
    # Simulate real-time integration
    print("5. Simulating real-time Phoenix integration...")
    real_time_results = simulate_real_time_integration(recognizer, phoenix_db)
    print("✓ Real-time integration simulation complete")
    
    print("   Real-time updates:")
    for update_type, result in real_time_results.items():
        new_patterns = result.get('new_patterns_count', 0)
        update_time = result.get('update_time', 0)
        print(f"     {update_type}: {new_patterns} new patterns ({update_time:.4f}s)")
    print()
    
    # Cross-module pattern correlation
    print("6. Analyzing cross-module pattern correlations...")
    
    # Get patterns by confidence for correlation analysis
    high_conf_patterns = recognizer.get_patterns_by_confidence(0.7)
    medium_conf_patterns = recognizer.get_patterns_by_confidence(0.5)
    
    print(f"✓ Cross-module correlation analysis:")
    print(f"  - High confidence patterns: {len(high_conf_patterns)}")
    print(f"  - Medium confidence patterns: {len(medium_conf_patterns)}")
    
    # Analyze pattern distribution across modules
    if pattern_results.get('cross_module_analysis'):
        cross_analysis = pattern_results['cross_module_analysis']
        print(f"  - Unique interaction types: {cross_analysis.get('unique_items', 0)}")
        print(f"  - Interaction diversity: {cross_analysis.get('diversity_score', 0):.3f}")
    print()
    
    # Generate integration insights
    print("7. Generating Phoenix integration insights...")
    insights = generate_integration_insights(pattern_results, real_time_results)
    
    print("✓ Integration insights:")
    for i, insight in enumerate(insights, 1):
        print(f"  {i}. {insight}")
    print()
    
    # Export integration results
    print("8. Exporting integration results...")
    
    # Export patterns for other Phoenix modules
    pattern_export = recognizer.export_patterns('json')
    
    # Create integration summary
    integration_summary = {
        'timestamp': '2023-01-01T20:00:00Z',
        'total_patterns': recognizer.get_pattern_statistics().get('total_patterns', 0),
        'pattern_categories': {
            'user_behavior': pattern_results.get('user_behavior', {}).get('patterns_found', 0),
            'content_interaction': pattern_results.get('content_interaction', {}).get('patterns_found', 0),
            'module_usage': pattern_results.get('module_usage', {}).get('patterns_found', 0)
        },
        'real_time_performance': {
            'total_updates': len(real_time_results),
            'avg_update_time': sum(r.get('update_time', 0) for r in real_time_results.values()) / len(real_time_results)
        },
        'insights': insights
    }
    
    print(f"✓ Integration results exported:")
    print(f"  - Pattern data: {len(pattern_export)} characters")
    print(f"  - Integration summary: {len(json.dumps(integration_summary))} characters")
    print()
    
    # Demonstrate integration with specific Phoenix modules
    print("9. Demonstrating specific module integrations...")
    
    # Integration with AI-01 (conflict detection)
    print("   AI-01 Conflict Detection Integration:")
    conflict_patterns = ['conflict_detected', 'rule_mismatch', 'resolution_applied']
    conflict_analysis = recognizer.analyze_frequency_patterns(conflict_patterns * 5)
    print(f"     Conflict pattern frequency: {conflict_analysis.get('total_items', 0)} events")
    
    # Integration with DF-02 (chat imports)
    print("   DF-02 Chat Import Integration:")
    chat_sequences = [['import_start', 'parse_chat', 'extract_rules', 'store_data']]
    chat_patterns = recognizer.mine_sequential_patterns(chat_sequences, min_support=0.1)
    print(f"     Chat import patterns: {len(chat_patterns)} discovered")
    
    # Integration with UI-01 (user interface)
    print("   UI-01 User Interface Integration:")
    ui_actions = ['click', 'scroll', 'input', 'submit', 'navigate']
    ui_analysis = recognizer.analyze_frequency_patterns(ui_actions * 10)
    print(f"     UI interaction patterns: {ui_analysis.get('unique_items', 0)} unique actions")
    print()
    
    # Final statistics
    print("10. Final integration statistics...")
    final_stats = recognizer.get_pattern_statistics()
    
    print(f"✓ Phoenix AI-02 Integration Summary:")
    print(f"  - Total patterns discovered: {final_stats.get('total_patterns', 0)}")
    print(f"  - Average pattern confidence: {final_stats.get('average_confidence', 0):.3f}")
    print(f"  - Integration modules tested: 4 (AI-01, DF-02, UI-01, DF-01)")
    print(f"  - Real-time update capability: ✓")
    print(f"  - Cross-module pattern detection: ✓")
    print()
    
    # Cleanup
    if os.path.exists(temp_db):
        os.unlink(temp_db)
    if os.path.exists(phoenix_db):
        os.unlink(phoenix_db)
    
    print("=== Phoenix Integration Example Complete ===")
    print("\nIntegration capabilities demonstrated:")
    print("  ✓ Phoenix database integration")
    print("  ✓ Multi-module pattern analysis")
    print("  ✓ Real-time pattern updates")
    print("  ✓ Cross-module correlations")
    print("  ✓ Behavioral sequence mining")
    print("  ✓ Integration insights generation")
    print("  ✓ Module-specific pattern detection")
    print("  ✓ Performance optimization for Phoenix")


if __name__ == "__main__":
    main()