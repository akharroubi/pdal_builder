import os
import json
from pathlib import Path
from typing import Tuple, Optional, Dict, List
import psutil

try:
    import laspy
    HAS_LASPY = True
except ImportError:
    HAS_LASPY = False

try:
    from osgeo import gdal, osr
    HAS_GDAL = True
except ImportError:
    HAS_GDAL = False


class ValidationResult:
    def __init__(self, valid: bool, message: str, severity: str = "error", details: Dict = None):
        self.valid = valid
        self.message = message
        self.severity = severity  # "error", "warning", "info"
        self.details = details or {}
    
    def __bool__(self):
        return self.valid


class PipelineValidator:
    
    SUPPORTED_FORMATS = {
        'readers': ['.las', '.laz', '.e57', '.ply', '.txt', '.csv', '.xyz', '.pts', '.pcd', '.bpf', '.obj', '.tif', '.tiff', '.copc.laz'],
        'writers': ['.las', '.laz', '.e57', '.ply', '.txt', '.csv', '.pcd', '.bpf', '.tif', '.tiff', '.copc.laz', '.gpkg', '.shp']
    }
    
    MEMORY_THRESHOLD_GB = 0.5  # Warn if less than 500MB available
    LARGE_FILE_SIZE_MB = 500  # Warn for files larger than 500MB
    
    @staticmethod
    def validate_file_exists(filepath: str) -> ValidationResult:
        """Check if a file exists and is accessible."""
        if not filepath or filepath.strip() == '':
            return ValidationResult(False, "File path is empty", "error")
        
        path = Path(filepath)
        
        if not path.exists():
            return ValidationResult(False, f"File does not exist: {filepath}", "error")
        
        if not path.is_file():
            return ValidationResult(False, f"Path is not a file: {filepath}", "error")
        
        if not os.access(filepath, os.R_OK):
            return ValidationResult(False, f"File is not readable: {filepath}", "error")
        
        return ValidationResult(True, "File exists and is accessible", "info")
    
    @staticmethod
    def validate_file_format(filepath: str, expected_type: str = 'reader') -> ValidationResult:
        """Validate that the file format is supported."""
        if not filepath:
            return ValidationResult(False, "File path is empty", "error")
        
        path = Path(filepath)
        ext = ''.join(path.suffixes).lower()  # Handle .copc.laz
        
        supported = PipelineValidator.SUPPORTED_FORMATS.get(expected_type + 's', [])
        
        if ext not in supported:
            return ValidationResult(
                False, 
                f"Unsupported file format: {ext}\nSupported formats: {', '.join(supported)}", 
                "error"
            )
        
        return ValidationResult(True, f"Format {ext} is supported", "info")
    
    @staticmethod
    def check_file_size(filepath: str) -> ValidationResult:
        """Check file size and warn if it's large."""
        try:
            size_bytes = os.path.getsize(filepath)
            size_mb = size_bytes / (1024 * 1024)
            size_gb = size_mb / 1024
            
            details = {
                'size_bytes': size_bytes,
                'size_mb': round(size_mb, 2),
                'size_gb': round(size_gb, 2)
            }
            
            if size_mb > PipelineValidator.LARGE_FILE_SIZE_MB:
                return ValidationResult(
                    True,
                    f"Large file detected: {size_gb:.2f} GB. Processing may take considerable time.",
                    "warning",
                    details
                )
            
            return ValidationResult(True, f"File size: {size_mb:.2f} MB", "info", details)
        
        except Exception as e:
            return ValidationResult(False, f"Could not determine file size: {str(e)}", "warning")
    
    @staticmethod
    def check_available_memory() -> ValidationResult:
        """Check system memory availability."""
        try:
            memory = psutil.virtual_memory()
            available_gb = memory.available / (1024**3)
            total_gb = memory.total / (1024**3)
            percent_used = memory.percent
            
            details = {
                'available_gb': round(available_gb, 2),
                'total_gb': round(total_gb, 2),
                'percent_used': percent_used
            }
            
            if available_gb < PipelineValidator.MEMORY_THRESHOLD_GB:
                return ValidationResult(
                    True,
                    f"Low memory warning: Only {available_gb:.2f} GB available ({percent_used:.1f}% used)",
                    "warning",
                    details
                )
            
            return ValidationResult(
                True, 
                f"Memory: {available_gb:.2f} GB available of {total_gb:.2f} GB ({100-percent_used:.1f}% free)", 
                "info",
                details
            )
        
        except Exception as e:
            return ValidationResult(True, f"Could not check memory: {str(e)}", "info")
    
    @staticmethod
    def validate_las_file(filepath: str) -> ValidationResult:
        """Validate LAS/LAZ file structure and extract metadata."""
        if not HAS_LASPY:
            return ValidationResult(True, "laspy not available for validation", "info")
        
        try:
            las = laspy.read(filepath)
            
            details = {
                'point_count': len(las.points),
                'point_format': las.point_format.id,
                'version': f"{las.header.version.major}.{las.header.version.minor}",
                'has_gps_time': 'gps_time' in las.point_format.dimension_names,
                'has_rgb': 'red' in las.point_format.dimension_names,
                'crs': str(las.header.parse_crs()) if hasattr(las.header, 'parse_crs') else 'Unknown'
            }
            
            # Check for coordinate system
            if details['crs'] == 'Unknown' or details['crs'] == 'None':
                return ValidationResult(
                    True,
                    f"LAS file valid ({details['point_count']:,} points) but no CRS defined",
                    "warning",
                    details
                )
            
            return ValidationResult(
                True,
                f"LAS file valid: {details['point_count']:,} points, CRS: {details['crs']}",
                "info",
                details
            )
        
        except Exception as e:
            return ValidationResult(False, f"Invalid LAS/LAZ file: {str(e)}", "error")
    
    @staticmethod
    def validate_raster(filepath: str) -> ValidationResult:
        """Validate raster file and extract metadata."""
        if not HAS_GDAL:
            return ValidationResult(True, "GDAL not available for validation", "info")
        
        try:
            ds = gdal.Open(filepath)
            if ds is None:
                return ValidationResult(False, "Could not open raster file with GDAL", "error")
            
            srs = osr.SpatialReference(wkt=ds.GetProjection())
            
            details = {
                'width': ds.RasterXSize,
                'height': ds.RasterYSize,
                'bands': ds.RasterCount,
                'driver': ds.GetDriver().ShortName,
                'crs': srs.GetAttrValue('AUTHORITY', 1) if srs.GetAttrValue('AUTHORITY', 1) else 'Unknown'
            }
            
            ds = None  # Close dataset
            
            if details['crs'] == 'Unknown':
                return ValidationResult(
                    True,
                    f"Raster valid ({details['width']}x{details['height']}, {details['bands']} bands) but no CRS defined",
                    "warning",
                    details
                )
            
            return ValidationResult(
                True,
                f"Raster valid: {details['width']}x{details['height']}, {details['bands']} bands, EPSG:{details['crs']}",
                "info",
                details
            )
        
        except Exception as e:
            return ValidationResult(False, f"Invalid raster file: {str(e)}", "error")
    
    @staticmethod
    def validate_output_path(filepath: str) -> ValidationResult:
        """Validate that output path is writable."""
        if not filepath or filepath.strip() == '':
            return ValidationResult(False, "Output path is empty", "error")
        
        path = Path(filepath)
        parent = path.parent
        
        # Create parent directory if it doesn't exist
        try:
            parent.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            return ValidationResult(False, f"Cannot create output directory: {str(e)}", "error")
        
        # Check if file already exists
        if path.exists():
            return ValidationResult(
                True,
                f"Output file exists and will be overwritten: {filepath}",
                "warning"
            )
        
        # Check if directory is writable
        if not os.access(parent, os.W_OK):
            return ValidationResult(False, f"Output directory is not writable: {parent}", "error")
        
        return ValidationResult(True, "Output path is valid", "info")
    
    @staticmethod
    def validate_pipeline_json(json_str: str) -> ValidationResult:
        """Validate pipeline JSON structure."""
        try:
            pipeline = json.loads(json_str)
            
            if not isinstance(pipeline, (dict, list)):
                return ValidationResult(False, "Pipeline must be a JSON object or array", "error")
            
            # Extract stages
            stages = []
            if isinstance(pipeline, dict) and 'pipeline' in pipeline:
                stages = pipeline['pipeline']
            elif isinstance(pipeline, list):
                stages = pipeline
            
            if not stages:
                return ValidationResult(False, "Pipeline has no stages", "error")
            
            # Check for at least one reader and one writer
            has_reader = any('readers.' in stage.get('type', '') for stage in stages if isinstance(stage, dict))
            has_writer = any('writers.' in stage.get('type', '') for stage in stages if isinstance(stage, dict))
            
            if not has_reader:
                return ValidationResult(False, "Pipeline must have at least one reader", "error")
            
            if not has_writer:
                return ValidationResult(
                    True,
                    "Pipeline has no writer - results will not be saved",
                    "warning"
                )
            
            return ValidationResult(True, f"Pipeline structure valid ({len(stages)} stages)", "info")
        
        except json.JSONDecodeError as e:
            return ValidationResult(False, f"Invalid JSON: {str(e)}", "error")
        except Exception as e:
            return ValidationResult(False, f"Pipeline validation error: {str(e)}", "error")
    
    @staticmethod
    def validate_coordinate_systems(input_crs: str, output_crs: str) -> ValidationResult:
        """Check coordinate system compatibility."""
        if not HAS_GDAL:
            return ValidationResult(True, "GDAL not available for CRS validation", "info")
        
        try:
            if input_crs and output_crs and input_crs != output_crs:
                return ValidationResult(
                    True,
                    f"CRS transformation required: {input_crs} → {output_crs}",
                    "info"
                )
            
            return ValidationResult(True, "Coordinate systems compatible", "info")
        
        except Exception as e:
            return ValidationResult(True, f"Could not validate CRS: {str(e)}", "warning")
    
    @staticmethod
    def validate_full_pipeline(pipeline_json: str, nodes_data: List[Dict]) -> List[ValidationResult]:
        """Run comprehensive validation on a complete pipeline."""
        results = []
        
        # Validate JSON structure
        results.append(PipelineValidator.validate_pipeline_json(pipeline_json))
        
        # Check system resources
        results.append(PipelineValidator.check_available_memory())
        
        # Validate input/output files from nodes
        for node in nodes_data:
            node_type = node.get('type', '')
            props = node.get('properties', {})
            
            # Check input files
            if 'filename' in props and props['filename']:
                filepath = props['filename']
                
                # File existence
                file_check = PipelineValidator.validate_file_exists(filepath)
                if file_check:
                    results.append(file_check)
                    
                    # Format validation
                    results.append(PipelineValidator.validate_file_format(filepath, 'reader'))
                    
                    # Size check
                    results.append(PipelineValidator.check_file_size(filepath))
                    
                    # Format-specific validation
                    ext = Path(filepath).suffix.lower()
                    if ext in ['.las', '.laz']:
                        results.append(PipelineValidator.validate_las_file(filepath))
                    elif ext in ['.tif', '.tiff']:
                        results.append(PipelineValidator.validate_raster(filepath))
                else:
                    results.append(file_check)
            
            # Check output files
            if 'writers.' in node_type.lower():
                if 'filename' in props and props['filename']:
                    results.append(PipelineValidator.validate_output_path(props['filename']))
        
        return results
