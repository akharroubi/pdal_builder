"""
Pipeline Validation System
Pre-execution validation with connection checks, parameter validation, and warnings.
"""

import os
import json
from typing import List, Dict, Tuple, Optional, Any
from pathlib import Path
from config import STAGE_DEFS


class ValidationIssue:
    """Represents a validation issue."""
    
    SEVERITY_ERROR = "error"
    SEVERITY_WARNING = "warning"
    SEVERITY_INFO = "info"
    
    def __init__(self, severity: str, message: str, node_id: str = None, 
                 parameter: str = None, details: Dict = None):
        self.severity = severity
        self.message = message
        self.node_id = node_id
        self.parameter = parameter
        self.details = details or {}
    
    def __str__(self):
        prefix = "❌" if self.severity == "error" else "⚠" if self.severity == "warning" else "ℹ"
        node_info = f" [Node: {self.node_id}]" if self.node_id else ""
        param_info = f" [{self.parameter}]" if self.parameter else ""
        return f"{prefix} {self.severity.upper()}{node_info}{param_info}: {self.message}"
    
    def is_blocking(self) -> bool:
        """Check if this issue blocks pipeline execution."""
        return self.severity == self.SEVERITY_ERROR


class PipelineValidationEngine:
    """Validates pipeline structure, connections, and parameters."""
    
    def __init__(self):
        self.issues: List[ValidationIssue] = []
        self.stage_defs = STAGE_DEFS
    
    def validate_pipeline(self, nodes: List[Dict], connections: List[Tuple]) -> List[ValidationIssue]:
        """
        Comprehensive pipeline validation.
        
        Args:
            nodes: List of node dictionaries with id, type, properties
            connections: List of (source_node_id, target_node_id) tuples
        
        Returns:
            List of ValidationIssue objects
        """
        self.issues = []
        
        # Basic structure validation
        self._validate_structure(nodes, connections)
        
        # Node validation
        for node in nodes:
            self._validate_node(node, nodes, connections)
        
        # Connection validation
        self._validate_connections(nodes, connections)
        
        # Flow validation
        self._validate_flow(nodes, connections)
        
        return self.issues
    
    def _add_issue(self, severity: str, message: str, node_id: str = None, 
                   parameter: str = None, details: Dict = None):
        """Add a validation issue."""
        issue = ValidationIssue(severity, message, node_id, parameter, details)
        self.issues.append(issue)
    
    # ==================== Structure Validation ====================
    
    def _validate_structure(self, nodes: List[Dict], connections: List[Tuple]):
        """Validate basic pipeline structure."""
        
        # Check if pipeline has nodes
        if not nodes:
            self._add_issue(
                ValidationIssue.SEVERITY_ERROR,
                "Pipeline is empty. Add at least one reader and one writer."
            )
            return
        
        # Check for readers
        readers = [n for n in nodes if 'readers.' in n.get('type', '').lower()]
        if not readers:
            self._add_issue(
                ValidationIssue.SEVERITY_ERROR,
                "Pipeline must have at least one reader node."
            )
        
        # Check for writers
        writers = [n for n in nodes if 'writers.' in n.get('type', '').lower()]
        if not writers:
            self._add_issue(
                ValidationIssue.SEVERITY_WARNING,
                "Pipeline has no writer nodes. Results will not be saved.",
                details={'suggestion': 'Add a writer node (LAS, GDAL, PLY, etc.)'}
            )
        
        # Check for orphaned nodes (no connections)
        if len(nodes) > 1 and not connections:
            self._add_issue(
                ValidationIssue.SEVERITY_ERROR,
                "Nodes are not connected. Connect nodes to form a pipeline."
            )
    
    # ==================== Node Validation ====================
    
    def _validate_node(self, node: Dict, all_nodes: List[Dict], connections: List[Tuple]):
        """Validate a single node."""
        node_id = node.get('id', 'unknown')
        node_type = node.get('type', '')
        properties = node.get('properties', {})
        
        # Get stage definition
        stage_key = self._get_stage_key(node_type)
        if not stage_key or stage_key not in self.stage_defs:
            self._add_issue(
                ValidationIssue.SEVERITY_ERROR,
                f"Unknown node type: {node_type}",
                node_id=node_id
            )
            return
        
        stage_def = self.stage_defs[stage_key]
        
        # Validate parameters
        self._validate_parameters(node_id, stage_key, stage_def, properties)
        
        # Validate file paths
        self._validate_file_paths(node_id, node_type, properties)
    
    def _get_stage_key(self, node_type: str) -> Optional[str]:
        """Convert node type to stage definition key."""
        # Node type format: "Readers.ReadersLasNode" -> "readers.las"
        parts = node_type.lower().split('.')
        if len(parts) >= 2:
            category = parts[0]  # readers, filters, writers
            name = parts[1].replace(category, '').replace('node', '')
            return f"{category}.{name}"
        return None
    
    def _validate_parameters(self, node_id: str, stage_key: str, 
                           stage_def: Dict, properties: Dict):
        """Validate node parameters."""
        params_def = stage_def.get('params', [])
        
        for param_def in params_def:
            param_name = param_def['name']
            param_value = properties.get(param_name)
            
            # Check required parameters
            if param_def.get('required', False) and not param_value:
                self._add_issue(
                    ValidationIssue.SEVERITY_ERROR,
                    f"Required parameter '{param_name}' is missing or empty",
                    node_id=node_id,
                    parameter=param_name
                )
                continue
            
            if param_value is None or param_value == '':
                continue
            
            # Type-specific validation
            param_type = param_def.get('type', 'str')
            
            if param_type == 'int':
                self._validate_int_parameter(node_id, param_name, param_value, param_def)
            elif param_type == 'float':
                self._validate_float_parameter(node_id, param_name, param_value, param_def)
            elif param_type == 'bool':
                self._validate_bool_parameter(node_id, param_name, param_value)
            elif param_type == 'select':
                self._validate_select_parameter(node_id, param_name, param_value, param_def)
            elif param_type == 'file':
                # File validation done separately
                pass
    
    def _validate_int_parameter(self, node_id: str, param_name: str, 
                               value: Any, param_def: Dict):
        """Validate integer parameter."""
        try:
            int_value = int(value)
            
            # Check min/max
            if 'min' in param_def and int_value < param_def['min']:
                self._add_issue(
                    ValidationIssue.SEVERITY_WARNING,
                    f"Parameter '{param_name}' value {int_value} is below minimum {param_def['min']}",
                    node_id=node_id,
                    parameter=param_name
                )
            
            if 'max' in param_def and int_value > param_def['max']:
                self._add_issue(
                    ValidationIssue.SEVERITY_WARNING,
                    f"Parameter '{param_name}' value {int_value} exceeds maximum {param_def['max']}",
                    node_id=node_id,
                    parameter=param_name
                )
        except (ValueError, TypeError):
            self._add_issue(
                ValidationIssue.SEVERITY_ERROR,
                f"Parameter '{param_name}' must be an integer, got: {value}",
                node_id=node_id,
                parameter=param_name
            )
    
    def _validate_float_parameter(self, node_id: str, param_name: str, 
                                 value: Any, param_def: Dict):
        """Validate float parameter."""
        try:
            float_value = float(value)
            
            # Check min/max
            if 'min' in param_def and float_value < param_def['min']:
                self._add_issue(
                    ValidationIssue.SEVERITY_WARNING,
                    f"Parameter '{param_name}' value {float_value} is below minimum {param_def['min']}",
                    node_id=node_id,
                    parameter=param_name
                )
            
            if 'max' in param_def and float_value > param_def['max']:
                self._add_issue(
                    ValidationIssue.SEVERITY_WARNING,
                    f"Parameter '{param_name}' value {float_value} exceeds maximum {param_def['max']}",
                    node_id=node_id,
                    parameter=param_name
                )
        except (ValueError, TypeError):
            self._add_issue(
                ValidationIssue.SEVERITY_ERROR,
                f"Parameter '{param_name}' must be a number, got: {value}",
                node_id=node_id,
                parameter=param_name
            )
    
    def _validate_bool_parameter(self, node_id: str, param_name: str, value: Any):
        """Validate boolean parameter."""
        if not isinstance(value, bool):
            self._add_issue(
                ValidationIssue.SEVERITY_WARNING,
                f"Parameter '{param_name}' should be boolean (true/false)",
                node_id=node_id,
                parameter=param_name
            )
    
    def _validate_select_parameter(self, node_id: str, param_name: str, 
                                  value: Any, param_def: Dict):
        """Validate select parameter."""
        items = param_def.get('items', [])
        if value not in items:
            self._add_issue(
                ValidationIssue.SEVERITY_ERROR,
                f"Parameter '{param_name}' has invalid value '{value}'. Must be one of: {', '.join(items)}",
                node_id=node_id,
                parameter=param_name
            )
    
    def _validate_file_paths(self, node_id: str, node_type: str, properties: Dict):
        """Validate file paths in node properties."""
        
        # Input files (readers)
        if 'readers.' in node_type.lower():
            filename = properties.get('filename', '')
            if filename:
                if not os.path.exists(filename):
                    self._add_issue(
                        ValidationIssue.SEVERITY_ERROR,
                        f"Input file does not exist: {filename}",
                        node_id=node_id,
                        parameter='filename'
                    )
                elif not os.path.isfile(filename):
                    self._add_issue(
                        ValidationIssue.SEVERITY_ERROR,
                        f"Path is not a file: {filename}",
                        node_id=node_id,
                        parameter='filename'
                    )
        
        # Output files (writers)
        elif 'writers.' in node_type.lower():
            filename = properties.get('filename', '')
            if filename:
                # Check if output directory exists
                output_dir = os.path.dirname(filename)
                if output_dir and not os.path.exists(output_dir):
                    self._add_issue(
                        ValidationIssue.SEVERITY_ERROR,
                        f"Output directory does not exist: {output_dir}",
                        node_id=node_id,
                        parameter='filename',
                        details={'suggestion': 'Create the directory before running'}
                    )
                elif output_dir and not os.access(output_dir, os.W_OK):
                    self._add_issue(
                        ValidationIssue.SEVERITY_ERROR,
                        f"Output directory is not writable: {output_dir}",
                        node_id=node_id,
                        parameter='filename'
                    )
                
                # Warn if file exists
                if os.path.exists(filename):
                    self._add_issue(
                        ValidationIssue.SEVERITY_WARNING,
                        f"Output file already exists and will be overwritten: {filename}",
                        node_id=node_id,
                        parameter='filename'
                    )
        
        # Reference files (shapefile, raster, etc.)
        for key, value in properties.items():
            if key in ['raster', 'ogr', 'shapefile', 'polygon_file'] and value:
                if not os.path.exists(value):
                    self._add_issue(
                        ValidationIssue.SEVERITY_ERROR,
                        f"Reference file does not exist: {value}",
                        node_id=node_id,
                        parameter=key
                    )
    
    # ==================== Connection Validation ====================
    
    def _validate_connections(self, nodes: List[Dict], connections: List[Tuple]):
        """Validate pipeline connections."""
        
        node_ids = {n['id'] for n in nodes}
        
        for source_id, target_id in connections:
            # Check if nodes exist
            if source_id not in node_ids:
                self._add_issue(
                    ValidationIssue.SEVERITY_ERROR,
                    f"Connection references non-existent source node: {source_id}"
                )
            
            if target_id not in node_ids:
                self._add_issue(
                    ValidationIssue.SEVERITY_ERROR,
                    f"Connection references non-existent target node: {target_id}"
                )
        
        # Check for circular dependencies
        if self._has_circular_dependency(nodes, connections):
            self._add_issue(
                ValidationIssue.SEVERITY_ERROR,
                "Pipeline has circular dependency. Connections form a loop."
            )
        
        # Check for disconnected nodes
        self._check_disconnected_nodes(nodes, connections)
    
    def _has_circular_dependency(self, nodes: List[Dict], connections: List[Tuple]) -> bool:
        """Check for circular dependencies using DFS."""
        # Build adjacency list
        graph = {n['id']: [] for n in nodes}
        for source, target in connections:
            if source in graph:
                graph[source].append(target)
        
        visited = set()
        rec_stack = set()
        
        def dfs(node_id):
            visited.add(node_id)
            rec_stack.add(node_id)
            
            for neighbor in graph.get(node_id, []):
                if neighbor not in visited:
                    if dfs(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
            
            rec_stack.remove(node_id)
            return False
        
        for node in nodes:
            node_id = node['id']
            if node_id not in visited:
                if dfs(node_id):
                    return True
        
        return False
    
    def _check_disconnected_nodes(self, nodes: List[Dict], connections: List[Tuple]):
        """Check for nodes that are not connected to the main flow."""
        if len(nodes) <= 1:
            return
        
        # Build connectivity map
        connected_nodes = set()
        for source, target in connections:
            connected_nodes.add(source)
            connected_nodes.add(target)
        
        # Find disconnected nodes
        for node in nodes:
            node_id = node['id']
            if node_id not in connected_nodes:
                self._add_issue(
                    ValidationIssue.SEVERITY_WARNING,
                    f"Node '{node_id}' is not connected to the pipeline",
                    node_id=node_id,
                    details={'suggestion': 'Connect this node or remove it'}
                )
    
    # ==================== Flow Validation ====================
    
    def _validate_flow(self, nodes: List[Dict], connections: List[Tuple]):
        """Validate pipeline data flow."""
        
        # Check reader -> filter -> writer flow
        readers = [n['id'] for n in nodes if 'readers.' in n.get('type', '').lower()]
        writers = [n['id'] for n in nodes if 'writers.' in n.get('type', '').lower()]
        
        # Check if writers are reachable from readers
        for writer_id in writers:
            if not self._is_reachable(readers, writer_id, connections):
                self._add_issue(
                    ValidationIssue.SEVERITY_WARNING,
                    f"Writer node '{writer_id}' may not receive data from any reader",
                    node_id=writer_id,
                    details={'suggestion': 'Ensure there is a path from a reader to this writer'}
                )
    
    def _is_reachable(self, sources: List[str], target: str, 
                     connections: List[Tuple]) -> bool:
        """Check if target is reachable from any source."""
        # Build adjacency list
        graph = {}
        for source, dest in connections:
            if source not in graph:
                graph[source] = []
            graph[source].append(dest)
        
        # BFS from each source
        for source in sources:
            visited = set()
            queue = [source]
            
            while queue:
                node = queue.pop(0)
                if node == target:
                    return True
                
                if node in visited:
                    continue
                
                visited.add(node)
                queue.extend(graph.get(node, []))
        
        return False
    
    # ==================== Report Generation ====================
    
    def get_validation_report(self) -> Dict:
        """Generate a validation report."""
        errors = [i for i in self.issues if i.severity == ValidationIssue.SEVERITY_ERROR]
        warnings = [i for i in self.issues if i.severity == ValidationIssue.SEVERITY_WARNING]
        info = [i for i in self.issues if i.severity == ValidationIssue.SEVERITY_INFO]
        
        return {
            'is_valid': len(errors) == 0,
            'can_run': len(errors) == 0,
            'total_issues': len(self.issues),
            'errors': len(errors),
            'warnings': len(warnings),
            'info': len(info),
            'issues': self.issues,
            'summary': self._generate_summary(errors, warnings, info)
        }
    
    def _generate_summary(self, errors: List, warnings: List, info: List) -> str:
        """Generate a human-readable summary."""
        if not errors and not warnings:
            return "✓ Pipeline validation passed. Ready to execute."
        
        parts = []
        if errors:
            parts.append(f"❌ {len(errors)} error(s) found - pipeline cannot run")
        if warnings:
            parts.append(f"⚠ {len(warnings)} warning(s) - review before running")
        if info:
            parts.append(f"ℹ {len(info)} info message(s)")
        
        return " | ".join(parts)


# Quick validation function
def quick_validate(nodes: List[Dict], connections: List[Tuple]) -> Tuple[bool, List[ValidationIssue]]:
    """
    Quick validation function.
    
    Returns:
        (is_valid, issues) tuple
    """
    validator = PipelineValidationEngine()
    issues = validator.validate_pipeline(nodes, connections)
    
    # Check for blocking errors
    is_valid = not any(issue.is_blocking() for issue in issues)
    
    return is_valid, issues
