#!/usr/bin/env python3
"""
AI-02: Pattern Recognizer - Basic Example
Phoenix Memory System - Basic pattern recognition demonstration
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from module import Module


def main():
    """Basic pattern recognition example"""
    print("🚀 AI-02: Pattern Recognizer - Basic Example")
    print("=" * 50)
    
    # Initialize the module
    print("1. Initializing Pattern Recognizer...")
    recognizer = Module()
    
    # Check health
    health = recognizer.health_check()
    print(f"   Health Status: {health['status']}")
    
    try:
        # Example 1: Sequential Pattern Mining
        print("\n2. Mining sequential patterns...")
        sequences = [
            ["login", "browse", "search", "view", "logout"],
            ["login", "browse", "purchase", "logout"],
            ["login", "search", "view", "purchase", "logout"],
            ["browse", "search", "view", "share"],
            ["login", "browse", "view", "logout"]
        ]
        
        result = recognizer.process({
            "operation": "mine_patterns",
            "params": {
                "sequences": sequences,
                "min_support": 0.4
            }
        })
        
        if result["status"] == "success":
            patterns = result["result"]["patterns"]
            print(f"   ✅ Found {len(patterns)} patterns")
            
            # Show top patterns
            for i, pattern in enumerate(patterns[:3]):
                print(f"   Pattern {i+1}: {pattern['pattern']} (confidence: {pattern['confidence']:.2f})")
        
        # Example 2: Frequency Analysis
        print("\n3. Analyzing frequency patterns...")
        text_data = [
            "user login successful",
            "user browse products",
            "user search items",
            "user view details",
            "user logout"
        ]
        
        freq_result = recognizer.process({
            "operation": "analyze_frequency",
            "params": {"data": text_data}
        })
        
        if freq_result["status"] == "success":
            analysis = freq_result["result"]
            print(f"   ✅ Analyzed {analysis['total_items']} text items")
            print(f"   Top words: {list(analysis['word_frequency'].keys())[:3]}")
        
        # Example 3: Get Statistics
        print("\n4. Getting pattern statistics...")
        stats_result = recognizer.process({
            "operation": "get_statistics"
        })
        
        if stats_result["status"] == "success":
            stats = stats_result["result"]
            print(f"   ✅ Total patterns stored: {stats['total_patterns']}")
            print(f"   High confidence patterns: {stats['high_confidence_patterns']}")
        
        print("\n✅ Basic example completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error during example: {e}")
        
    finally:
        recognizer.close()


if __name__ == "__main__":
    main()