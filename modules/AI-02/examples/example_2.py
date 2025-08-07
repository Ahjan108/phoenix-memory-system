#!/usr/bin/env python3
"""AI-02 Example 2: Advanced Pattern Analysis"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module

def main():
    print("🚀 AI-02 Pattern Recognizer - Example 2: Advanced Analysis")
    
    module = Module()
    
    # Advanced text with multiple patterns
    text = """
    Contact sales@company.com for pricing.
    Visit https://company.com/docs for documentation.
    Call +1-555-123-4567 for support.
    Meeting scheduled: 2024-01-20T14:00:00Z
    """
    
    result = module.process({
        "operation": "detect_text_patterns",
        "params": {"text": text}
    })
    
    print("📊 Pattern Detection Results:")
    for pattern_type, matches in result['result'].items():
        print(f"  {pattern_type}: {matches}")
    
    module.close()
    print("✅ Advanced example completed!")

if __name__ == "__main__":
    main()