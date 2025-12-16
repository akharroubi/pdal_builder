"""
Smart Connection Linting - Validates node connections based on required dimensions
"""
from config import STAGE_DEFS

# Define which filters require specific dimensions
DIMENSION_REQUIREMENTS = {
    'filters.poisson': ['NormalX', 'NormalY', 'NormalZ'],
    'filters.colorization': ['Red', 'Green', 'Blue'],
    'filters.hag_nn': ['Classification'],
    'filters.range': ['Classification'],  # Often used with classification
}

# Define which filters produce specific dimensions
DIMENSION_PRODUCERS = {
    'filters.normal': ['NormalX', 'NormalY', 'NormalZ'],
    'filters.colorization': ['Red', 'Green', 'Blue'],
    'filters.smrf': ['Classification'],
    'filters.csf': ['Classification'],
    'filters.pmf': ['Classification'],
    'filters.hag_nn': ['HeightAboveGround'],
}

def validate_connection(source_node, target_node):
    """
    Validate if a connection between two nodes is valid.
    Returns (is_valid, error_message, missing_dimensions)
    """
    if not source_node or not target_node:
        return True, None, []
    
    # Get node types
    source_type = source_node.get_property('pdal_type') if source_node.has_property('pdal_type') else None
    target_type = target_node.get_property('pdal_type') if target_node.has_property('pdal_type') else None
    
    if not source_type or not target_type:
        return True, None, []
    
    # Check if target requires specific dimensions
    required_dims = DIMENSION_REQUIREMENTS.get(target_type, [])
    if not required_dims:
        return True, None, []
    
    # Trace back through the pipeline to see if required dimensions are available
    available_dims = get_available_dimensions(source_node)
    
    missing_dims = [dim for dim in required_dims if dim not in available_dims]
    
    if missing_dims:
        error_msg = f"Missing Dimensions: {', '.join(missing_dims)}"
        return False, error_msg, missing_dims
    
    return True, None, []

def get_available_dimensions(node, visited=None):
    """
    Recursively trace back through the pipeline to find all available dimensions.
    """
    if visited is None:
        visited = set()
    
    if node.id in visited:
        return set()
    
    visited.add(node.id)
    
    # Get dimensions produced by this node
    node_type = node.get_property('pdal_type') if node.has_property('pdal_type') else None
    dimensions = set(DIMENSION_PRODUCERS.get(node_type, []))
    
    # Add base dimensions (always available from readers)
    if node_type and 'readers' in node_type:
        dimensions.update(['X', 'Y', 'Z', 'Intensity'])
    
    # Recursively check input nodes
    for input_port in node.input_ports():
        for connected_port in input_port.connected_ports():
            source_node = connected_port.node()
            dimensions.update(get_available_dimensions(source_node, visited))
    
    return dimensions

def get_connection_color(source_node, target_node):
    """
    Get the color for a connection wire based on validation.
    Returns (r, g, b) tuple.
    """
    is_valid, _, _ = validate_connection(source_node, target_node)
    
    if is_valid:
        return (180, 180, 180)  # Default gray
    else:
        return (220, 50, 50)  # Red for invalid
