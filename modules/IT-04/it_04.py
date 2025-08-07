#!/usr/bin/env python3
"""
IT-04 Module - Documentation System
Phoenix Memory System - Auto-Generate Docs from Code
"""

import json
import logging
import os
import re
import ast
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class CodeElement:
    """Represents a code element for documentation"""
    name: str
    type: str  # class, function, method, module
    file_path: str
    line_number: int
    docstring: Optional[str]
    signature: Optional[str]
    parent: Optional[str]
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        data = asdict(self)
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CodeElement':
        """Create CodeElement from dictionary"""
        return cls(**data)


@dataclass
class DocumentationSection:
    """Represents a documentation section"""
    title: str
    content: str
    level: int
    elements: List[CodeElement]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        data = asdict(self)
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DocumentationSection':
        """Create DocumentationSection from dictionary"""
        return cls(**data)


class CodeAnalyzer:
    """Analyzes Python code to extract documentation elements"""
    
    def __init__(self):
        self.elements: List[CodeElement] = []
        self.current_file = ""
    
    def analyze_file(self, file_path: str) -> List[CodeElement]:
        """Analyze a single Python file"""
        self.current_file = file_path
        self.elements = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            self._visit_node(tree, file_path)
            
        except Exception as e:
            logger.error(f"Error analyzing file {file_path}: {e}")
        
        return self.elements
    
    def _visit_node(self, node: ast.AST, file_path: str, parent: Optional[str] = None):
        """Recursively visit AST nodes"""
        if isinstance(node, ast.ClassDef):
            self._analyze_class(node, file_path, parent)
        elif isinstance(node, ast.FunctionDef):
            self._analyze_function(node, file_path, parent)
        elif isinstance(node, ast.Module):
            self._analyze_module(node, file_path)
        
        # Visit child nodes
        for child in ast.iter_child_nodes(node):
            self._visit_node(child, file_path, parent)
    
    def _analyze_class(self, node: ast.ClassDef, file_path: str, parent: Optional[str] = None):
        """Analyze a class definition"""
        docstring = ast.get_docstring(node)
        signature = self._get_class_signature(node)
        
        element = CodeElement(
            name=node.name,
            type="class",
            file_path=file_path,
            line_number=node.lineno,
            docstring=docstring,
            signature=signature,
            parent=parent,
            metadata={
                "bases": [self._get_name(base) for base in node.bases],
                "decorators": [self._get_name(decorator) for decorator in node.decorator_list],
                "methods": len([n for n in node.body if isinstance(n, ast.FunctionDef)])
            }
        )
        
        self.elements.append(element)
        
        # Analyze methods
        for child in node.body:
            if isinstance(child, ast.FunctionDef):
                self._analyze_function(child, file_path, node.name)
    
    def _analyze_function(self, node: ast.FunctionDef, file_path: str, parent: Optional[str] = None):
        """Analyze a function definition"""
        docstring = ast.get_docstring(node)
        signature = self._get_function_signature(node)
        
        element = CodeElement(
            name=node.name,
            type="method" if parent else "function",
            file_path=file_path,
            line_number=node.lineno,
            docstring=docstring,
            signature=signature,
            parent=parent,
            metadata={
                "decorators": [self._get_name(decorator) for decorator in node.decorator_list],
                "arguments": [arg.arg for arg in node.args.args],
                "defaults": len(node.args.defaults),
                "returns": self._get_return_annotation(node)
            }
        )
        
        self.elements.append(element)
    
    def _analyze_module(self, node: ast.Module, file_path: str):
        """Analyze a module"""
        docstring = ast.get_docstring(node)
        
        element = CodeElement(
            name=os.path.basename(file_path),
            type="module",
            file_path=file_path,
            line_number=1,
            docstring=docstring,
            signature=None,
            parent=None,
            metadata={
                "imports": self._get_imports(node),
                "classes": len([n for n in node.body if isinstance(n, ast.ClassDef)]),
                "functions": len([n for n in node.body if isinstance(n, ast.FunctionDef)])
            }
        )
        
        self.elements.append(element)
    
    def _get_class_signature(self, node: ast.ClassDef) -> str:
        """Get class signature"""
        bases = []
        for base in node.bases:
            bases.append(self._get_name(base))
        
        signature = f"class {node.name}"
        if bases:
            signature += f"({', '.join(bases)})"
        
        return signature
    
    def _get_function_signature(self, node: ast.FunctionDef) -> str:
        """Get function signature"""
        args = []
        for arg in node.args.args:
            args.append(arg.arg)
        
        signature = f"def {node.name}({', '.join(args)})"
        
        if node.returns:
            signature += f" -> {self._get_name(node.returns)}"
        
        return signature
    
    def _get_name(self, node: ast.AST) -> str:
        """Get name from AST node"""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return f"{self._get_name(node.value)}.{node.attr}"
        elif isinstance(node, ast.Call):
            return self._get_name(node.func)
        else:
            return str(node)
    
    def _get_return_annotation(self, node: ast.FunctionDef) -> Optional[str]:
        """Get return annotation"""
        if node.returns:
            return self._get_name(node.returns)
        return None
    
    def _get_imports(self, node: ast.Module) -> List[str]:
        """Get import statements"""
        imports = []
        for child in node.body:
            if isinstance(child, ast.Import):
                for alias in child.names:
                    imports.append(f"import {alias.name}")
            elif isinstance(child, ast.ImportFrom):
                module = child.module or ""
                for alias in child.names:
                    imports.append(f"from {module} import {alias.name}")
        return imports


class DocumentationGenerator:
    """Generates documentation from code analysis"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.analyzer = CodeAnalyzer()
        self.templates = self._load_templates()
    
    def _load_templates(self) -> Dict[str, str]:
        """Load documentation templates"""
        return {
            "module_header": """# {module_name}

## Overview

{module_docstring}

## Features

{features_list}

## Classes

{class_sections}

## Functions

{function_sections}

## Usage Examples

{usage_examples}

## API Reference

{api_reference}
""",
            "class_section": """### {class_name}

{class_docstring}

**Signature:** `{signature}`

**Methods:**
{method_list}

**Inheritance:** {inheritance}
""",
            "function_section": """### {function_name}

{function_docstring}

**Signature:** `{signature}`

**Parameters:**
{parameter_list}

**Returns:** {return_type}
""",
            "method_section": """#### {method_name}

{method_docstring}

**Signature:** `{signature}`

**Parameters:**
{parameter_list}

**Returns:** {return_type}
"""
        }
    
    def generate_documentation(self, file_path: str) -> str:
        """Generate documentation for a single file"""
        elements = self.analyzer.analyze_file(file_path)
        
        if not elements:
            return f"# {os.path.basename(file_path)}\n\nNo documentation elements found."
        
        # Group elements by type
        module_elements = [e for e in elements if e.type == "module"]
        class_elements = [e for e in elements if e.type == "class"]
        function_elements = [e for e in elements if e.type == "function"]
        method_elements = [e for e in elements if e.type == "method"]
        
        # Generate sections
        module_section = self._generate_module_section(module_elements[0]) if module_elements else ""
        class_sections = self._generate_class_sections(class_elements, method_elements)
        function_sections = self._generate_function_sections(function_elements)
        api_reference = self._generate_api_reference(elements)
        
        # Combine into final documentation
        doc = self.templates["module_header"].format(
            module_name=os.path.basename(file_path),
            module_docstring=module_section.get("docstring", "No module docstring available."),
            features_list=module_section.get("features", "No features listed."),
            class_sections=class_sections,
            function_sections=function_sections,
            usage_examples=self._generate_usage_examples(elements),
            api_reference=api_reference
        )
        
        return doc
    
    def _generate_module_section(self, module_element: CodeElement) -> Dict[str, str]:
        """Generate module section"""
        docstring = module_element.docstring or "No module documentation available."
        
        # Extract features from docstring
        features = []
        if module_element.docstring:
            lines = module_element.docstring.split('\n')
            for line in lines:
                if line.strip().startswith('-') or line.strip().startswith('*'):
                    features.append(line.strip())
        
        features_text = '\n'.join(features) if features else "No features listed."
        
        return {
            "docstring": docstring,
            "features": features_text
        }
    
    def _generate_class_sections(self, class_elements: List[CodeElement], 
                                method_elements: List[CodeElement]) -> str:
        """Generate class documentation sections"""
        sections = []
        
        for class_elem in class_elements:
            # Find methods for this class
            class_methods = [m for m in method_elements if m.parent == class_elem.name]
            
            # Generate method list
            method_list = []
            for method in class_methods:
                method_list.append(f"- `{method.name}({method.signature or ''})`")
            
            method_text = '\n'.join(method_list) if method_list else "No methods."
            
            # Generate inheritance info
            bases = class_elem.metadata.get("bases", [])
            inheritance = ", ".join(bases) if bases else "No inheritance"
            
            section = self.templates["class_section"].format(
                class_name=class_elem.name,
                class_docstring=class_elem.docstring or "No class documentation available.",
                signature=class_elem.signature or "",
                method_list=method_text,
                inheritance=inheritance
            )
            
            sections.append(section)
        
        return '\n\n'.join(sections) if sections else "No classes found."
    
    def _generate_function_sections(self, function_elements: List[CodeElement]) -> str:
        """Generate function documentation sections"""
        sections = []
        
        for func_elem in function_elements:
            # Generate parameter list
            args = func_elem.metadata.get("arguments", [])
            param_list = []
            for arg in args:
                param_list.append(f"- `{arg}`: Parameter description")
            
            param_text = '\n'.join(param_list) if param_list else "No parameters."
            
            # Get return type
            return_type = func_elem.metadata.get("returns", "None")
            
            section = self.templates["function_section"].format(
                function_name=func_elem.name,
                function_docstring=func_elem.docstring or "No function documentation available.",
                signature=func_elem.signature or "",
                parameter_list=param_text,
                return_type=return_type
            )
            
            sections.append(section)
        
        return '\n\n'.join(sections) if sections else "No functions found."
    
    def _generate_usage_examples(self, elements: List[CodeElement]) -> str:
        """Generate usage examples"""
        examples = []
        
        # Find main classes and functions
        main_elements = [e for e in elements if e.type in ["class", "function"]]
        
        for element in main_elements[:3]:  # Limit to 3 examples
            if element.type == "class":
                example = f"""```python
# Using {element.name}
instance = {element.name}()
# Add usage example here
```"""
            else:
                example = f"""```python
# Using {element.name}
result = {element.name}()
# Add usage example here
```"""
            
            examples.append(example)
        
        return '\n\n'.join(examples) if examples else "No usage examples available."
    
    def _generate_api_reference(self, elements: List[CodeElement]) -> str:
        """Generate API reference"""
        api_ref = []
        
        for element in elements:
            if element.type in ["class", "function"]:
                api_ref.append(f"### {element.name}")
                api_ref.append(f"**Type:** {element.type}")
                api_ref.append(f"**File:** {element.file_path}:{element.line_number}")
                if element.docstring:
                    api_ref.append(f"**Description:** {element.docstring.split('.')[0]}.")
                api_ref.append("")
        
        return '\n'.join(api_ref) if api_ref else "No API reference available."
    
    def generate_project_documentation(self, project_path: str) -> Dict[str, str]:
        """Generate documentation for entire project"""
        docs = {}
        
        for root, dirs, files in os.walk(project_path):
            for file in files:
                if file.endswith('.py'):
                    file_path = os.path.join(root, file)
                    try:
                        doc = self.generate_documentation(file_path)
                        docs[file_path] = doc
                    except Exception as e:
                        logger.error(f"Error generating docs for {file_path}: {e}")
        
        return docs
    
    def generate_summary_report(self, project_path: str) -> Dict[str, Any]:
        """Generate summary report for project"""
        all_elements = []
        
        for root, dirs, files in os.walk(project_path):
            for file in files:
                if file.endswith('.py'):
                    file_path = os.path.join(root, file)
                    try:
                        elements = self.analyzer.analyze_file(file_path)
                        all_elements.extend(elements)
                    except Exception as e:
                        logger.error(f"Error analyzing {file_path}: {e}")
        
        # Generate statistics
        stats = {
            "total_files": len(set(e.file_path for e in all_elements)),
            "total_classes": len([e for e in all_elements if e.type == "class"]),
            "total_functions": len([e for e in all_elements if e.type == "function"]),
            "total_methods": len([e for e in all_elements if e.type == "method"]),
            "total_modules": len([e for e in all_elements if e.type == "module"]),
            "documented_elements": len([e for e in all_elements if e.docstring]),
            "undocumented_elements": len([e for e in all_elements if not e.docstring])
        }
        
        return {
            "statistics": stats,
            "elements": [e.to_dict() for e in all_elements]
        }


def generate_test_data():
    """Generate test data for documentation system"""
    return {
        'sample_files': [
            'modules/DF-01/df_01.py',
            'modules/AI-01/ai_01.py',
            'modules/UI-01/ui_01.py'
        ],
        'sample_elements': [
            'DatabaseSchema',
            'IntegrationHub',
            'PerformanceMonitor',
            'generate_test_data',
            'health_check'
        ]
    }
