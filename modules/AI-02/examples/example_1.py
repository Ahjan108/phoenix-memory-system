#!/usr/bin/env python3
"""AI-02 Example 1: Basic Pattern Recognition"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
from ai_02 import generate_test_data

def main():
    print("🚀 AI-02 Pattern Recognizer - Example 1")
    
    module = Module()
    test_data = generate_test_data()
    
    # Text pattern detection
    result = module.process({
        "operation": "detect_text_patterns", 
        "params": {"text": test_data['text']}
    })
    print(f"✅ Text patterns detected: {result['result']}")
    
    # Behavior analysis
    result = module.process({
        "operation": "analyze_behavior_patterns",
        "params": {"events": test_data['events']}
    })
    print(f"✅ Behavior analysis: {result['result']['status']}")
    
    module.close()
    print("✅ Example completed!")

if __name__ == "__main__":
    main()