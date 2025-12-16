"""
Smart Pipeline Suggestions System
Provides intelligent recommendations for next pipeline steps
"""

from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass


@dataclass
class Suggestion:
    """Represents a pipeline suggestion."""
    node_type: str
    reason: str
    confidence: float  # 0.0 to 1.0
    priority: int  # 1 (high) to 3 (low)
    category: str


class SmartSuggestionEngine:
    """
    AI-powered suggestion engine for pipeline construction.
    Analyzes current pipeline state and suggests next logical steps.
    """
    
    def __init__(self):
        # Common workflow patterns
        self.patterns = {
            # After reading
            'readers': [
                ('filters.range', 'Filter noise and outliers', 0.9, 1, 'cleanup'),
                ('filters.assign', 'Assign coordinate system', 0.8, 2, 'preparation'),
                ('filters.reprojection', 'Reproject to target CRS', 0.7, 2, 'preparation'),
            ],
            
            # After noise removal
            'filters.range': [
                ('filters.smrf', 'Classify ground points', 0.9, 1, 'classification'),
                ('filters.outlier', 'Remove statistical outliers', 0.8, 1, 'cleanup'),
                ('filters.elm', 'Remove low points', 0.7, 2, 'cleanup'),
            ],
            
            # After outlier removal
            'filters.outlier': [
                ('filters.smrf', 'Classify ground points', 0.9, 1, 'classification'),
                ('filters.sample', 'Downsample for performance', 0.7, 2, 'optimization'),
            ],
            
            # After ground classification
            'filters.smrf': [
                ('filters.hag', 'Compute height above ground', 0.9, 1, 'analysis'),
                ('filters.range', 'Filter by classification', 0.8, 1, 'filtering'),
                ('filters.dem', 'Create DEM', 0.8, 2, 'output'),
            ],
            
            # After HAG
            'filters.hag': [
                ('filters.range', 'Filter by height', 0.9, 1, 'filtering'),
                ('filters.cluster', 'Cluster objects', 0.7, 2, 'analysis'),
                ('writers.las', 'Write output', 0.8, 1, 'output'),
            ],
            
            # General writer suggestions
            'filters': [
                ('writers.las', 'Save as LAS/LAZ', 0.7, 2, 'output'),
                ('writers.ply', 'Export to PLY', 0.5, 3, 'output'),
            ],
        }
        
        # Complementary filter pairs
        self.complementary = {
            'filters.smrf': ['filters.hag', 'filters.range'],
            'filters.range': ['filters.outlier', 'filters.assign'],
            'filters.outlier': ['filters.range', 'filters.sample'],
            'filters.assign': ['filters.reprojection'],
            'filters.reprojection': ['filters.crop'],
        }
        
        # Required parameters check
        self.critical_parameters = {
            'readers.las': ['filename'],
            'writers.las': ['filename'],
            'filters.reprojection': ['out_srs'],
            'filters.crop': ['bounds'],
        }
    
    def suggest_next_nodes(self, current_node_type: str, pipeline_nodes: List[Dict]) -> List[Suggestion]:
        """
        Suggest next nodes based on current selection.
        
        Args:
            current_node_type: Type of currently selected node (e.g., 'readers.las')
            pipeline_nodes: List of all nodes in current pipeline
            
        Returns:
            List of Suggestion objects, sorted by confidence
        """
        suggestions = []
        
        # Pattern-based suggestions
        category = self._get_node_category(current_node_type)
        if category in self.patterns:
            for node_type, reason, confidence, priority, cat in self.patterns[category]:
                # Check if already exists
                if not self._node_exists(node_type, pipeline_nodes):
                    suggestions.append(Suggestion(node_type, reason, confidence, priority, cat))
        
        # Check for specific node type patterns
        if current_node_type in self.patterns:
            for node_type, reason, confidence, priority, cat in self.patterns[current_node_type]:
                if not self._node_exists(node_type, pipeline_nodes):
                    suggestions.append(Suggestion(node_type, reason, confidence, priority, cat))
        
        # Complementary suggestions
        if current_node_type in self.complementary:
            for comp_type in self.complementary[current_node_type]:
                if not self._node_exists(comp_type, pipeline_nodes):
                    suggestions.append(Suggestion(
                        comp_type,
                        f"Works well after {current_node_type}",
                        0.6,
                        2,
                        'complement'
                    ))
        
        # Check for missing writer
        if not self._has_writer(pipeline_nodes):
            suggestions.append(Suggestion(
                'writers.las',
                'Add writer to save results',
                0.9,
                1,
                'required'
            ))
        
        # Sort by confidence (descending) and priority (ascending)
        suggestions.sort(key=lambda s: (-s.confidence, s.priority))
        
        return suggestions[:5]  # Return top 5
    
    def analyze_pipeline(self, nodes: List[Dict], connections: List[Tuple]) -> List[str]:
        """
        Analyze complete pipeline and provide recommendations.
        
        Args:
            nodes: List of pipeline nodes
            connections: List of (source_id, target_id) tuples
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Check for reader
        if not self._has_reader(nodes):
            recommendations.append("⚠️ Add a reader node to start your pipeline")
        
        # Check for writer
        if not self._has_writer(nodes):
            recommendations.append("💡 Consider adding a writer to save results")
        
        # Check for disconnected nodes
        disconnected = self._find_disconnected(nodes, connections)
        if disconnected:
            recommendations.append(f"⚠️ {len(disconnected)} disconnected node(s) found")
        
        # Check for ground classification workflow
        has_smrf = any(n['type'] == 'filters.smrf' for n in nodes)
        has_hag = any(n['type'] == 'filters.hag' for n in nodes)
        if has_smrf and not has_hag:
            recommendations.append("💡 After SMRF, add HAG filter for height analysis")
        
        # Check for noise removal
        has_reader = self._has_reader(nodes)
        has_outlier = any('outlier' in n['type'] for n in nodes)
        has_range = any(n['type'] == 'filters.range' for n in nodes)
        if has_reader and not (has_outlier or has_range):
            recommendations.append("💡 Consider adding filters.outlier or filters.range for noise removal")
        
        # Check for coordinate system
        has_reprojection = any('reprojection' in n['type'] for n in nodes)
        has_assign = any('assign' in n['type'] for n in nodes)
        if has_reader and not (has_reprojection or has_assign):
            recommendations.append("ℹ️ You may need filters.reprojection or filters.assign for CRS handling")
        
        return recommendations
    
    def suggest_parameters(self, node_type: str, context: Dict) -> Dict[str, any]:
        """
        Suggest parameter values based on context.
        
        Args:
            node_type: Type of node
            context: Context information (file size, point count, etc.)
            
        Returns:
            Dictionary of suggested parameters
        """
        suggestions = {}
        
        # SMRF parameters based on terrain type
        if node_type == 'filters.smrf':
            suggestions = {
                'scalar': 1.25,  # Good default
                'slope': 0.15,   # Moderate terrain
                'threshold': 0.5,
                'window': 18.0,
            }
            
            # Adjust based on point count
            if context.get('point_count', 0) > 10_000_000:
                suggestions['cell'] = 2.0  # Larger cells for big datasets
        
        # Outlier filter parameters
        elif node_type == 'filters.outlier':
            suggestions = {
                'method': 'statistical',
                'mean_k': 8,
                'multiplier': 2.0,
            }
        
        # Range filter for classification
        elif node_type == 'filters.range':
            # Suggest common classification ranges
            suggestions = {
                'limits': 'Classification[2:2]',  # Ground points
            }
        
        # HAG parameters
        elif node_type == 'filters.hag':
            suggestions = {
                'count': 1  # Use classified ground
            }
        
        return suggestions
    
    def _get_node_category(self, node_type: str) -> str:
        """Extract category from node type (e.g., 'readers' from 'readers.las')."""
        return node_type.split('.')[0] if '.' in node_type else node_type
    
    def _node_exists(self, node_type: str, nodes: List[Dict]) -> bool:
        """Check if node type already exists in pipeline."""
        return any(n.get('type', '').endswith(node_type) for n in nodes)
    
    def _has_reader(self, nodes: List[Dict]) -> bool:
        """Check if pipeline has a reader node."""
        return any('readers' in n.get('type', '').lower() for n in nodes)
    
    def _has_writer(self, nodes: List[Dict]) -> bool:
        """Check if pipeline has a writer node."""
        return any('writers' in n.get('type', '').lower() for n in nodes)
    
    def _find_disconnected(self, nodes: List[Dict], connections: List[Tuple]) -> List[str]:
        """Find disconnected nodes."""
        if not nodes:
            return []
        
        connected_ids = set()
        for src, dst in connections:
            connected_ids.add(src)
            connected_ids.add(dst)
        
        all_ids = {n.get('id') for n in nodes if n.get('id')}
        disconnected = all_ids - connected_ids
        
        # Exclude single reader/writer scenarios
        if len(nodes) <= 1:
            return []
        
        return list(disconnected)


def get_suggestion_color(category: str) -> str:
    """Get color for suggestion category."""
    colors = {
        'cleanup': '#f59e0b',      # amber
        'preparation': '#3b82f6',   # blue
        'classification': '#10b981', # green
        'analysis': '#8b5cf6',      # purple
        'optimization': '#6366f1',  # indigo
        'output': '#ef4444',        # red
        'complement': '#06b6d4',    # cyan
        'required': '#f97316',      # orange
    }
    return colors.get(category, '#6b7280')  # gray default


def format_suggestion(suggestion: Suggestion) -> str:
    """Format suggestion for display."""
    confidence_stars = '⭐' * int(suggestion.confidence * 5)
    priority_badge = ['🔥', '💡', 'ℹ️'][suggestion.priority - 1]
    
    return f"{priority_badge} {suggestion.node_type}\n   {suggestion.reason} {confidence_stars}"
