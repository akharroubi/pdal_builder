from NodeGraphQt import BaseNode
from NodeGraphQt.nodes.backdrop_node import BackdropNode
from NodeGraphQt.constants import NodePropWidgetEnum
from config import STAGE_DEFS

def create_node_class(node_type_id, definition):
    class PdalDynamicNode(BaseNode):
        __identifier__ = definition['category']
        NODE_NAME = definition['label']

        def __init__(self):
            super(PdalDynamicNode, self).__init__()
            self.add_text_input('tag', 'Tag (ID)', text=self.id)
            
            if definition['category'] != 'Readers':
                self.add_input('in', color=(180, 180, 180))
            
            if definition['category'] != 'Writers':
                self.add_output('out', color=(180, 180, 180))
            
            # Default Color
            self.default_color = definition.get('color', (100, 100, 100))
            self.set_color(*self.default_color)

            self.create_property('pdal_type', node_type_id)
            
            # For parameters from config
            for param in definition.get('params', []):
                if not self.has_property(param['name']):
                    self.create_property(param['name'], param['default'])
            
        def set_status(self, status):
            """
            Update visual style based on execution status.
            status: 'idle', 'running', 'success', 'error'
            """
            if status == 'idle':
                self.set_color(*self.default_color)
            elif status == 'running':
                self.set_color(255, 200, 0) # Yellow
            elif status == 'success':
                self.set_color(0, 200, 0)   # Green
            elif status == 'error':
                self.set_color(200, 0, 0)   # Red
        
    unique_class_name = node_type_id.replace('.', '_').title().replace('_', '') + 'Node'
    PdalDynamicNode.__name__ = unique_class_name
    
    return PdalDynamicNode

class PdalBackdropNode(BackdropNode):
    __identifier__ = 'Layout'
    NODE_NAME = 'Backdrop'

def register_pdal_nodes(graph):
    graph.register_node(PdalBackdropNode)
    for node_type, defs in STAGE_DEFS.items():
        NodeClass = create_node_class(node_type, defs)
        graph.register_node(NodeClass)