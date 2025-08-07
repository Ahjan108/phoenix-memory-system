#!/usr/bin/env python3
"""
IT-04 Example 3: Advanced Documentation Features
Demonstrates advanced features like templates, custom formats, and integration.
"""

import tempfile
import os
import sys
import json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from module import Module


def main():
    """Example 3: Advanced documentation features"""
    print("🚀 IT-04 Example 3: Advanced Documentation Features")
    print("=" * 60)
    
    # Initialize the module
    module = Module()
    print(f"✅ Module initialized: {module.name} v{module.version}")
    
    # Test custom template processing
    print("\n🎨 Testing custom template processing...")
    
    custom_template = '''# {{ project.name }} Documentation
    
Version: {{ project.version }}
Generated: {{ timestamp }}

## Overview
{{ project.description }}

## Modules
{% for module in modules %}
### {{ module.name }}
{{ module.description }}

**Classes:** {{ module.classes|length }}
**Functions:** {{ module.functions|length }}
**Coverage:** {{ module.coverage }}%

{% for class in module.classes %}
#### {{ class.name }}
{{ class.description }}

Methods:
{% for method in class.methods %}
- `{{ method.name }}({{ method.signature }})`: {{ method.description }}
{% endfor %}
{% endfor %}

{% endfor %}

## Statistics
- Total Classes: {{ stats.total_classes }}
- Total Functions: {{ stats.total_functions }}
- Overall Coverage: {{ stats.coverage }}%
'''
    
    template_data = {
        "project": {
            "name": "Advanced Documentation Example",
            "version": "1.0.0",
            "description": "This project demonstrates advanced documentation features."
        },
        "timestamp": "2023-12-25T10:30:00Z",
        "modules": [
            {
                "name": "core",
                "description": "Core functionality module",
                "coverage": 95,
                "classes": [
                    {
                        "name": "CoreProcessor",
                        "description": "Main processing class",
                        "methods": [
                            {
                                "name": "process",
                                "signature": "self, data: List[Dict]",
                                "description": "Process input data"
                            },
                            {
                                "name": "validate",
                                "signature": "self, item: Dict",
                                "description": "Validate single item"
                            }
                        ]
                    }
                ],
                "functions": [
                    {"name": "helper_function", "description": "Helper utility"}
                ]
            }
        ],
        "stats": {
            "total_classes": 1,
            "total_functions": 1,
            "coverage": 95
        }
    }
    
    result = module.process({
        "operation": "process_template",
        "params": {
            "template_content": custom_template,
            "variables": template_data
        }
    })
    
    if result["status"] == "success":
        rendered_doc = result["result"]
        print("✅ Custom template processed successfully!")
        print(f"📄 Generated {len(rendered_doc.split('\\n'))} lines of documentation")
        print("📋 Template includes: project info, modules, classes, statistics")
    
    # Test advanced format generation
    print("\n📊 Testing advanced format generation...")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create a complex module for testing
        complex_module = os.path.join(temp_dir, 'advanced_module.py')
        with open(complex_module, 'w') as f:
            f.write('''
"""Advanced module with complex features."""

from typing import Union, Optional, List, Dict, Any, Callable
from abc import ABC, abstractmethod
import asyncio
from dataclasses import dataclass
from enum import Enum

class ProcessingMode(Enum):
    """Processing mode enumeration."""
    SYNC = "synchronous"
    ASYNC = "asynchronous"
    BATCH = "batch"

@dataclass
class ProcessingConfig:
    """Configuration for processing operations."""
    mode: ProcessingMode
    batch_size: int = 100
    timeout: float = 30.0
    retry_count: int = 3

class ProcessorInterface(ABC):
    """Abstract interface for all processors."""
    
    @abstractmethod
    def process(self, data: Any) -> Any:
        """Process data according to implementation."""
        pass
    
    @abstractmethod
    async def process_async(self, data: Any) -> Any:
        """Asynchronously process data."""
        pass

class AdvancedProcessor(ProcessorInterface):
    """Advanced data processor with multiple processing modes."""
    
    def __init__(self, config: ProcessingConfig):
        """Initialize with configuration."""
        self.config = config
        self._handlers: Dict[str, Callable] = {}
        self._metrics = {"processed": 0, "errors": 0}
    
    def register_handler(self, name: str, handler: Callable[[Any], Any]) -> None:
        """Register a custom processing handler.
        
        Args:
            name: Unique name for the handler
            handler: Callable that processes data
            
        Raises:
            ValueError: If handler name already exists
        """
        if name in self._handlers:
            raise ValueError(f"Handler '{name}' already registered")
        self._handlers[name] = handler
    
    def process(self, data: Any) -> Any:
        """Process data synchronously."""
        try:
            if self.config.mode == ProcessingMode.BATCH:
                return self._process_batch(data)
            else:
                return self._process_single(data)
        except Exception as e:
            self._metrics["errors"] += 1
            raise
        finally:
            self._metrics["processed"] += 1
    
    async def process_async(self, data: Any) -> Any:
        """Process data asynchronously."""
        await asyncio.sleep(0.01)  # Simulate async work
        return self.process(data)
    
    def _process_single(self, data: Any) -> Any:
        """Process a single item."""
        return {"processed": data, "timestamp": "2023-12-25T10:30:00Z"}
    
    def _process_batch(self, data: List[Any]) -> List[Any]:
        """Process data in batches."""
        batch_size = self.config.batch_size
        results = []
        
        for i in range(0, len(data), batch_size):
            batch = data[i:i + batch_size]
            batch_results = [self._process_single(item) for item in batch]
            results.extend(batch_results)
        
        return results
    
    @property
    def metrics(self) -> Dict[str, int]:
        """Get processing metrics."""
        return self._metrics.copy()

def create_processor(mode: ProcessingMode = ProcessingMode.SYNC) -> AdvancedProcessor:
    """Factory function for creating processors."""
    config = ProcessingConfig(mode=mode)
    return AdvancedProcessor(config)
''')
        
        # Generate documentation with advanced options
        formats = ["markdown", "html", "json", "rst"]
        
        for fmt in formats:
            result = module.process({
                "operation": "generate_api_docs",
                "params": {
                    "source_path": temp_dir,
                    "output_format": fmt,
                    "include_private": True,
                    "include_source_links": True,
                    "include_inheritance": True,
                    "include_type_hints": True,
                    "generate_toc": True
                }
            })
            
            if result["status"] == "success":
                docs = result["result"]
                print(f"   ✅ {fmt.upper()}: Generated with inheritance tree and type hints")
        
        # Test documentation analysis
        print("\n🔍 Performing advanced documentation analysis...")
        
        result = module.process({
            "operation": "analyze_documentation",
            "params": {
                "source_path": temp_dir,
                "analysis_depth": "deep",
                "include_complexity": True,
                "include_dependencies": True,
                "check_best_practices": True
            }
        })
        
        if result["status"] == "success":
            analysis = result["result"]
            print("✅ Advanced analysis completed!")
            print(f"   🧮 Complexity analysis: {len(analysis.get('complexity_metrics', []))} metrics")
            print(f"   🔗 Dependency analysis: {len(analysis.get('dependencies', []))} dependencies")
            print(f"   ✅ Best practices score: {analysis.get('best_practices_score', 0):.1f}/10")
            print(f"   📋 Recommendations: {len(analysis.get('recommendations', []))}")
            
            # Show complexity metrics
            if analysis.get('complexity_metrics'):
                print(f"   📊 Complexity breakdown:")
                for metric in analysis['complexity_metrics'][:3]:
                    print(f"      - {metric['name']}: {metric['value']} ({metric['rating']})")
        
        # Test interactive documentation generation
        print("\n🎯 Generating interactive documentation...")
        
        result = module.process({
            "operation": "generate_interactive_docs",
            "params": {
                "source_path": temp_dir,
                "include_search": True,
                "include_examples": True,
                "generate_playground": True,
                "theme": "dark"
            }
        })
        
        if result["status"] == "success":
            interactive_docs = result["result"]
            print("✅ Interactive documentation generated!")
            print(f"   🔍 Search functionality: {'✅' if interactive_docs.get('has_search') else '❌'}")
            print(f"   🎮 Code playground: {'✅' if interactive_docs.get('has_playground') else '❌'}")
            print(f"   📱 Responsive design: {'✅' if interactive_docs.get('is_responsive') else '❌'}")
            print(f"   🎨 Theme: {interactive_docs.get('theme', 'default')}")
        
        # Test documentation versioning
        print("\n📚 Testing documentation versioning...")
        
        result = module.process({
            "operation": "create_version",
            "params": {
                "docs_path": temp_dir,
                "version": "1.0.0",
                "changelog": ["Initial release", "Added advanced processor", "Improved documentation"]
            }
        })
        
        if result["status"] == "success":
            version_info = result["result"]
            print("✅ Documentation version created!")
            print(f"   📌 Version: {version_info['version']}")
            print(f"   📅 Created: {version_info['created_at']}")
            print(f"   📝 Changes: {len(version_info['changelog'])} items")
        
        # Test documentation deployment
        print("\n🚀 Testing documentation deployment simulation...")
        
        result = module.process({
            "operation": "prepare_deployment",
            "params": {
                "docs_path": temp_dir,
                "deployment_target": "github_pages",
                "custom_domain": "docs.example.com",
                "include_analytics": True
            }
        })
        
        if result["status"] == "success":
            deployment = result["result"]
            print("✅ Deployment package prepared!")
            print(f"   🎯 Target: {deployment['target']}")
            print(f"   📊 Analytics: {'✅' if deployment.get('has_analytics') else '❌'}")
            print(f"   🌐 Custom domain: {deployment.get('custom_domain', 'Not set')}")
            print(f"   📦 Package size: {deployment.get('package_size', 'Unknown')}")
        
        # Test quality assurance
        print("\n🛡️ Running documentation quality assurance...")
        
        result = module.process({
            "operation": "quality_check",
            "params": {
                "docs_path": temp_dir,
                "check_links": True,
                "check_spelling": True,
                "check_accessibility": True,
                "check_performance": True
            }
        })
        
        if result["status"] == "success":
            qa_results = result["result"]
            print("✅ Quality assurance completed!")
            print(f"   🔗 Link check: {qa_results.get('links_status', 'Unknown')}")
            print(f"   📝 Spelling: {qa_results.get('spelling_errors', 0)} errors found")
            print(f"   ♿ Accessibility score: {qa_results.get('accessibility_score', 0):.1f}/10")
            print(f"   ⚡ Performance score: {qa_results.get('performance_score', 0):.1f}/10")
            print(f"   🏆 Overall quality: {qa_results.get('overall_score', 0):.1f}/10")
    
    # Test integration with external tools
    print("\n🔌 Testing external tool integration...")
    
    integrations = ["sphinx", "mkdocs", "gitbook", "confluence"]
    
    for tool in integrations:
        result = module.process({
            "operation": "export_for_tool",
            "params": {
                "tool": tool,
                "source_docs": "generated_docs",
                "include_config": True
            }
        })
        
        if result["status"] == "success":
            export_info = result["result"]
            print(f"   ✅ {tool.title()}: Export ready ({export_info.get('file_count', 0)} files)")
    
    print("\n📈 Final documentation statistics...")
    
    result = module.process({
        "operation": "get_global_stats"
    })
    
    if result["status"] == "success":
        stats = result["result"]
        print("✅ Global documentation statistics:")
        print(f"   📊 Sessions processed: {stats.get('sessions_processed', 0)}")
        print(f"   📄 Documents generated: {stats.get('documents_generated', 0)}")
        print(f"   🎯 Average quality score: {stats.get('avg_quality_score', 0):.2f}")
        print(f"   ⚡ Processing time saved: {stats.get('time_saved_minutes', 0)} minutes")
    
    print("\n" + "=" * 60)
    print("✅ Example 3 completed successfully!")
    print("🎓 Advanced documentation features demonstrated!")


if __name__ == "__main__":
    main()