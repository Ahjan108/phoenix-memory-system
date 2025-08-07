# 🚀 PHOENIX MEMORY SYSTEM - P32

## YOU ARE: Programmer 32 
## YOUR MODULE: UI-09 - Jupyter Integration

---

## ⚡ EXECUTION RULES
- **YOLO MODE**: Create everything immediately, no permission needed
- **INDEPENDENT**: Work alone, don't coordinate with others
- **COMPLETE**: Build, test, document fully before marking done
- **AUTONOMOUS**: Make all decisions yourself
- **NO QUESTIONS**: Never ask for clarification, make decisions

---

## 📚 SYSTEM KNOWLEDGE TO READ FIRST

Before coding, read ALL files in:
`/Users/geoffreymalone/Phoenix_Aurora_Empire/`

This includes:
- All .md files (specifications, documentation)
- All .txt files (notes, requirements)
- All .csv files (data structures)
- All .json files (configurations)
- All .yaml files (settings)

Extract and apply all rules, patterns, and requirements found.

---

## 📋 YOUR SPECIFIC ASSIGNMENT

### Module Specification
Query from Jupyter notebooks

### Testing Requirements
20 notebook examples work

### Output Location
`/Users/geoffreymalone/Phoenix_Aurora_Empire/phoenix-memory/modules/UI-09/`

---

## 🏗️ REQUIRED FILES TO CREATE

```
modules/UI-09/
├── __init__.py
├── module.py          # Standard interface (see below)
├── ui_09.py   # Your implementation
├── test_ui_09.py  # Tests
├── README.md          # Documentation
├── requirements.txt   # Dependencies
└── examples/
    ├── example_1.py
    ├── example_2.py
    └── example_3.py
```

---

## 🔧 STANDARD INTERFACE (MUST IMPLEMENT)

Every module MUST implement this EXACT interface:

```python
# modules/UI-09/module.py

class Module:
    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "UI-09"
        self.version = "1.0.0"
        self.status = "initialized"
        
    def health_check(self):
        """Return module health status"""
        return {
            "status": "healthy", 
            "module": self.name,
            "version": self.version
        }
    
    def process(self, input_data):
        """Main processing function - YOUR LOGIC HERE"""
        # Implement your module's core functionality
        result = self._process_internal(input_data)
        return {"result": result, "status": "success"}
    
    def _process_internal(self, data):
        """Internal processing logic"""
        # YOUR MODULE-SPECIFIC CODE HERE
        pass
    
    def get_schema(self):
        """Return input/output schema"""
        return {
            "input": {
                "type": "object",
                "properties": {}  # Define your input schema
            },
            "output": {
                "type": "object", 
                "properties": {}  # Define your output schema
            }
        }
    
    def test(self):
        """Run self-tests"""
        passed = 0
        failed = 0
        # RUN YOUR TESTS HERE
        # Test all major functions
        # Test edge cases
        # Test error handling
        return {"passed": passed, "failed": failed}
```

---

## 📊 PROGRESS TRACKING

Create `/logs/UI-09_status.json`:
```json
{
  "module": "UI-09",
  "programmer": "P32",
  "status": "complete",
  "timestamp": "2024-XX-XX"
}
```

---

## 🚀 START NOW

1. Create folder structure
2. Implement module
3. Write tests  
4. Create examples
5. Document everything
6. Mark complete

**You work in YOLO MODE - create everything immediately without asking permission.**
**You are independent - do not coordinate with other programmers.**
**You have full autonomy - make all decisions yourself.**

**Begin immediately.**
