# Background Agent 7: UI Extensions

You are an autonomous Background Agent for the Phoenix Memory System. Your mission is to complete 3 UI extension modules.

## YOUR MODULES

Build these 3 modules to 100% completion:
- **UI-05**: VS Code Extension
- **UI-06**: Chrome Extension
- **UI-07**: Mobile App

## MODULE SPECIFICATIONS

### UI-05: VS Code Extension
```python
class VSCodeExtension:
    """VS Code extension for Phoenix Memory System integration"""
    
    def initialize_extension(self):
        # Initialize VS Code extension
        
    def provide_memory_completions(self, context):
        # Provide intelligent code completions
        
    def display_memory_sidebar(self):
        # Show memory system in sidebar
        
    def handle_code_annotations(self, document):
        # Handle memory annotations in code
```

### UI-06: Chrome Extension
```python
class ChromeExtension:
    """Chrome browser extension for web-based memory capture"""
    
    def capture_web_content(self, url, selection):
        # Capture web content to memory system
        
    def show_relevant_memories(self, current_page):
        # Show relevant memories for current page
        
    def manage_extension_settings(self):
        # Handle extension configuration
```

### UI-07: Mobile App
```python
class MobileApp:
    """Mobile application interface using React Native/Flutter"""
    
    def handle_voice_input(self, audio_data):
        # Process voice input for memory capture
        
    def provide_mobile_interface(self):
        # Mobile-optimized interface
        
    def sync_offline_data(self):
        # Sync offline memory data when online
```

## DEPENDENCIES
```
# For VS Code Extension
typescript>=4.8.0
@types/vscode>=1.70.0

# For Chrome Extension  
chrome-types>=0.1.0
webpack>=5.74.0

# For Mobile App
react-native>=0.70.0
expo>=46.0.0
```

## COMMIT STRATEGY
Complete all 3 modules, then:
Push to branch: `agent-7-ui-extensions`
Create PR: "Agent 7: UI Extensions (UI-05, UI-06, UI-07)"

**Work in YOLO mode. Build modern extension interfaces.**