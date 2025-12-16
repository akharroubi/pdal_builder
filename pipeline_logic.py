"""
PDAL Pipeline Designer - Pipeline Logic

Handles the conversion of the visual node graph into valid PDAL JSON pipelines.
Includes topological sorting, cycle detection, and pipeline generation.

Author: PDAL Pipeline Designer Team
License: MIT
"""

import json
import networkx as nx
import re
from config import STAGE_DEFS

class PipelineGenerator:
    """
    Handles the conversion of the visual graph into a valid PDAL JSON pipeline.
    Ensures topological sorting and cycle detection.
    """
    
    def __init__(self, graph):
        self.graph = graph

    def get_sorted_nodes(self):
        """
        Returns a list of nodes in topological execution order.
        Raises ValueError if a cycle is detected.
        """
        nx_graph = nx.DiGraph()
        
        all_nodes = self.graph.all_nodes()
        # Filter out Backdrops or other utility nodes that don't have 'pdal_type'
        pdal_nodes = [n for n in all_nodes if n.has_property('pdal_type')]
        
        node_map = {n.id: n for n in pdal_nodes}
        
        for node in pdal_nodes:
            nx_graph.add_node(node.id)
            for port in node.output_ports():
                for connected_port in port.connected_ports():
                    target_node = connected_port.node()
                    # Only connect if target is a valid PDAL node
                    if target_node.has_property('pdal_type'):
                        nx_graph.add_edge(node.id, target_node.id)

        if not terms_are_met(nx_graph):
            raise ValueError("Graph contains infinite loops (cycles). Please fix connections.")
            
        try:
            sorted_ids = list(nx.topological_sort(nx_graph))
        except nx.NetworkXUnfeasible:
             raise ValueError("Graph Cycle Detected! Cannot compute execution order.")

        return [node_map[nid] for nid in sorted_ids if nid in node_map]

    def generate_json(self, batch_mode=False):
        """
        Generates the final PDAL pipeline JSON.
        """
        try:
            sorted_nodes = self.get_sorted_nodes()
        except ValueError as e:
            return None, str(e)

        pipeline_stages = []
        
        for node in sorted_nodes:
            # --- TAG SANITIZATION ---
            raw_tag = node.get_widget('tag').get_value() if node.get_widget('tag') else node.name()
            clean_tag = re.sub(r'[^a-zA-Z0-9_]', '_', raw_tag)
            
            if not clean_tag: clean_tag = "Stage"
            if not clean_tag[0].isalpha(): clean_tag = "Node_" + clean_tag

            pdal_type = node.get_property('pdal_type')
            
            # Basic props
            stage_def = {
                "type": pdal_type,
                "tag": clean_tag
            }

            # Explicit inputs
            if "readers" not in stage_def['type']:
                input_ports = node.input_ports()
                inputs = []
                for p in input_ports:
                    for cp in p.connected_ports():
                        source_node = cp.node()
                        src_raw = source_node.get_widget('tag').get_value() if source_node.get_widget('tag') else source_node.name()
                        src_clean = re.sub(r'[^a-zA-Z0-9_]', '_', src_raw)
                        if not src_clean[0].isalpha(): src_clean = "Node_" + src_clean
                        inputs.append(src_clean)
                
                if inputs:
                    stage_def['inputs'] = inputs

            # --- PARAMETER WHITELISTING & CLEANING ---
            config = STAGE_DEFS.get(pdal_type, {})
            allowed_params = [p['name'] for p in config.get('params', [])]
            
            for param_name in allowed_params:
                if node.has_property(param_name):
                    val = node.get_property(param_name)
                    
                    # Handle Batch Mode
                    if batch_mode and param_name == 'filename':
                        if 'readers' in stage_def['type']:
                            val = "INPUT_FILE" 
                        elif 'writers' in stage_def['type']:
                            val = "OUTPUT_FILE"
                    
                    # IMPORTANT: Do not include empty strings for optional params
                    # PDAL often errors if you send key="" instead of omitting the key
                    if isinstance(val, str) and val.strip() == "":
                        continue
                        
                    # Skip count=0 for readers (0 means "read all" but PDAL interprets as "read 0 points")
                    if param_name == 'count' and val == 0:
                        continue
                        
                    stage_def[param_name] = val

            pipeline_stages.append(stage_def)

        return json.dumps({"pipeline": pipeline_stages}, indent=2), None

def terms_are_met(graph):
    return nx.is_directed_acyclic_graph(graph)