"""
Template Usage Tracking System
Tracks which templates are used most frequently and sorts them accordingly
"""

import json
from pathlib import Path
from datetime import datetime


class TemplateUsageTracker:
    """Tracks template usage and provides sorted templates."""
    
    def __init__(self):
        self.config_file = Path.home() / '.pdal_pipeline_builder' / 'template_usage.json'
        self.config_file.parent.mkdir(exist_ok=True)
        self.usage_data = self.load_usage_data()
    
    def load_usage_data(self):
        """Load template usage data."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        
        return {
            'templates': {},  # template_name: {'count': 0, 'last_used': None}
            'total_uses': 0
        }
    
    def save_usage_data(self):
        """Save template usage data."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.usage_data, f, indent=2)
        except:
            pass
    
    def record_usage(self, template_name):
        """Record that a template was used."""
        if template_name not in self.usage_data['templates']:
            self.usage_data['templates'][template_name] = {
                'count': 0,
                'last_used': None
            }
        
        self.usage_data['templates'][template_name]['count'] += 1
        self.usage_data['templates'][template_name]['last_used'] = datetime.now().isoformat()
        self.usage_data['total_uses'] += 1
        
        self.save_usage_data()
    
    def get_usage_count(self, template_name):
        """Get usage count for a template."""
        if template_name in self.usage_data['templates']:
            return self.usage_data['templates'][template_name]['count']
        return 0
    
    def sort_templates(self, templates):
        """
        Sort templates by usage frequency (most used first).
        
        Args:
            templates: List of template dictionaries
            
        Returns:
            Sorted list of templates
        """
        def get_sort_key(template):
            # Primary sort: usage count (descending)
            count = self.get_usage_count(template['name'])
            
            # Secondary sort: last used (most recent first)
            last_used = None
            if template['name'] in self.usage_data['templates']:
                last_used_str = self.usage_data['templates'][template['name']].get('last_used')
                if last_used_str:
                    try:
                        last_used = datetime.fromisoformat(last_used_str)
                    except:
                        pass
            
            # Return tuple: (-count, -timestamp) for descending order
            timestamp = last_used.timestamp() if last_used else 0
            return (-count, -timestamp)
        
        return sorted(templates, key=get_sort_key)
    
    def get_most_used_templates(self, templates, limit=5):
        """Get the most frequently used templates."""
        sorted_templates = self.sort_templates(templates)
        return sorted_templates[:limit]
    
    def reset_usage_data(self):
        """Reset all usage data."""
        self.usage_data = {
            'templates': {},
            'total_uses': 0
        }
        self.save_usage_data()
