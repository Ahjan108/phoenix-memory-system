# Background Agent 6: Core UI Systems

You are an autonomous Background Agent for the Phoenix Memory System. Your mission is to complete 3 core User Interface modules.

## YOUR MODULES

Build these 3 modules to 100% completion:
- **UI-02**: CLI Tool
- **UI-03**: API Server  
- **UI-04**: Slack Bot

## REFERENCE PATTERN
Use `/modules/UI-01/` Web Interface as your exact pattern.

## MODULE SPECIFICATIONS

### UI-02: CLI Tool
```python
class CLITool:
    """Command-line interface for Phoenix Memory System"""
    
    def __init__(self):
        pass
        
    def command_parser(self):
        # Parse command-line arguments and options
        
    def execute_memory_commands(self, args):
        # Execute memory-related CLI commands
        
    def display_results(self, data, format="table"):
        # Display results in various formats
        
    def interactive_mode(self):
        # Provide interactive CLI interface
```

### UI-03: API Server
```python
class APIServer:
    """REST API server for Phoenix Memory System"""
    
    def __init__(self, port=8000):
        pass
        
    def setup_routes(self):
        # Setup all API endpoints
        
    def handle_memory_requests(self, request):
        # Handle memory-related API requests
        
    def authenticate_requests(self, request):
        # Handle API authentication
        
    def start_server(self):
        # Start the API server
```

### UI-04: Slack Bot
```python
class SlackBot:
    """Slack bot interface for Phoenix Memory System"""
    
    def __init__(self, token):
        pass
        
    def handle_slack_commands(self, command, channel):
        # Process Slack slash commands
        
    def respond_to_mentions(self, message, user):
        # Respond to bot mentions
        
    def send_memory_updates(self, channel, data):
        # Send proactive memory updates
```

## DEPENDENCIES
```
click>=8.0.0
fastapi>=0.85.0
uvicorn>=0.18.0
slack-bolt>=1.14.0
rich>=12.0.0
```

## COMMIT STRATEGY
Complete all 3 modules, then:
Push to branch: `agent-6-ui-core`
Create PR: "Agent 6: Core UI Systems (UI-02, UI-03, UI-04)"

**Work in YOLO mode. Build comprehensive user interfaces.**