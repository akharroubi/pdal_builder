# Parameter Organization System
# Categorizes parameters as 'basic' (commonly used) or 'advanced' (specialized)
# This allows the UI to show only essential parameters by default

PARAMETER_PRIORITY = {
    # Readers
    'readers.las': {
        'basic': ['filename'],
        'advanced': ['spatialreference', 'nosrs', 'compression', 'count', 'use_eb_vlr']
    },
    'readers.copc': {
        'basic': ['filename', 'resolution'],
        'advanced': ['bounds', 'polygon', 'ogr', 'threads']
    },
    'readers.text': {
        'basic': ['filename', 'separator', 'header'],
        'advanced': ['skip', 'count']
    },
    'readers.ept': {
        'basic': ['filename', 'resolution'],
        'advanced': ['bounds', 'polygon', 'threads']
    },
    
    # Filters - Ground Classification
    'filters.smrf': {
        'basic': ['cell', 'scalar', 'slope', 'threshold', 'window'],
        'advanced': ['cut', 'returns', 'ignore', 'where']
    },
    'filters.csf': {
        'basic': ['resolution', 'threshold'],
        'advanced': ['smooth']
    },
    'filters.pmf': {
        'basic': ['max_window_size', 'slope'],
        'advanced': []
    },
    'filters.elm': {
        'basic': ['cell', 'threshold'],
        'advanced': []
    },
    
    # Filters - Outlier Removal
    'filters.outlier': {
        'basic': ['method', 'mean_k', 'multiplier'],
        'advanced': ['radius', 'min_k']
    },
    
    # Filters - HAG
    'filters.hag_nn': {
        'basic': ['count'],
        'advanced': []
    },
    'filters.hag_delaunay': {
        'basic': ['allow_extrapolation'],
        'advanced': []
    },
    'filters.hag_dem': {
        'basic': ['raster'],
        'advanced': ['band']
    },
    
    # Filters - Clustering
    'filters.cluster': {
        'basic': ['min_points', 'tolerance'],
        'advanced': []
    },
    'filters.dbscan': {
        'basic': ['min_points', 'eps'],
        'advanced': ['dimensions']
    },
    
    # Filters - Geometric Features
    'filters.normal': {
        'basic': ['knn'],
        'advanced': []
    },
    'filters.eigenvalues': {
        'basic': ['knn'],
        'advanced': []
    },
    'filters.covariancefeatures': {
        'basic': ['knn'],
        'advanced': []
    },
    'filters.poisson': {
        'basic': ['depth'],
        'advanced': []
    },
    
    # Filters - Spatial
    'filters.crop': {
        'basic': ['bounds'],
        'advanced': ['polygon', 'ogr', 'outside']
    },
    'filters.reprojection': {
        'basic': ['out_srs'],
        'advanced': ['in_srs']
    },
    'filters.transformation': {
        'basic': ['matrix'],
        'advanced': []
    },
    'filters.ferry': {
        'basic': ['dimensions'],
        'advanced': []
    },
    'filters.merge': {
        'basic': [],
        'advanced': []
    },
    'filters.hexbin': {
        'basic': ['edge_size', 'threshold'],
        'advanced': ['hole_cull_area_tolerance', 'smooth', 'ogrfilename']
    },
    
    # Filters - Sampling
    'filters.decimation': {
        'basic': ['step'],
        'advanced': []
    },
    'filters.voxelgrid': {
        'basic': ['cell'],
        'advanced': []
    },
    'filters.voxeldownsize': {
        'basic': ['cell', 'mode'],
        'advanced': []
    },
    'filters.sample': {
        'basic': ['radius'],
        'advanced': []
    },
    'filters.head': {
        'basic': ['count'],
        'advanced': []
    },
    'filters.tail': {
        'basic': ['count'],
        'advanced': []
    },
    'filters.sort': {
        'basic': ['dimension'],
        'advanced': []
    },
    
    # Filters - Filtering
    'filters.range': {
        'basic': ['limits'],
        'advanced': []
    },
    'filters.expression': {
        'basic': ['expression'],
        'advanced': []
    },
    'filters.returns': {
        'basic': ['returns'],
        'advanced': []
    },
    
    # Filters - Data Organization
    'filters.chipper': {
        'basic': ['capacity'],
        'advanced': ['mode']
    },
    'filters.splitter': {
        'basic': ['length'],
        'advanced': ['buffer', 'origin_x', 'origin_y']
    },
    'filters.delaunay': {
        'basic': [],
        'advanced': []
    },
    
    # Filters - Analysis
    'filters.stats': {
        'basic': ['dimensions'],
        'advanced': ['enumerate']
    },
    'filters.colorization': {
        'basic': ['raster'],
        'advanced': []
    },
    'filters.assign': {
        'basic': ['assignment'],
        'advanced': []
    },
    
    # Writers
    'writers.las': {
        'basic': ['filename', 'compression'],
        'advanced': []
    },
    'writers.copc': {
        'basic': ['filename'],
        'advanced': []
    },
    'writers.ply': {
        'basic': ['filename', 'storage_mode'],
        'advanced': []
    },
    'writers.text': {
        'basic': ['filename', 'order'],
        'advanced': []
    },
    'writers.gdal': {
        'basic': ['filename', 'resolution', 'output_type'],
        'advanced': ['bounds']
    },
    'writers.ogr': {
        'basic': ['filename', 'ogrdriver'],
        'advanced': []
    },
    'writers.gltf': {
        'basic': ['filename'],
        'advanced': ['metallic_roughness', 'red', 'green', 'blue']
    },
    'writers.fbx': {
        'basic': ['filename'],
        'advanced': ['ascii']
    },
    'writers.null': {
        'basic': [],
        'advanced': []
    },
    'writers.e57': {
        'basic': ['filename'],
        'advanced': []
    },
    'writers.pcd': {
        'basic': ['filename'],
        'advanced': []
    },
    'writers.bpf': {
        'basic': ['filename'],
        'advanced': []
    }
}

def get_basic_params(stage_type):
    """Get list of basic parameter names for a stage."""
    return PARAMETER_PRIORITY.get(stage_type, {}).get('basic', [])

def get_advanced_params(stage_type):
    """Get list of advanced parameter names for a stage."""
    return PARAMETER_PRIORITY.get(stage_type, {}).get('advanced', [])

def is_basic_param(stage_type, param_name):
    """Check if a parameter is basic (commonly used)."""
    return param_name in get_basic_params(stage_type)

def is_advanced_param(stage_type, param_name):
    """Check if a parameter is advanced (specialized)."""
    return param_name in get_advanced_params(stage_type)
