#!/usr/bin/env python3
"""
Integration Example: DF-04 Markdown Chat Importer
Phoenix Memory System

This example demonstrates integration with other Phoenix Memory System modules,
including database storage, pattern detection, and cross-module workflows.
"""

import os
import sys
import tempfile
import json

# Add the module path to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from df_04 import MarkdownChatImporter
from module import Module


def create_comprehensive_chat_data():
    """Create comprehensive chat data with various message types"""
    chat_content = """# Phoenix Development Team
09:00 AM ProjectManager: Good morning team! Let's start our daily standup.
09:01 AM FrontendDev: Morning! Yesterday I completed the user authentication UI.
09:02 AM BackendDev: Hi all! I finished the API endpoints for user management.
09:03 AM QAEngineer: Good morning! I found and reported 3 bugs in the login flow.
09:04 AM ProjectManager: Great progress! Any blockers for today?

09:05 AM FrontendDev: No blockers. Today I'll work on the dashboard components.
09:06 AM BackendDev: I need to fix the database connection pooling issue.
09:07 AM QAEngineer: I'll continue testing the registration process.

# Technical Discussion
10:30 AM SeniorDev: I've been working on optimizing our database queries. Here's what I found:
```sql
-- Original slow query
SELECT u.name, COUNT(o.id) as order_count 
FROM users u 
LEFT JOIN orders o ON u.id = o.user_id 
GROUP BY u.name;

-- Optimized version with proper indexing
SELECT u.name, COUNT(o.id) as order_count 
FROM users u 
LEFT JOIN orders o ON u.id = o.user_id 
WHERE u.active = true
GROUP BY u.id, u.name
ORDER BY order_count DESC;
```

10:32 AM DatabaseAdmin: Great optimization! We should also consider partitioning.
10:33 AM SeniorDev: Agreed! I'll create a proposal for table partitioning strategy.

10:35 AM JuniorDev: I'm having trouble with the React state management. Here's my component:
```javascript
import React, { useState, useEffect } from 'react';

const UserDashboard = () => {
    const [users, setUsers] = useState([]);
    const [loading, setLoading] = useState(true);
    
    useEffect(() => {
        fetchUsers()
            .then(data => {
                setUsers(data);
                setLoading(false);
            })
            .catch(error => console.error('Error:', error));
    }, []);
    
    return (
        <div>
            {loading ? <div>Loading...</div> : <UserList users={users} />}
        </div>
    );
};
```

10:37 AM FrontendDev: Looks good! You might want to add error state handling too.
10:38 AM JuniorDev: Good point! I'll add that. Thanks for the feedback.

# Code Review Session
14:00 AM TechLead: Let's review the authentication service implementation.
14:01 AM BackendDev: Here's the main authentication class:
```python
import hashlib
import jwt
from datetime import datetime, timedelta

class AuthService:
    def __init__(self, secret_key, token_expiry_hours=24):
        self.secret_key = secret_key
        self.token_expiry = timedelta(hours=token_expiry_hours)
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def generate_token(self, user_id):
        payload = {
            'user_id': user_id,
            'exp': datetime.utcnow() + self.token_expiry
        }
        return jwt.encode(payload, self.secret_key, algorithm='HS256')
    
    def verify_token(self, token):
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            return payload['user_id']
        except jwt.ExpiredSignatureError:
            return None
```

14:03 AM TechLead: Good structure! Consider adding rate limiting and password complexity validation.
14:04 AM SecuritySpecialist: Also recommend using bcrypt instead of sha256 for password hashing.
14:05 AM BackendDev: Excellent suggestions! I'll implement those changes.

# Project Planning
15:30 AM ProductOwner: Let's discuss the upcoming sprint priorities.
15:31 AM ProjectManager: Current velocity is 25 story points per sprint.
15:32 AM ProductOwner: We have 30 points worth of features requested for next sprint.
15:33 AM TechLead: That's a bit ambitious. Some of these features are complex.
15:34 AM ProductOwner: Which ones are you most concerned about?
15:35 AM TechLead: The real-time notification system and the advanced search functionality.
15:36 AM BackendDev: The notification system will require WebSocket implementation.
15:37 AM FrontendDev: And the search needs a new UI with filters and sorting.
15:38 AM ProductOwner: Let's prioritize the notification system and move search to the following sprint.
15:39 AM ProjectManager: Sounds reasonable. I'll update the sprint backlog.
"""
    
    return chat_content


def example_basic_integration():
    """Demonstrate basic integration with the module system"""
    print("=== Basic Integration with Module System ===\n")
    
    # Create test data
    chat_content = create_comprehensive_chat_data()
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write(chat_content)
        test_file = f.name
    
    try:
        # Initialize DF-04 module
        df04_module = Module()
        
        print("1. Module initialization:")
        health = df04_module.health_check()
        print(f"   Status: {health['status']}")
        print(f"   Supported formats: {health['supported_formats']}")
        print()
        
        # Parse the comprehensive chat data
        print("2. Parsing comprehensive chat data:")
        parse_result = df04_module.process({
            'operation': 'parse_markdown_chat_file',
            'params': {
                'file_path': test_file,
                'format_type': 'discord_md'
            }
        })
        
        if parse_result['status'] == 'success':
            parsed_data = parse_result['result']
            print(f"   ✓ Successfully parsed chat data")
            print(f"   Format: {parsed_data['format']}")
            print(f"   Total messages: {parsed_data['total_messages']}")
            print(f"   Channels: {parsed_data['channels']}")
            
            # Analyze message content
            messages_with_code = 0
            languages_found = set()
            
            for conv in parsed_data['conversations']:
                for msg in conv['messages']:
                    if msg['code_blocks']:
                        messages_with_code += 1
                        for block in msg['code_blocks']:
                            languages_found.add(block['language'])
            
            print(f"   Messages with code: {messages_with_code}")
            print(f"   Programming languages found: {list(languages_found)}")
            print()
            
            # Convert to memory format
            print("3. Converting to memory format:")
            conversion_result = df04_module.process({
                'operation': 'convert_to_memory_format',
                'params': {'parsed_data': parsed_data}
            })
            
            if conversion_result['status'] == 'success':
                memory_items = conversion_result['result']
                print(f"   ✓ Generated {len(memory_items)} memory items")
                
                # Analyze memory items
                authors = set(item['metadata']['author'] for item in memory_items)
                sources = set(item['source'] for item in memory_items)
                items_with_code = sum(1 for item in memory_items if item['metadata']['code_blocks'])
                
                print(f"   Unique authors: {len(authors)}")
                print(f"   Sources: {sources}")
                print(f"   Items with code blocks: {items_with_code}")
                
                return memory_items
            else:
                print(f"   ✗ Conversion failed: {conversion_result['error']}")
                return []
        else:
            print(f"   ✗ Parsing failed: {parse_result['error']}")
            return []
    
    finally:
        if os.path.exists(test_file):
            os.unlink(test_file)


def example_database_integration():
    """Demonstrate integration with database storage (simulated)"""
    print("\n=== Database Integration Simulation ===\n")
    
    # Get memory items from parsing
    memory_items = example_basic_integration()
    
    if not memory_items:
        print("No memory items to process")
        return
    
    print("4. Simulating database storage:")
    
    # Simulate database operations
    stored_items = []
    failed_items = []
    
    for i, item in enumerate(memory_items):
        try:
            # Simulate validation and storage
            if len(item['content']) > 10:  # Simple validation
                # Simulate adding an ID and storage timestamp
                stored_item = item.copy()
                stored_item['id'] = f"mem_{i+1:04d}"
                stored_item['stored_at'] = "2024-01-01T10:30:00Z"
                stored_items.append(stored_item)
            else:
                failed_items.append(item)
        except Exception as e:
            print(f"   Error processing item {i}: {e}")
            failed_items.append(item)
    
    print(f"   ✓ Successfully stored: {len(stored_items)} items")
    print(f"   ✗ Failed to store: {len(failed_items)} items")
    
    # Analyze stored data
    if stored_items:
        print(f"\n5. Storage analysis:")
        
        # Group by author
        author_counts = {}
        for item in stored_items:
            author = item['metadata']['author']
            author_counts[author] = author_counts.get(author, 0) + 1
        
        print(f"   Messages per author:")
        for author, count in sorted(author_counts.items(), key=lambda x: x[1], reverse=True):
            print(f"     {author}: {count} messages")
        
        # Find technical discussions (messages with code)
        technical_messages = [item for item in stored_items if item['metadata']['code_blocks']]
        print(f"   Technical messages (with code): {len(technical_messages)}")
        
        if technical_messages:
            languages = {}
            for item in technical_messages:
                for block in item['metadata']['code_blocks']:
                    lang = block['language']
                    languages[lang] = languages.get(lang, 0) + 1
            
            print(f"   Code languages found:")
            for lang, count in sorted(languages.items(), key=lambda x: x[1], reverse=True):
                print(f"     {lang}: {count} code blocks")


def example_pattern_analysis():
    """Demonstrate pattern analysis on parsed chat data"""
    print("\n=== Pattern Analysis Example ===\n")
    
    # Create specialized chat data for pattern analysis
    pattern_chat = """# Daily Standups
09:00 AM ProjectManager: Daily standup time! Please share your updates.
09:01 AM Developer1: Yesterday: Fixed login bug. Today: Working on user dashboard.
09:02 AM Developer2: Yesterday: API integration. Today: Database optimization.
09:03 AM QAEngineer: Yesterday: Testing signup flow. Today: Regression testing.

09:05 AM ProjectManager: Daily standup time! Please share your updates.
09:06 AM Developer1: Yesterday: User dashboard progress. Today: Profile management.
09:07 AM Developer2: Yesterday: Database optimization. Today: Performance monitoring.
09:08 AM QAEngineer: Yesterday: Regression testing. Today: Mobile app testing.

# Bug Reports
10:15 AM QAEngineer: Found critical bug in payment processing. Priority: HIGH
10:16 AM TechLead: Thanks for reporting. Assigning to payment team.
10:17 AM PaymentDev: I'll investigate immediately. ETA: 2 hours.

10:45 AM QAEngineer: Found UI alignment issue on mobile. Priority: MEDIUM
10:46 AM FrontendDev: I'll fix that in the next sprint.

11:20 AM QAEngineer: Found typo in error message. Priority: LOW
11:21 AM Developer1: Quick fix, I'll handle it today.

# Code Reviews
14:00 AM TechLead: Code review for PR #123 - Authentication service
14:01 AM ReviewerA: LGTM! Clean implementation.
14:02 AM ReviewerB: Suggestion: Add input validation.
14:03 AM Author: Will add validation. Thanks for review!

14:30 AM TechLead: Code review for PR #124 - User management API
14:31 AM ReviewerA: Please add unit tests.
14:32 AM ReviewerB: API documentation needs update.
14:33 AM Author: Will address both issues.
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write(pattern_chat)
        pattern_file = f.name
    
    try:
        df04_module = Module()
        
        # Parse pattern data
        parse_result = df04_module.process({
            'operation': 'parse_markdown_chat_file',
            'params': {
                'file_path': pattern_file,
                'format_type': 'discord_md'
            }
        })
        
        if parse_result['status'] == 'success':
            parsed_data = parse_result['result']
            
            print("6. Pattern analysis on chat data:")
            print(f"   Total messages: {parsed_data['total_messages']}")
            print(f"   Channels: {parsed_data['channels']}")
            
            # Analyze patterns
            patterns_found = {
                'standup_updates': 0,
                'bug_reports': 0,
                'code_reviews': 0,
                'priority_indicators': {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0},
                'review_feedback': {'LGTM': 0, 'Suggestion': 0, 'Please': 0}
            }
            
            for conv in parsed_data['conversations']:
                channel = conv.get('channel', '').lower()
                
                for msg in conv['messages']:
                    content = msg['content']
                    
                    # Detect standup patterns
                    if 'Yesterday:' in content and 'Today:' in content:
                        patterns_found['standup_updates'] += 1
                    
                    # Detect bug reports
                    if 'Found' in content and 'bug' in content.lower():
                        patterns_found['bug_reports'] += 1
                    
                    # Detect code reviews
                    if 'Code review' in content or 'PR #' in content:
                        patterns_found['code_reviews'] += 1
                    
                    # Detect priority indicators
                    for priority in patterns_found['priority_indicators']:
                        if f'Priority: {priority}' in content:
                            patterns_found['priority_indicators'][priority] += 1
                    
                    # Detect review feedback patterns
                    for feedback in patterns_found['review_feedback']:
                        if feedback in content:
                            patterns_found['review_feedback'][feedback] += 1
            
            print(f"\n7. Patterns detected:")
            print(f"   Standup updates: {patterns_found['standup_updates']}")
            print(f"   Bug reports: {patterns_found['bug_reports']}")
            print(f"   Code reviews: {patterns_found['code_reviews']}")
            print(f"   Priority distribution: {patterns_found['priority_indicators']}")
            print(f"   Review feedback: {patterns_found['review_feedback']}")
            
            # Generate insights
            print(f"\n8. Generated insights:")
            total_bugs = sum(patterns_found['priority_indicators'].values())
            if total_bugs > 0:
                high_priority_ratio = patterns_found['priority_indicators']['HIGH'] / total_bugs
                print(f"   High priority bug ratio: {high_priority_ratio:.2%}")
            
            if patterns_found['standup_updates'] > 0:
                print(f"   Average standup participation: {patterns_found['standup_updates']/2:.1f} per session")
            
            review_feedback_total = sum(patterns_found['review_feedback'].values())
            if review_feedback_total > 0:
                approval_ratio = patterns_found['review_feedback']['LGTM'] / review_feedback_total
                print(f"   Code review approval ratio: {approval_ratio:.2%}")
    
    finally:
        if os.path.exists(pattern_file):
            os.unlink(pattern_file)


def example_export_and_workflow():
    """Demonstrate export capabilities and workflow integration"""
    print("\n=== Export and Workflow Integration ===\n")
    
    # Create sample data
    chat_content = create_comprehensive_chat_data()
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write(chat_content)
        source_file = f.name
    
    try:
        df04_module = Module()
        
        # Complete processing workflow
        print("9. Complete processing workflow:")
        
        # Step 1: Parse
        parse_result = df04_module.process({
            'operation': 'parse_markdown_chat_file',
            'params': {'file_path': source_file, 'format_type': 'discord_md'}
        })
        
        # Step 2: Validate
        if parse_result['status'] == 'success':
            validation_result = df04_module.process({
                'operation': 'validate_data',
                'params': {'parsed_data': parse_result['result']}
            })
            
            print(f"   Parse: ✓ Success ({parse_result['result']['total_messages']} messages)")
            print(f"   Validate: {'✓' if validation_result['result']['is_valid'] else '✗'} {validation_result['result']['is_valid']}")
            
            # Step 3: Convert
            if validation_result['result']['is_valid']:
                conversion_result = df04_module.process({
                    'operation': 'convert_to_memory_format',
                    'params': {'parsed_data': parse_result['result']}
                })
                
                if conversion_result['status'] == 'success':
                    memory_items = conversion_result['result']
                    print(f"   Convert: ✓ Generated {len(memory_items)} memory items")
                    
                    # Step 4: Export summary
                    summary = {
                        'processing_timestamp': '2024-01-01T10:30:00Z',
                        'source_file': os.path.basename(source_file),
                        'total_messages': len(memory_items),
                        'unique_authors': len(set(item['metadata']['author'] for item in memory_items)),
                        'channels_processed': len(set(item['metadata']['channel'] for item in memory_items)),
                        'items_with_code': sum(1 for item in memory_items if item['metadata']['code_blocks']),
                        'average_message_length': sum(len(item['content']) for item in memory_items) / len(memory_items)
                    }
                    
                    # Save summary
                    summary_file = source_file.replace('.md', '_summary.json')
                    with open(summary_file, 'w') as f:
                        json.dump(summary, f, indent=2)
                    
                    print(f"   Export: ✓ Summary saved to {os.path.basename(summary_file)}")
                    
                    print(f"\n10. Processing summary:")
                    for key, value in summary.items():
                        print(f"    {key}: {value}")
                    
                    # Clean up summary file
                    if os.path.exists(summary_file):
                        os.unlink(summary_file)
    
    finally:
        if os.path.exists(source_file):
            os.unlink(source_file)


def main():
    """Main integration example execution"""
    print("DF-04 Markdown Chat Importer - Integration Examples")
    print("=" * 57)
    
    try:
        # Run integration examples
        example_basic_integration()
        example_database_integration()
        example_pattern_analysis() 
        example_export_and_workflow()
        
        print("\n=== All integration examples completed successfully! ===")
        
    except Exception as e:
        print(f"\nError running integration examples: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()