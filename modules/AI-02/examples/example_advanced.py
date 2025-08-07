#!/usr/bin/env python3
"""
AI-02: Pattern Recognizer - Advanced Example
Phoenix Memory System - Advanced pattern recognition features
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from module import Module


def main():
    """Advanced pattern recognition example"""
    print("🚀 AI-02: Pattern Recognizer - Advanced Example")
    print("=" * 60)
    
    # Initialize the module
    print("1. Initializing Pattern Recognizer...")
    recognizer = Module()
    
    try:
        # Advanced Sequential Mining
        print("\n2. Advanced sequential pattern mining...")
        complex_sequences = [
            ["start", "login", "dashboard", "search", "filter", "select", "view", "action", "logout"],
            ["start", "login", "dashboard", "browse", "category", "select", "view", "purchase", "logout"],
            ["start", "browse", "search", "filter", "compare", "select", "action", "share"],
            ["start", "login", "dashboard", "search", "select", "view", "edit", "save", "logout"],
            ["start", "login", "dashboard", "browse", "select", "view", "action", "logout"]
        ]
        
        result = recognizer.process({
            "operation": "mine_patterns",
            "params": {
                "sequences": complex_sequences,
                "min_support": 0.3
            }
        })
        
        if result["status"] == "success":
            patterns = result["result"]["patterns"]
            print(f"   ✅ Found {len(patterns)} complex patterns")
            
            # Analyze by pattern length
            by_length = {}
            for pattern in patterns:
                length = len(pattern['pattern'])
                by_length[length] = by_length.get(length, 0) + 1
            
            print("   Pattern distribution by length:")
            for length, count in sorted(by_length.items()):
                print(f"     Length {length}: {count} patterns")
        
        # Temporal Pattern Analysis
        print("\n3. Temporal pattern analysis...")
        
        # Generate timestamped events
        base_time = datetime.now() - timedelta(hours=24)
        timestamped_events = []
        
        events = ["login", "browse", "search", "view", "action", "logout"]
        for i in range(20):
            timestamp = base_time + timedelta(minutes=i*30)
            event = events[i % len(events)]
            timestamped_events.append((timestamp.isoformat(), event))
        
        temporal_result = recognizer.process({
            "operation": "detect_temporal",
            "params": {"timestamped_data": timestamped_events}
        })
        
        if temporal_result["status"] == "success":
            temporal = temporal_result["result"]
            print(f"   ✅ Analyzed {temporal['total_events']} timestamped events")
            print(f"   Average interval: {temporal['average_interval']:.2f} seconds")
            print(f"   Hourly distribution: {len(temporal['hourly_distribution'])} hours covered")
        
        # Comprehensive Frequency Analysis
        print("\n4. Comprehensive frequency analysis...")
        rich_text_data = [
            "User alice@example.com logged in at 10:30 AM",
            "Phone call to 555-123-4567 at 11:00",
            "Visit to https://example.com/products?id=123",
            "Meeting scheduled for 01/15/2024 at 2:00 PM",
            "Code review: `def process_data():`",
            "#ai #patterns discussion with @team_lead",
            "Email sent to bob@company.com regarding [Project Alpha](https://project-alpha.com)",
            "Time: 15:30 - Status update posted"
        ]
        
        freq_result = recognizer.process({
            "operation": "analyze_frequency",
            "params": {"data": rich_text_data}
        })
        
        if freq_result["status"] == "success":
            analysis = freq_result["result"]
            print(f"   ✅ Rich text analysis completed")
            print(f"   Vocabulary richness: {analysis['vocabulary_richness']:.3f}")
            print(f"   Regex patterns detected: {len(analysis['regex_patterns'])}")
            
            if analysis['regex_patterns']:
                print("   Pattern types found:")
                for pattern_type, count in analysis['regex_patterns'].items():
                    print(f"     {pattern_type}: {count} occurrences")
        
        # Pattern Retrieval and Filtering
        print("\n5. Pattern retrieval and filtering...")
        
        # Get patterns by type
        patterns_result = recognizer.process({
            "operation": "get_patterns",
            "params": {
                "pattern_type": "sequential_pair",
                "min_confidence": 0.5
            }
        })
        
        if patterns_result["status"] == "success":
            filtered_patterns = patterns_result["result"]["patterns"]
            print(f"   ✅ Retrieved {len(filtered_patterns)} high-confidence sequential pairs")
            
            for pattern in filtered_patterns[:3]:
                print(f"     {pattern['pattern']} -> confidence: {pattern['confidence']:.3f}")
        
        # Final Statistics
        print("\n6. Comprehensive statistics...")
        stats_result = recognizer.process({
            "operation": "get_statistics"
        })
        
        if stats_result["status"] == "success":
            stats = stats_result["result"]
            print(f"   ✅ Pattern mining statistics:")
            print(f"   Total patterns: {stats['total_patterns']}")
            print(f"   High confidence rate: {stats['confidence_rate']:.2%}")
            
            if stats['pattern_types']:
                print("   Pattern types breakdown:")
                for ptype, info in stats['pattern_types'].items():
                    print(f"     {ptype}: {info['count']} patterns (avg conf: {info['avg_confidence']:.3f})")
        
        print("\n✅ Advanced example completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error during advanced example: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        recognizer.close()


if __name__ == "__main__":
    main()