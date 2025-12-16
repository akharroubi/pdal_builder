"""
PDAL Pipeline Designer - Configuration

This module defines all PDAL stage configurations including:
- Readers: Input formats for point cloud data
- Filters: Processing and transformation stages
- Writers: Output formats for processed data
- Templates: Pre-built pipeline workflows

Each stage definition includes metadata, parameters, and UI configuration.

Author: PDAL Pipeline Designer Team
License: MIT
"""

# =============================================================================
# STAGE DEFINITIONS
# All PDAL stages with correct properties, defaults, and format requirements
# =============================================================================

STAGE_DEFS = {
    # ============================================================================
    # READERS - Input formats for point cloud data
    # ============================================================================
    'readers.las': {
        'category': 'Readers', 'cost': 'low', 'label': 'LAS/LAZ Reader', 'color': (76, 175, 80),
        'description': 'Read ASPRS LAS 1.0-1.4 or compressed LAZ files.',
        'inputs': [], 'outputs': ['las', 'laz'],
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Input File', 'default': '', 'filter': 'LAS Files (*.las *.laz)', 'required': True, 'help': 'Path to LAS/LAZ file.'},
            {'name': 'spatialreference', 'type': 'str', 'label': 'Spatial Reference', 'default': '', 'help': 'Override SRS (e.g., EPSG:4326).'},
            {'name': 'nosrs', 'type': 'bool', 'label': 'Ignore SRS', 'default': False, 'help': 'Ignore spatial reference in file.'},
            {'name': 'compression', 'type': 'select', 'label': 'Compression', 'items': ['none', 'laszip', 'lazperf'], 'default': 'none', 'help': 'Decompression method.'},
            {'name': 'count', 'type': 'int', 'label': 'Point Count', 'default': 0, 'help': 'Max points to read (0=all).'},
            {'name': 'use_eb_vlr', 'type': 'bool', 'label': 'Use Extra Bytes VLR', 'default': False, 'help': 'Use extra bytes VLR for dimension info (LAS 1.0-1.3). PDAL default: false'}
        ]
    },
    'readers.copc': {
        'category': 'Readers', 'cost': 'low', 'label': 'COPC Reader', 'color': (76, 175, 80),
        'description': 'Read Cloud Optimized Point Cloud files (local or remote).',
        'inputs': [], 'outputs': ['copc'],
        'params': [
            {'name': 'filename', 'type': 'str', 'label': 'File/URL', 'default': '', 'required': True, 'help': 'Local path or HTTP(S) URL to COPC file.'},
            {'name': 'resolution', 'type': 'float', 'label': 'Resolution', 'default': 0.0, 'help': 'Target resolution (0=full).'},
            {'name': 'bounds', 'type': 'str', 'label': 'Bounds', 'default': '', 'help': '([xmin,xmax],[ymin,ymax],[zmin,zmax])'},
            {'name': 'polygon', 'type': 'str', 'label': 'Polygon (WKT)', 'default': '', 'help': 'WKT polygon for spatial filter.'},
            {'name': 'ogr', 'type': 'str', 'label': 'OGR Datasource', 'default': '', 'help': 'OGR-readable datasource for bounds.'},
            {'name': 'threads', 'type': 'int', 'label': 'Threads', 'default': 0, 'help': 'Number of threads (0=auto).'}
        ]
    },
    'readers.e57': {
        'category': 'Readers', 'cost': 'medium', 'label': 'E57 Reader', 'color': (76, 175, 80),
        'description': 'Read ASTM E57 3D imaging data files.',
        'inputs': [], 'outputs': ['e57'],
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Input File', 'default': '', 'filter': 'E57 Files (*.e57)', 'required': True, 'help': 'Path to E57 file.'},
            {'name': 'scan_index', 'type': 'int', 'label': 'Scan Index', 'default': -1, 'help': 'Specific scan to read (-1=all).'}
        ]
    },
    'readers.ply': {
        'category': 'Readers', 'cost': 'low', 'label': 'PLY Reader', 'color': (76, 175, 80),
        'description': 'Read Stanford PLY polygon files.',
        'inputs': [], 'outputs': ['ply'],
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Input File', 'default': '', 'filter': 'PLY Files (*.ply)', 'required': True, 'help': 'Path to PLY file.'}
        ]
    },
    'readers.text': {
        'category': 'Readers', 'cost': 'low', 'label': 'Text/CSV Reader', 'color': (76, 175, 80),
        'description': 'Read delimited text files (CSV, TXT, XYZ).',
        'inputs': [], 'outputs': ['txt', 'csv', 'xyz'],
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Input File', 'default': '', 'filter': 'Text Files (*.csv *.txt *.xyz)', 'required': True, 'help': 'Path to text file.'},
            {'name': 'separator', 'type': 'str', 'label': 'Separator', 'default': ' ', 'help': 'Field separator character.'},
            {'name': 'header', 'type': 'str', 'label': 'Header', 'default': '', 'help': 'Dimension names (e.g., X,Y,Z,Intensity).'},
            {'name': 'skip', 'type': 'int', 'label': 'Skip Lines', 'default': 0, 'help': 'Number of header lines to skip.'},
            {'name': 'count', 'type': 'int', 'label': 'Point Count', 'default': 0, 'help': 'Max points to read (0=all).'}
        ]
    },
    'readers.pts': {
        'category': 'Readers', 'cost': 'low', 'label': 'PTS Reader', 'color': (76, 175, 80),
        'description': 'Read Leica PTS point cloud files.',
        'inputs': [], 'outputs': ['pts'],
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Input File', 'default': '', 'filter': 'PTS Files (*.pts)', 'required': True, 'help': 'Path to PTS file.'}
        ]
    },
    'readers.gdal': {
        'category': 'Readers', 'cost': 'low', 'label': 'GDAL Raster Reader', 'color': (76, 175, 80),
        'description': 'Read raster data as point cloud (one point per pixel).',
        'inputs': [], 'outputs': ['tif', 'tiff', 'img'],
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Input File', 'default': '', 'filter': 'Raster Files (*.tif *.tiff *.img)', 'required': True, 'help': 'Path to raster file.'},
            {'name': 'header', 'type': 'str', 'label': 'Band Names', 'default': '', 'help': 'Dimension names for bands.'}
        ]
    },
    'readers.obj': {
        'category': 'Readers', 'cost': 'low', 'label': 'OBJ Reader', 'color': (76, 175, 80),
        'description': 'Read Wavefront OBJ mesh files as point cloud.',
        'inputs': [], 'outputs': ['obj'],
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Input File', 'default': '', 'filter': 'OBJ Files (*.obj)', 'required': True, 'help': 'Path to OBJ file.'}
        ]
    },
    'readers.pcd': {
        'category': 'Readers', 'cost': 'low', 'label': 'PCD Reader', 'color': (76, 175, 80),
        'description': 'Read Point Cloud Library PCD files.',
        'inputs': [], 'outputs': ['pcd'],
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Input File', 'default': '', 'filter': 'PCD Files (*.pcd)', 'required': True, 'help': 'Path to PCD file.'}
        ]
    },
    'readers.bpf': {
        'category': 'Readers', 'cost': 'low', 'label': 'BPF Reader', 'color': (76, 175, 80),
        'description': 'Read NGA BPF (Binary Point Format) files.',
        'inputs': [], 'outputs': ['bpf'],
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Input File', 'default': '', 'filter': 'BPF Files (*.bpf)', 'required': True, 'help': 'Path to BPF file.'}
        ]
    },
    'readers.ept': {
        'category': 'Readers', 'cost': 'low', 'label': 'EPT Reader', 'color': (76, 175, 80),
        'description': 'Read Entwine Point Tile datasets (local or remote).',
        'inputs': [], 'outputs': ['ept'],
        'params': [
            {'name': 'filename', 'type': 'str', 'label': 'EPT URL/Path', 'default': '', 'required': True, 'help': 'Path to ept.json or HTTP URL.'},
            {'name': 'resolution', 'type': 'float', 'label': 'Resolution', 'default': 0.0, 'help': 'Target resolution (0=full).'},
            {'name': 'bounds', 'type': 'str', 'label': 'Bounds', 'default': '', 'help': '([xmin,xmax],[ymin,ymax],[zmin,zmax])'},
            {'name': 'polygon', 'type': 'str', 'label': 'Polygon (WKT)', 'default': '', 'help': 'WKT polygon for spatial filter.'},
            {'name': 'threads', 'type': 'int', 'label': 'Threads', 'default': 0, 'help': 'Number of threads (0=auto).'}
        ]
    },
    'readers.tiledb': {
        'category': 'Readers', 'cost': 'medium', 'label': 'TileDB Reader', 'color': (76, 175, 80),
        'description': 'Read TileDB point cloud arrays.',
        'inputs': [], 'outputs': ['tiledb'],
        'params': [
            {'name': 'array_name', 'type': 'str', 'label': 'Array Name', 'default': '', 'required': True, 'help': 'TileDB array URI.'},
            {'name': 'config_file', 'type': 'file', 'label': 'Config File', 'default': '', 'filter': 'JSON Files (*.json)', 'help': 'TileDB config file.'}
        ]
    },
    'readers.faux': {
        'category': 'Readers', 'cost': 'low', 'label': 'Faux Reader (Synthetic)', 'color': (76, 175, 80),
        'description': 'Generate synthetic point clouds for testing and development.',
        'inputs': [], 'outputs': ['synthetic'],
        'params': [
            {'name': 'mode', 'type': 'select', 'label': 'Mode', 'items': ['constant', 'random', 'ramp', 'uniform', 'normal'], 'default': 'constant', 'help': 'Point generation mode.'},
            {'name': 'bounds', 'type': 'str', 'label': 'Bounds', 'default': '([0,100],[0,100],[0,100])', 'help': 'Bounding box for generated points.'},
            {'name': 'count', 'type': 'int', 'label': 'Point Count', 'default': 10000, 'help': 'Number of points to generate.'},
            {'name': 'mean_x', 'type': 'float', 'label': 'Mean X', 'default': 0.0, 'help': 'Mean X value (for normal mode).'},
            {'name': 'mean_y', 'type': 'float', 'label': 'Mean Y', 'default': 0.0, 'help': 'Mean Y value (for normal mode).'},
            {'name': 'mean_z', 'type': 'float', 'label': 'Mean Z', 'default': 0.0, 'help': 'Mean Z value (for normal mode).'},
            {'name': 'stdev_x', 'type': 'float', 'label': 'StdDev X', 'default': 1.0, 'help': 'Standard deviation X (for normal mode).'},
            {'name': 'stdev_y', 'type': 'float', 'label': 'StdDev Y', 'default': 1.0, 'help': 'Standard deviation Y (for normal mode).'},
            {'name': 'stdev_z', 'type': 'float', 'label': 'StdDev Z', 'default': 1.0, 'help': 'Standard deviation Z (for normal mode).'}
        ]
    },
    'readers.i3s': {
        'category': 'Readers', 'cost': 'medium', 'label': 'I3S Reader', 'color': (76, 175, 80),
        'description': 'Read Indexed 3D Scene Layer (I3S) data from ArcGIS.',
        'inputs': [], 'outputs': ['i3s'],
        'params': [
            {'name': 'filename', 'type': 'str', 'label': 'I3S URL', 'default': '', 'required': True, 'help': 'URL to I3S scene layer.'},
            {'name': 'bounds', 'type': 'str', 'label': 'Bounds', 'default': '', 'help': 'Bounding box to limit data.'},
            {'name': 'threads', 'type': 'int', 'label': 'Threads', 'default': 0, 'help': 'Number of threads (0=auto).'}
        ]
    },
    'readers.stac': {
        'category': 'Readers', 'cost': 'medium', 'label': 'STAC Reader', 'color': (76, 175, 80),
        'description': 'Read SpatioTemporal Asset Catalog (STAC) items.',
        'inputs': [], 'outputs': ['stac'],
        'params': [
            {'name': 'filename', 'type': 'str', 'label': 'STAC Item URL', 'default': '', 'required': True, 'help': 'URL to STAC item JSON.'},
            {'name': 'asset_name', 'type': 'str', 'label': 'Asset Name', 'default': '', 'help': 'Specific asset name to read.'},
            {'name': 'bounds', 'type': 'str', 'label': 'Bounds', 'default': '', 'help': 'Bounding box filter.'}
        ]
    },
    'readers.draco': {
        'category': 'Readers', 'cost': 'low', 'label': 'Draco Reader', 'color': (76, 175, 80),
        'description': 'Read Google Draco compressed 3D meshes.',
        'inputs': [], 'outputs': ['drc'],
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Input File', 'default': '', 'filter': 'Draco Files (*.drc)', 'required': True, 'help': 'Path to Draco file.'}
        ]
    },

    # --- FILTERS ---
    'filters.outlier': {
        'category': 'Filters', 'cost': 'high', 'label': 'Outlier Filter', 'color': (33, 150, 243), # Material Blue
        'description': 'Remove outliers (Statistical/Radius).',
        'params': [
            {
                'name': 'method', 'type': 'select', 'label': 'Method', 'items': ['statistical', 'radius'], 'default': 'statistical',
                'help': 'Statistical: Mean distance to K neighbors. Radius: Min neighbors in radius R.'
            },
            {
                'name': 'mean_k', 'type': 'int', 'label': 'Mean K', 'default': 8,
                'help': 'Mean number of neighbors to compute mean distance (Statistical only).'
            },
            {
                'name': 'multiplier', 'type': 'float', 'label': 'Multiplier', 'default': 2.0,
                'help': 'Standard deviation multiplier threshold (Statistical only). PDAL default: 2.0'
            },
            {
                'name': 'radius', 'type': 'float', 'label': 'Radius', 'default': 1.0,
                'help': 'Radius to search for neighbors (Radius method only).'
            },
            {
                'name': 'min_k', 'type': 'int', 'label': 'Min K', 'default': 2,
                'help': 'Minimum number of neighbors required in radius (Radius method only). PDAL default: 2'
            }
        ]
    },
    'filters.smrf': {
        'category': 'Filters', 'cost': 'high', 'label': 'SMRF Ground', 'color': (33, 150, 243),
        'description': 'Simple Morphological Filter for ground classification.',
        'params': [
            {'name': 'cell', 'type': 'float', 'label': 'Cell Size', 'default': 1.0, 'help': 'Cell size for gridding.'},
            {'name': 'scalar', 'type': 'float', 'label': 'Scalar', 'default': 1.25, 'help': 'Elevation scalar.'},
            {'name': 'slope', 'type': 'float', 'label': 'Slope', 'default': 0.15, 'help': 'Slope threshold.'},
            {'name': 'threshold', 'type': 'float', 'label': 'Threshold', 'default': 0.5, 'help': 'Elevation threshold.'},
            {'name': 'window', 'type': 'float', 'label': 'Window Radius', 'default': 18.0, 'help': 'Window radius for opening operation.'},
            {'name': 'cut', 'type': 'float', 'label': 'Cut Net Size', 'default': 0.0, 'help': 'Cut net size (0 = no cutting).'},
            {'name': 'returns', 'type': 'str', 'label': 'Returns', 'default': 'last,only', 'help': 'Return types to process (e.g., "last,only").'},
            {'name': 'ignore', 'type': 'str', 'label': 'Ignore Classes', 'default': '', 'help': 'Classification values to ignore (e.g., "7,18").'},
            {'name': 'where', 'type': 'str', 'label': 'Where Expression', 'default': '', 'help': 'Expression for filtering points before processing.'}
        ]
    },
    'filters.range': {
        'category': 'Filters', 'cost': 'low', 'label': 'Range Filter', 'color': (33, 150, 243),
        'description': 'Pass points within a given range.',
        'params': [
            {
                'name': 'limits', 'type': 'str', 'label': 'Limits', 'default': 'Classification[2:2]',
                'help': 'Range limits, e.g., "Classification[2:2]" keeps only ground points.'
            }
        ]
    },
    'filters.ferry': {
        'category': 'Filters', 'cost': 'low', 'label': 'Ferry Dims', 'color': (156, 39, 176), # Material Purple
        'description': 'Copy data from one dimension to another.',
        'params': [
            {
                'name': 'dimensions', 'type': 'str', 'label': 'Dimensions', 'default': 'X=>NewX',
                'help': 'Mapping of dimensions, e.g., "X=>NewX, Y=>NewY".'
            }
        ]
    },
    'filters.reprojection': {
        'category': 'Filters', 'cost': 'medium', 'label': 'Reprojection', 'color': (156, 39, 176),
        'description': 'Reproject data to a new SRS.',
        'params': [
            {
                'name': 'out_srs', 'type': 'str', 'label': 'Output SRS', 'default': 'EPSG:3857',
                'help': 'The target spatial reference system.'
            },
            {
                'name': 'in_srs', 'type': 'str', 'label': 'Input SRS', 'default': '',
                'help': 'The source SRS (optional, overrides input).'
            }
        ]
    },
    'filters.normal': {
        'category': 'Filters', 'cost': 'medium', 'label': 'Normals', 'color': (255, 193, 7),
        'description': 'Calculate normal vectors for each point.',
        'params': [
            {'name': 'knn', 'type': 'int', 'label': 'KNN', 'default': 8, 'help': 'Number of neighbors.'}
        ]
    },
    'filters.crop': {
        'category': 'Filters', 'cost': 'low', 'label': 'Crop', 'color': (96, 125, 139),
        'description': 'Crop points by bounds, polygon WKT, or shapefile/vector layer.',
        'params': [
            {'name': 'bounds', 'type': 'str', 'label': 'Bounds', 'default': '', 'help': '([minx, maxx], [miny, maxy])'},
            {'name': 'polygon', 'type': 'str', 'label': 'Polygon (WKT)', 'default': '', 'help': 'WKT Polygon string.'},
            {'name': 'ogr', 'type': 'file', 'label': 'Vector File', 'default': '', 'filter': 'Vector Files (*.shp *.gpkg *.geojson *.kml)', 'help': 'Path to shapefile or other OGR-readable vector file.'},
            {'name': 'outside', 'type': 'bool', 'label': 'Invert', 'default': False, 'help': 'Keep points outside?'}
        ]
    },
    'filters.decimation': {
        'category': 'Filters', 'cost': 'low', 'label': 'Decimation', 'color': (103, 58, 183),
        'description': 'Keep every Nth point.',
        'params': [
            {'name': 'step', 'type': 'int', 'label': 'Step', 'default': 10, 'help': 'Keep every Nth point.'}
        ]
    },
    'filters.voxelgrid': {
        'category': 'Filters', 'cost': 'medium', 'label': 'Voxel Grid', 'color': (103, 58, 183),
        'description': 'Voxel-based downsampling (deprecated - use filters.voxeldownsize).',
        'params': [
            {'name': 'cell', 'type': 'float', 'label': 'Cell Size', 'default': 1.0, 'help': 'Voxel cell size for uniform voxels.'}
        ]
    },
    'filters.voxeldownsize': {
        'category': 'Filters', 'cost': 'medium', 'label': 'Voxel Downsample', 'color': (103, 58, 183),
        'description': 'Voxel-based downsampling with mode selection.',
        'params': [
            {'name': 'cell', 'type': 'float', 'label': 'Cell Size', 'default': 0.001, 'help': 'Voxel cell size. PDAL default: 0.001'},
            {'name': 'mode', 'type': 'select', 'label': 'Mode', 'items': ['center', 'centroid'], 'default': 'center', 'help': 'Voxel center or centroid.'}
        ]
    },
    'filters.sample': {
        'category': 'Filters', 'cost': 'low', 'label': 'Poisson Sample', 'color': (103, 58, 183),
        'description': 'Poisson disk sampling.',
        'params': [
            {'name': 'radius', 'type': 'float', 'label': 'Radius', 'default': 1.0, 'help': 'Minimum distance between points.'}
        ]
    },
    'filters.colorization': {
        'category': 'Filters', 'cost': 'medium', 'label': 'Colorization', 'color': (233, 30, 99),
        'description': 'Add RGB from raster imagery.',
        'params': [
            {'name': 'raster', 'type': 'file', 'label': 'Raster File', 'default': 'ortho.tif', 'filter': 'GeoTIFF (*.tif)', 'help': 'Raster to sample colors from.'}
        ]
    },
    'filters.assign': {
        'category': 'Filters', 'cost': 'low', 'label': 'Assign', 'color': (255, 193, 7),
        'description': 'Assign values to dimensions.',
        'params': [
            {'name': 'assignment', 'type': 'str', 'label': 'Assignment', 'default': 'Classification=0', 'help': 'Dimension=Value'}
        ]
    },
    'filters.merge': {
        'category': 'Filters', 'cost': 'low', 'label': 'Merge', 'color': (96, 125, 139),
        'description': 'Merge multiple inputs into one stream.',
        'params': []
    },
    'filters.hag_nn': {
        'category': 'Filters', 'cost': 'medium', 'label': 'HAG (Nearest)', 'color': (0, 150, 136),
        'description': 'Compute Height Above Ground using nearest neighbor.',
        'params': [
            {'name': 'count', 'type': 'int', 'label': 'Neighbor Count', 'default': 1, 'help': 'Number of ground neighbors.'}
        ]
    },
    'filters.cluster': {
        'category': 'Filters', 'cost': 'high', 'label': 'Euclidean Cluster', 'color': (156, 39, 176),
        'description': 'Euclidean clustering of points.',
        'params': [
            {'name': 'min_points', 'type': 'int', 'label': 'Min Points', 'default': 10, 'help': 'Minimum cluster size.'},
            {'name': 'tolerance', 'type': 'float', 'label': 'Tolerance', 'default': 1.0, 'help': 'Distance tolerance.'}
        ]
    },
    'filters.elm': {
        'category': 'Filters', 'cost': 'medium', 'label': 'ELM Noise', 'color': (255, 87, 34),
        'description': 'Extended Local Minimum noise filter.',
        'params': [
            {'name': 'cell', 'type': 'float', 'label': 'Cell Size', 'default': 10.0, 'help': 'Cell size for grid.'},
            {'name': 'threshold', 'type': 'float', 'label': 'Threshold', 'default': 1.0, 'help': 'Elevation threshold.'}
        ]
    },
    'filters.csf': {
        'category': 'Filters', 'cost': 'high', 'label': 'CSF Ground', 'color': (139, 195, 74),
        'description': 'Cloth Simulation Filter for ground classification.',
        'params': [
            {'name': 'resolution', 'type': 'float', 'label': 'Resolution', 'default': 1.0, 'help': 'Cloth resolution.'},
            {'name': 'threshold', 'type': 'float', 'label': 'Threshold', 'default': 0.5, 'help': 'Classification threshold.'},
            {'name': 'smooth', 'type': 'bool', 'label': 'Smooth', 'default': True, 'help': 'Smooth the cloth.'}
        ]
    },
    'filters.pmf': {
        'category': 'Filters', 'cost': 'high', 'label': 'PMF Ground', 'color': (139, 195, 74),
        'description': 'Progressive Morphological Filter for ground classification.',
        'params': [
            {'name': 'max_window_size', 'type': 'float', 'label': 'Max Window', 'default': 33.0, 'help': 'Maximum window size.'},
            {'name': 'slope', 'type': 'float', 'label': 'Slope', 'default': 1.0, 'help': 'Slope threshold.'}
        ]
    },
    'filters.delaunay': {
        'category': 'Filters', 'cost': 'medium', 'label': 'Delaunay 2.5D', 'color': (121, 85, 72),
        'description': 'Delaunay triangulation.',
        'params': []
    },
    'filters.hexbin': {
        'category': 'Filters', 'cost': 'medium', 'label': 'Boundary Extraction', 'color': (0, 188, 212),
        'description': 'Extract boundary polygon from point cloud. Can filter by classification (e.g., buildings).',
        'params': [
            {'name': 'edge_size', 'type': 'float', 'label': 'Edge Size', 'default': 1.0, 'help': 'Hexagon edge size for boundary detection.'},
            {'name': 'threshold', 'type': 'int', 'label': 'Threshold', 'default': 15, 'help': 'Minimum point count per hexagon.'},
            {'name': 'hole_cull_area_tolerance', 'type': 'float', 'label': 'Hole Tolerance', 'default': 0.0, 'help': 'Remove holes smaller than this area.'},
            {'name': 'smooth', 'type': 'bool', 'label': 'Smooth', 'default': True, 'help': 'Smooth the boundary.'},
            {'name': 'ogrfilename', 'type': 'file', 'label': 'Output File', 'default': '', 'help': 'Output boundary to GPKG/SHP file.', 'filters': 'Vector Files (*.gpkg *.shp);;All Files (*.*)'}
        ]
    },
    'filters.poisson': {
        'category': 'Filters', 'cost': 'high', 'label': 'Poisson Mesh', 'color': (121, 85, 72),
        'description': 'Poisson Surface Reconstruction (requires Normals).',
        'params': [
            {'name': 'depth', 'type': 'int', 'label': 'Depth', 'default': 8, 'help': 'Octree depth.'}
        ]
    },
    'filters.transformation': {
        'category': 'Filters', 'cost': 'low', 'label': 'Transformation', 'color': (33, 150, 243),
        'description': 'Apply a 4x4 transformation matrix.',
        'params': [
            {'name': 'matrix', 'type': 'str', 'label': 'Matrix', 'default': '1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1', 'help': '4x4 transformation matrix.'}
        ]
    },
    'filters.eigenvalues': {
        'category': 'Filters', 'cost': 'medium', 'label': 'Eigenvalues', 'color': (255, 193, 7),
        'description': 'Compute pointwise eigenvalues.',
        'params': [
            {'name': 'knn', 'type': 'int', 'label': 'KNN', 'default': 8, 'help': 'Number of neighbors.'}
        ]
    },
    'filters.covariancefeatures': {
        'category': 'Filters', 'cost': 'high', 'label': 'Covariance Features', 'color': (255, 193, 7),
        'description': 'Compute covariance-based geometric features.',
        'params': [
            {'name': 'knn', 'type': 'int', 'label': 'KNN', 'default': 10, 'help': 'Number of neighbors.'}
        ]
    },
    'filters.head': {
        'category': 'Filters', 'cost': 'low', 'label': 'Head', 'color': (96, 125, 139),
        'description': 'Keep only the first N points.',
        'params': [
            {'name': 'count', 'type': 'int', 'label': 'Count', 'default': 1000, 'help': 'Number of points to keep.'}
        ]
    },
    'filters.tail': {
        'category': 'Filters', 'cost': 'low', 'label': 'Tail', 'color': (96, 125, 139),
        'description': 'Keep only the last N points.',
        'params': [
            {'name': 'count', 'type': 'int', 'label': 'Count', 'default': 1000, 'help': 'Number of points to keep.'}
        ]
    },
    'filters.sort': {
        'category': 'Filters', 'cost': 'medium', 'label': 'Sort', 'color': (96, 125, 139),
        'description': 'Sort points by dimension value.',
        'params': [
            {'name': 'dimension', 'type': 'str', 'label': 'Dimension', 'default': 'Z', 'help': 'Dimension to sort by.'}
        ]
    },
    'filters.expression': {
        'category': 'Filters', 'cost': 'low', 'label': 'Expression Filter', 'color': (33, 150, 243),
        'description': 'Filter points using conditional expressions.',
        'params': [
            {'name': 'expression', 'type': 'str', 'label': 'Expression', 'default': 'Classification == 2', 'help': 'Boolean expression (e.g., "Z > 100 && Intensity > 50").'}
        ]
    },
    'filters.returns': {
        'category': 'Filters', 'cost': 'low', 'label': 'Returns Filter', 'color': (33, 150, 243),
        'description': 'Filter points by return number (first, last, intermediate, only).',
        'params': [
            {'name': 'returns', 'type': 'str', 'label': 'Returns', 'default': 'last', 'help': 'Comma-separated return types: first, last, intermediate, only (e.g., "first,last").'}
        ]
    },
    'filters.stats': {
        'category': 'Filters', 'cost': 'low', 'label': 'Statistics', 'color': (255, 193, 7),
        'description': 'Compute statistics for point cloud dimensions.',
        'params': [
            {'name': 'dimensions', 'type': 'str', 'label': 'Dimensions', 'default': '', 'help': 'Dimensions to compute stats for (empty = all).'},
            {'name': 'enumerate', 'type': 'str', 'label': 'Enumerate', 'default': '', 'help': 'Dimensions to enumerate unique values.'}
        ]
    },
    'filters.dbscan': {
        'category': 'Filters', 'cost': 'high', 'label': 'DBSCAN Clustering', 'color': (156, 39, 176),
        'description': 'Density-based spatial clustering (DBSCAN). More robust than Euclidean clustering for varying densities.',
        'params': [
            {'name': 'min_points', 'type': 'int', 'label': 'Min Points', 'default': 6, 'help': 'Minimum points to form a cluster.'},
            {'name': 'eps', 'type': 'float', 'label': 'Epsilon (Distance)', 'default': 1.0, 'help': 'Maximum distance between points in a cluster.'},
            {'name': 'dimensions', 'type': 'str', 'label': 'Dimensions', 'default': 'X,Y,Z', 'help': 'Dimensions to use for clustering (e.g., "X,Y,Z").'}
        ]
    },
    'filters.hag_delaunay': {
        'category': 'Filters', 'cost': 'high', 'label': 'HAG (Delaunay)', 'color': (0, 150, 136),
        'description': 'Compute Height Above Ground using Delaunay triangulation of ground points.',
        'params': [
            {'name': 'allow_extrapolation', 'type': 'bool', 'label': 'Allow Extrapolation', 'default': True, 'help': 'Allow extrapolation beyond ground points.'}
        ]
    },
    'filters.hag_dem': {
        'category': 'Filters', 'cost': 'medium', 'label': 'HAG (DEM)', 'color': (0, 150, 136),
        'description': 'Compute Height Above Ground using a raster DEM.',
        'params': [
            {'name': 'raster', 'type': 'file', 'label': 'DEM Raster', 'default': 'dem.tif', 'filter': 'GeoTIFF (*.tif *.tiff)', 'required': True, 'help': 'Path to DEM raster file.'},
            {'name': 'band', 'type': 'int', 'label': 'Band', 'default': 1, 'help': 'Raster band to use (1-indexed).'}
        ]
    },
    'filters.chipper': {
        'category': 'Filters', 'cost': 'medium', 'label': 'Chipper', 'color': (96, 125, 139),
        'description': 'Organize points into chips/tiles of specified capacity for efficient processing.',
        'params': [
            {'name': 'capacity', 'type': 'int', 'label': 'Capacity', 'default': 5000, 'help': 'Maximum points per chip.'},
            {'name': 'mode', 'type': 'select', 'label': 'Mode', 'items': ['partition', 'refine'], 'default': 'partition', 'help': 'Partition mode or refine mode.'}
        ]
    },
    'filters.splitter': {
        'category': 'Filters', 'cost': 'low', 'label': 'Splitter', 'color': (96, 125, 139),
        'description': 'Split point cloud by attribute value (e.g., by classification, return number).',
        'params': [
            {'name': 'length', 'type': 'float', 'label': 'Tile Length', 'default': 1000.0, 'help': 'Length of each tile in X/Y.'},
            {'name': 'buffer', 'type': 'float', 'label': 'Buffer', 'default': 0.0, 'help': 'Buffer around each tile.'},
            {'name': 'origin_x', 'type': 'float', 'label': 'Origin X', 'default': 0.0, 'help': 'X origin for tiling.'},
            {'name': 'origin_y', 'type': 'float', 'label': 'Origin Y', 'default': 0.0, 'help': 'Y origin for tiling.'}
        ]
    },

    # --- WRITERS ---
    'writers.las': {
        'category': 'Writers', 'cost': 'medium', 'label': 'LAS Writer', 'color': (244, 67, 54),
        'description': 'Write ASPRS LAS or LAZ files.',
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Output File Path', 'default': 'output.laz', 'filter': 'LAS Files (*.las *.laz)', 'help': 'Destination file path.'},
            {'name': 'compression', 'type': 'select', 'label': 'Compression', 'items': ['none', 'lazperf', 'laszip'], 'default': 'lazperf', 'help': 'Compression method.'}
        ]
    },
    'writers.gdal': {
        'category': 'Writers', 'cost': 'medium', 'label': 'GDAL Writer', 'color': (244, 67, 54),
        'description': 'Write a raster (e.g. DTM/DSM) using GDAL.',
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Output File Path', 'default': 'output.tif', 'filter': 'GeoTIFF (*.tif)', 'help': 'Destination GeoTIFF file.'},
            {'name': 'resolution', 'type': 'float', 'label': 'Resolution', 'default': 1.0, 'help': 'Cell size of the output raster. Use larger values (2.0+) for large areas.'},
            {'name': 'output_type', 'type': 'select', 'label': 'Output Type', 'items': ['min', 'max', 'mean', 'idw'], 'default': 'mean', 'help': 'Statistic to calculate for each pixel.'},
            {'name': 'bounds', 'type': 'str', 'label': 'Bounds', 'default': '', 'help': 'Optional: Limit output extent ([xmin,xmax],[ymin,ymax]).'}
        ]
    },
    'writers.ogr': {
        'category': 'Writers', 'cost': 'medium', 'label': 'OGR Writer (Vector)', 'color': (244, 67, 54),
        'description': 'Write vector data (polygons, boundaries) to GeoJSON, Shapefile, GeoPackage, etc. Used for boundary/footprint extraction.',
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Output File', 'default': 'output.geojson', 'filter': 'Vector Files (*.geojson *.shp *.gpkg *.kml)', 'help': 'Destination vector file.'},
            {'name': 'ogrdriver', 'type': 'select', 'label': 'Driver/Format', 'items': ['GeoJSON', 'ESRI Shapefile', 'GPKG', 'KML'], 'default': 'GeoJSON', 'help': 'OGR driver for output format.'}
        ]
    },
    'writers.ply': {
        'category': 'Writers', 'cost': 'medium', 'label': 'PLY Writer', 'color': (244, 67, 54),
        'description': 'Write PLY files (Points or Mesh).',
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Output File', 'default': 'output.ply', 'filter': 'PLY Files (*.ply)', 'help': 'Destination PLY file.'},
            {'name': 'storage_mode', 'type': 'select', 'label': 'Storage', 'items': ['ascii', 'little endian', 'big endian'], 'default': 'ascii', 'help': 'Binary or Ascii.'}
        ]
    },
    'writers.text': {
        'category': 'Writers', 'cost': 'medium', 'label': 'Text/CSV Writer', 'color': (244, 67, 54),
        'description': 'Write CSV/TXT files.',
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Output File', 'default': 'output.csv', 'filter': 'Text Files (*.csv *.txt)', 'help': 'Destination file.'},
            {'name': 'order', 'type': 'str', 'label': 'Field Order', 'default': 'X,Y,Z', 'help': 'Comma-separated list of dimensions.'}
        ]
    },
    'writers.copc': {
        'category': 'Writers', 'cost': 'medium', 'label': 'COPC Writer', 'color': (244, 67, 54),
        'description': 'Write Cloud Optimized Point Cloud (COPC) LAZ files.',
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Output File', 'default': 'output.copc.laz', 'filter': 'COPC Files (*.copc.laz)', 'help': 'Destination COPC file.'}
        ]
    },
    'writers.e57': {
        'category': 'Writers', 'cost': 'medium', 'label': 'E57 Writer', 'color': (244, 67, 54),
        'description': 'Write E57 format files.',
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Output File', 'default': 'output.e57', 'filter': 'E57 Files (*.e57)', 'help': 'Destination E57 file.'}
        ]
    },
    'writers.pcd': {
        'category': 'Writers', 'cost': 'medium', 'label': 'PCD Writer', 'color': (244, 67, 54),
        'description': 'Write Point Cloud Library PCD files.',
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Output File', 'default': 'output.pcd', 'filter': 'PCD Files (*.pcd)', 'help': 'Destination PCD file.'}
        ]
    },
    'writers.bpf': {
        'category': 'Writers', 'cost': 'medium', 'label': 'BPF Writer', 'color': (244, 67, 54),
        'description': 'Write NGA BPF (Binary Point Format) files.',
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Output File', 'default': 'output.bpf', 'filter': 'BPF Files (*.bpf)', 'help': 'Destination BPF file.'}
        ]
    },
    'writers.null': {
        'category': 'Writers', 'cost': 'low', 'label': 'Null Writer', 'color': (96, 125, 139),
        'description': 'Discard output (useful for testing pipelines or using filters for side effects).',
        'params': []
    },
    'writers.gltf': {
        'category': 'Writers', 'cost': 'medium', 'label': 'glTF Writer', 'color': (244, 67, 54),
        'description': 'Write GL Transmission Format (glTF 2.0) - modern 3D format for web and AR/VR.',
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Output File', 'default': 'output.gltf', 'filter': 'glTF Files (*.gltf *.glb)', 'help': 'Destination glTF file (.gltf or .glb for binary).'},
            {'name': 'metallic_roughness', 'type': 'bool', 'label': 'Metallic Roughness', 'default': True, 'help': 'Use metallic-roughness material model.'},
            {'name': 'red', 'type': 'str', 'label': 'Red Dimension', 'default': 'Red', 'help': 'Dimension for red color channel.'},
            {'name': 'green', 'type': 'str', 'label': 'Green Dimension', 'default': 'Green', 'help': 'Dimension for green color channel.'},
            {'name': 'blue', 'type': 'str', 'label': 'Blue Dimension', 'default': 'Blue', 'help': 'Dimension for blue color channel.'}
        ]
    },
    'writers.fbx': {
        'category': 'Writers', 'cost': 'medium', 'label': 'FBX Writer', 'color': (244, 67, 54),
        'description': 'Write Autodesk FBX format - industry standard for 3D interchange.',
        'params': [
            {'name': 'filename', 'type': 'file', 'label': 'Output File', 'default': 'output.fbx', 'filter': 'FBX Files (*.fbx)', 'help': 'Destination FBX file.'},
            {'name': 'ascii', 'type': 'bool', 'label': 'ASCII Format', 'default': False, 'help': 'Write ASCII FBX (default is binary).'}
        ]
    },
    
    # ============================================================================
    # CONVERTER - Universal format converter
    # ============================================================================
    'converter.universal': {
        'category': 'Converters', 'cost': 'low', 'label': 'Universal Converter', 'color': (156, 39, 176),
        'description': 'Convert between any supported point cloud formats. Simply set input and output formats.',
        'inputs': ['las', 'laz', 'copc', 'e57', 'ply', 'txt', 'csv', 'xyz', 'pts', 'pcd', 'bpf', 'obj', 'tif', 'tiff'],
        'outputs': ['las', 'laz', 'copc', 'e57', 'ply', 'txt', 'csv', 'pcd', 'bpf'],
        'params': [
            {'name': 'input_file', 'type': 'file', 'label': 'Input File', 'default': '', 'filter': 'All Supported (*.las *.laz *.copc.laz *.e57 *.ply *.txt *.csv *.xyz *.pts *.pcd *.bpf *.obj *.tif)', 'required': True, 'help': 'Source file to convert.'},
            {'name': 'output_format', 'type': 'select', 'label': 'Output Format', 'items': ['las', 'laz', 'copc.laz', 'e57', 'ply', 'csv', 'txt', 'pcd', 'bpf'], 'default': 'laz', 'help': 'Target format for conversion.'},
            {'name': 'output_file', 'type': 'file', 'label': 'Output File', 'default': 'converted.laz', 'filter': 'All Formats (*.las *.laz *.copc.laz *.e57 *.ply *.csv *.txt *.pcd *.bpf)', 'required': True, 'help': 'Destination file path.'},
            {'name': 'compression', 'type': 'select', 'label': 'Compression (LAS/LAZ)', 'items': ['none', 'lazperf', 'laszip'], 'default': 'lazperf', 'help': 'Compression for LAS/LAZ output.'},
            {'name': 'storage_mode', 'type': 'select', 'label': 'Storage Mode (PLY)', 'items': ['ascii', 'little endian', 'big endian'], 'default': 'little endian', 'help': 'Storage mode for PLY output.'},
            {'name': 'field_order', 'type': 'str', 'label': 'Field Order (CSV/TXT)', 'default': 'X,Y,Z,Intensity', 'help': 'Comma-separated dimension names for text output.'},
            {'name': 'separator', 'type': 'str', 'label': 'Separator (CSV/TXT)', 'default': ',', 'help': 'Field separator for text output.'}
        ]
    }
}

# --- TEMPLATES ---
# Pre-defined workflows to load instantly.
# Focused on DTM/DSM generation, HAG computation, and ground classification with different algorithms
TEMPLATES = [
    {
        "name": "Ground Classification (SMRF)",
        "description": "Standard SMRF ground classification workflow - Simple Morphological Filter for terrain extraction.",
        "nodes": [
            {"id": "read", "type": "Readers.ReadersLasNode", "pos": [0, 0], "props": {"filename": "input.las"}},
            {"id": "outlier", "type": "Filters.FiltersOutlierNode", "pos": [300, 0], "props": {"method": "statistical"}},
            {"id": "smrf", "type": "Filters.FiltersSmrfNode", "pos": [600, 0], "props": {"scalar": 1.25, "slope": 0.15, "threshold": 0.5, "window": 18.0}},
            {"id": "write", "type": "Writers.WritersLasNode", "pos": [900, 0], "props": {"filename": "ground_smrf.laz"}}
        ],
        "connections": [
            ("read", "outlier"),
            ("outlier", "smrf"),
            ("smrf", "write")
        ]
    },
    {
        "name": "Ground Classification (CSF)",
        "description": "Cloth Simulation Filter for ground classification - simulates draping a cloth over the point cloud.",
        "nodes": [
            {"id": "read", "type": "Readers.ReadersLasNode", "pos": [0, 0], "props": {"filename": "input.las"}},
            {"id": "outlier", "type": "Filters.FiltersOutlierNode", "pos": [300, 0], "props": {"method": "statistical"}},
            {"id": "csf", "type": "Filters.FiltersCsfNode", "pos": [600, 0], "props": {"resolution": 1.0, "threshold": 0.5, "cloth_resolution": 1.0}},
            {"id": "write", "type": "Writers.WritersLasNode", "pos": [900, 0], "props": {"filename": "ground_csf.laz"}}
        ],
        "connections": [
            ("read", "outlier"),
            ("outlier", "csf"),
            ("csf", "write")
        ]
    },
    {
        "name": "DTM Generation",
        "description": "Generate a Digital Terrain Model (Raster) from LAS - classifies ground and creates elevation raster.",
        "nodes": [
            {"id": "read", "type": "Readers.ReadersLasNode", "pos": [0, 0], "props": {"filename": "input.las"}},
            {"id": "smrf", "type": "Filters.FiltersSmrfNode", "pos": [300, 0], "props": {"scalar": 1.25, "slope": 0.15, "threshold": 0.5}},
            {"id": "ground", "type": "Filters.FiltersRangeNode", "pos": [600, 0], "props": {"limits": "Classification[2:2]"}},
            {"id": "gdal", "type": "Writers.WritersGdalNode", "pos": [900, 0], "props": {"filename": "dtm.tif", "output_type": "min", "resolution": 2.0}}
        ],
        "connections": [
            ("read", "smrf"),
            ("smrf", "ground"),
            ("ground", "gdal")
        ]
    },
    {
        "name": "DSM Generation",
        "description": "Generate a Digital Surface Model (highest points) from LAS - captures top of canopy and buildings.",
        "nodes": [
            {"id": "read", "type": "Readers.ReadersLasNode", "pos": [0, 0], "props": {"filename": "input.las"}},
            {"id": "outlier", "type": "Filters.FiltersOutlierNode", "pos": [300, 0], "props": {"method": "statistical"}},
            {"id": "gdal", "type": "Writers.WritersGdalNode", "pos": [600, 0], "props": {"filename": "dsm.tif", "output_type": "max", "resolution": 2.0}}
        ],
        "connections": [
            ("read", "outlier"),
            ("outlier", "gdal")
        ]
    },
    {
        "name": "Height Above Ground (HAG)",
        "description": "Compute height above ground - normalizes point cloud with ground at Z=0 and objects at their height above terrain.",
        "nodes": [
            {"id": "read", "type": "Readers.ReadersLasNode", "pos": [0, 0], "props": {"filename": "input.las"}},
            {"id": "smrf", "type": "Filters.FiltersSmrfNode", "pos": [300, 0], "props": {"scalar": 1.25, "slope": 0.15, "threshold": 0.5}},
            {"id": "hag", "type": "Filters.FiltersHagNnNode", "pos": [600, 0], "props": {"count": 1}},
            {"id": "ferry", "type": "Filters.FiltersFerryNode", "pos": [900, 0], "props": {"dimensions": "HeightAboveGround=Z"}},
            {"id": "write", "type": "Writers.WritersLasNode", "pos": [1200, 0], "props": {"filename": "hag_normalized.laz"}}
        ],
        "connections": [
            ("read", "smrf"),
            ("smrf", "hag"),
            ("hag", "ferry"),
            ("ferry", "write")
        ]
    }
]