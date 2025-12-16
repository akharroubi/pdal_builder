from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTextBrowser, QTreeWidget, 
    QTreeWidgetItem, QPushButton, QSplitter, QLabel, QFrame
)
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QIcon, QFont

try:
    import qtawesome as qta
    HAS_QTAWESOME = True
except ImportError:
    HAS_QTAWESOME = False


HELP_CONTENT = {
    "Getting Started": {
        "icon": "fa5s.rocket",
        "content": """
<h1>Getting Started with PDAL Pipeline Builder</h1>

<h2>What is PDAL?</h2>
<p>PDAL (Point Data Abstraction Library) is a powerful library for translating and processing 
point cloud data. This application provides a visual interface to build PDAL processing pipelines.</p>

<h2>Basic Workflow</h2>
<ol>
    <li><b>Select a Template</b> or start from scratch</li>
    <li><b>Add Nodes</b> to the canvas (Readers, Filters, Writers)</li>
    <li><b>Connect Nodes</b> by dragging from output to input ports</li>
    <li><b>Configure Properties</b> for each node</li>
    <li><b>Run Pipeline</b> to process your data</li>
</ol>

<h2>Quick Tips</h2>
<ul>
    <li>Right-click on canvas to add nodes</li>
    <li>Press <kbd>Tab</kbd> for quick search</li>
    <li>Press <kbd>F</kbd> to fit view</li>
    <li>Press <kbd>Ctrl+S</kbd> to save project</li>
    <li>Use templates for common workflows</li>
</ul>
"""
    },
    
    "Node Types": {
        "icon": "fa5s.sitemap",
        "content": """
<h1>Understanding Node Types</h1>

<h2>Readers (Green)</h2>
<p>Readers load point cloud data from various formats:</p>
<ul>
    <li><b>LAS/LAZ Reader</b> - ASPRS LAS format files</li>
    <li><b>E57 Reader</b> - ASTM E57 format</li>
    <li><b>PLY Reader</b> - Stanford PLY format</li>
    <li><b>Text/CSV Reader</b> - Delimited text files</li>
    <li><b>GDAL Reader</b> - Raster data as point cloud</li>
</ul>

<h2>Filters (Blue/Purple)</h2>
<p>Filters process and transform point cloud data:</p>
<ul>
    <li><b>Outlier Filter</b> - Remove statistical outliers</li>
    <li><b>SMRF/CSF/PMF Ground</b> - Ground classification</li>
    <li><b>Range Filter</b> - Filter by dimension values</li>
    <li><b>Crop</b> - Spatial cropping by bounds or polygon</li>
    <li><b>Reprojection</b> - Transform coordinate systems</li>
    <li><b>HAG (Height Above Ground)</b> - Normalize heights</li>
    <li><b>Decimation/Voxel Grid</b> - Reduce point density</li>
</ul>

<h2>Writers (Red)</h2>
<p>Writers export processed data to various formats:</p>
<ul>
    <li><b>LAS Writer</b> - Save as LAS/LAZ</li>
    <li><b>GDAL Writer</b> - Export rasters (DTM/DSM)</li>
    <li><b>PLY Writer</b> - Export mesh or points</li>
    <li><b>Text/CSV Writer</b> - Export to text format</li>
</ul>
"""
    },
    
    "Common Workflows": {
        "icon": "fa5s.tasks",
        "content": """
<h1>Common Workflows</h1>

<h2>Ground Classification</h2>
<p>Classify ground points for DTM generation:</p>
<ol>
    <li>Read LAS/LAZ file</li>
    <li>Remove outliers (optional)</li>
    <li>Apply ground filter (SMRF, CSF, or PMF)</li>
    <li>Filter to ground class (Classification[2:2])</li>
    <li>Write results</li>
</ol>

<h2>DTM/DSM Generation</h2>
<p>Generate raster elevation models:</p>
<ol>
    <li>Read LAS file</li>
    <li>For DTM: Classify ground → Filter ground points</li>
    <li>For DSM: Optionally remove outliers</li>
    <li>Use GDAL Writer with appropriate output_type (min for DTM, max for DSM)</li>
</ol>

<h2>Height Above Ground (HAG)</h2>
<p>Normalize point cloud to ground level:</p>
<ol>
    <li>Read LAS file</li>
    <li>Classify ground (SMRF/CSF/PMF)</li>
    <li>Apply HAG filter (NO range filter before this!)</li>
    <li>Use Ferry to copy HeightAboveGround to Z</li>
    <li>Write normalized point cloud</li>
</ol>

<h2>Point Cloud Cropping</h2>
<p>Extract subset of data:</p>
<ol>
    <li>Read LAS file</li>
    <li>Apply Crop filter with:
        <ul>
            <li>Bounds: ([xmin, xmax], [ymin, ymax])</li>
            <li>Polygon: WKT string</li>
            <li>OGR: Shapefile path</li>
        </ul>
    </li>
    <li>Write cropped data</li>
</ol>
"""
    },
    
    "File Formats": {
        "icon": "fa5s.file",
        "content": """
<h1>Supported File Formats</h1>

<h2>Input Formats</h2>
<table border="1" cellpadding="5" style="border-collapse: collapse;">
<tr><th>Format</th><th>Extension</th><th>Description</th></tr>
<tr><td>LAS/LAZ</td><td>.las, .laz</td><td>ASPRS LiDAR format (compressed LAZ)</td></tr>
<tr><td>COPC</td><td>.copc.laz</td><td>Cloud Optimized Point Cloud</td></tr>
<tr><td>E57</td><td>.e57</td><td>ASTM E57 3D imaging format</td></tr>
<tr><td>PLY</td><td>.ply</td><td>Stanford PLY polygon format</td></tr>
<tr><td>Text/CSV</td><td>.txt, .csv, .xyz</td><td>Delimited text files</td></tr>
<tr><td>PTS</td><td>.pts</td><td>Leica PTS format</td></tr>
<tr><td>PCD</td><td>.pcd</td><td>Point Cloud Library format</td></tr>
<tr><td>BPF</td><td>.bpf</td><td>NGA Binary Point Format</td></tr>
<tr><td>OBJ</td><td>.obj</td><td>Wavefront OBJ mesh</td></tr>
<tr><td>GeoTIFF</td><td>.tif, .tiff</td><td>Raster data as point cloud</td></tr>
</table>

<h2>Output Formats</h2>
<table border="1" cellpadding="5" style="border-collapse: collapse;">
<tr><th>Format</th><th>Extension</th><th>Use Case</th></tr>
<tr><td>LAS/LAZ</td><td>.las, .laz</td><td>Point cloud storage</td></tr>
<tr><td>COPC</td><td>.copc.laz</td><td>Web-optimized point cloud</td></tr>
<tr><td>GeoTIFF</td><td>.tif</td><td>DTM/DSM raster output</td></tr>
<tr><td>PLY</td><td>.ply</td><td>Mesh or point cloud export</td></tr>
<tr><td>CSV</td><td>.csv</td><td>Text export for analysis</td></tr>
<tr><td>Shapefile</td><td>.shp</td><td>Boundary/footprint polygons</td></tr>
<tr><td>GeoPackage</td><td>.gpkg</td><td>Modern vector format</td></tr>
</table>
"""
    },
    
    "Coordinate Systems": {
        "icon": "fa5s.globe",
        "content": """
<h1>Working with Coordinate Systems</h1>

<h2>Understanding CRS</h2>
<p>Coordinate Reference Systems (CRS) define how coordinates map to real-world locations.</p>

<h2>Common EPSG Codes</h2>
<ul>
    <li><b>EPSG:4326</b> - WGS84 Geographic (Latitude/Longitude)</li>
    <li><b>EPSG:3857</b> - Web Mercator (Google Maps)</li>
    <li><b>EPSG:32601-32660</b> - UTM Northern Hemisphere</li>
    <li><b>EPSG:32701-32760</b> - UTM Southern Hemisphere</li>
    <li><b>EPSG:2154</b> - Lambert 93 (France)</li>
    <li><b>EPSG:27700</b> - British National Grid</li>
</ul>

<h2>Reprojection Filter</h2>
<p>Use the Reprojection filter to transform coordinates:</p>
<ul>
    <li><b>in_srs</b> - Source CRS (optional if defined in file)</li>
    <li><b>out_srs</b> - Target CRS (required)</li>
</ul>

<h2>Tips</h2>
<ul>
    <li>Always ensure your data has a defined CRS</li>
    <li>Match CRS when combining multiple datasets</li>
    <li>Use projected CRS (meters) for distance calculations</li>
    <li>Geographic CRS (degrees) for global data</li>
</ul>
"""
    },
    
    "Troubleshooting": {
        "icon": "fa5s.wrench",
        "content": """
<h1>Troubleshooting Common Issues</h1>

<h2>Pipeline Won't Run</h2>
<ul>
    <li>Check that PDAL is installed: <code>pdal --version</code></li>
    <li>Verify all file paths are correct</li>
    <li>Ensure nodes are properly connected</li>
    <li>Check validation warnings before running</li>
</ul>

<h2>Out of Memory</h2>
<ul>
    <li>Process large files in chunks</li>
    <li>Use decimation or voxel grid to reduce density</li>
    <li>Increase resolution for raster outputs</li>
    <li>Close other applications</li>
</ul>

<h2>Incorrect Results</h2>
<ul>
    <li>Verify coordinate systems match</li>
    <li>Check filter parameters (especially thresholds)</li>
    <li>Ensure correct classification values</li>
    <li>Review filter order (sequence matters!)</li>
</ul>

<h2>Slow Performance</h2>
<ul>
    <li>Use LAZ compression to reduce I/O</li>
    <li>Avoid unnecessary filters</li>
    <li>Process smaller areas first to test</li>
    <li>Consider using COPC for streaming</li>
</ul>

<h2>File Not Found Errors</h2>
<ul>
    <li>Use absolute paths, not relative</li>
    <li>Check for spaces in path names</li>
    <li>Verify file permissions</li>
    <li>Ensure output directory exists</li>
</ul>

<h2>Getting Help</h2>
<ul>
    <li>Check PDAL documentation: <a href="https://pdal.io">https://pdal.io</a></li>
    <li>Review log files in the logs/ directory</li>
    <li>Export pipeline JSON for debugging</li>
    <li>Test with smaller sample data</li>
</ul>
"""
    },
    
    "Keyboard Shortcuts": {
        "icon": "fa5s.keyboard",
        "content": """
<h1>Keyboard Shortcuts</h1>

<h2>Canvas Navigation</h2>
<table border="1" cellpadding="5" style="border-collapse: collapse;">
<tr><th>Shortcut</th><th>Action</th></tr>
<tr><td><kbd>Tab</kbd></td><td>Quick node search</td></tr>
<tr><td><kbd>F</kbd></td><td>Fit all nodes in view</td></tr>
<tr><td><kbd>Ctrl + Z</kbd></td><td>Undo last action</td></tr>
<tr><td><kbd>Ctrl + Shift + Z</kbd></td><td>Redo action</td></tr>
<tr><td><kbd>Delete</kbd></td><td>Delete selected nodes</td></tr>
<tr><td><kbd>Middle Mouse</kbd></td><td>Pan canvas</td></tr>
<tr><td><kbd>Mouse Wheel</kbd></td><td>Zoom in/out</td></tr>
</table>

<h2>File Operations</h2>
<table border="1" cellpadding="5" style="border-collapse: collapse;">
<tr><th>Shortcut</th><th>Action</th></tr>
<tr><td><kbd>Ctrl + S</kbd></td><td>Save project</td></tr>
<tr><td><kbd>Ctrl + O</kbd></td><td>Open project</td></tr>
<tr><td><kbd>Ctrl + N</kbd></td><td>New window</td></tr>
<tr><td><kbd>Ctrl + E</kbd></td><td>Export JSON</td></tr>
</table>

<h2>Pipeline Execution</h2>
<table border="1" cellpadding="5" style="border-collapse: collapse;">
<tr><th>Shortcut</th><th>Action</th></tr>
<tr><td><kbd>F5</kbd></td><td>Run pipeline</td></tr>
<tr><td><kbd>Esc</kbd></td><td>Stop running pipeline</td></tr>
</table>
"""
    },
    
    "Filter Reference": {
        "icon": "fa5s.filter",
        "content": """
<h1>Filter Reference Guide</h1>

<h2>Ground Classification Filters</h2>

<h3>SMRF (Simple Morphological Filter)</h3>
<p>Fast and reliable ground classification.</p>
<ul>
    <li><b>scalar</b> - Elevation scalar (1.25 default)</li>
    <li><b>slope</b> - Slope threshold (0.15 default)</li>
    <li><b>threshold</b> - Elevation threshold (0.5 default)</li>
    <li><b>window</b> - Window radius (18.0 default)</li>
</ul>

<h3>CSF (Cloth Simulation Filter)</h3>
<p>Simulates cloth draped over terrain.</p>
<ul>
    <li><b>resolution</b> - Cloth resolution (1.0 default)</li>
    <li><b>threshold</b> - Classification threshold (0.5 default)</li>
    <li><b>smooth</b> - Smooth the cloth (true default)</li>
</ul>

<h3>PMF (Progressive Morphological Filter)</h3>
<p>Progressive ground classification.</p>
<ul>
    <li><b>max_window_size</b> - Maximum window size (33.0 default)</li>
    <li><b>slope</b> - Slope threshold (1.0 default)</li>
</ul>

<h2>Noise Removal Filters</h2>

<h3>Outlier Filter</h3>
<p>Remove statistical outliers or isolated points.</p>
<ul>
    <li><b>method</b> - "statistical" or "radius"</li>
    <li><b>mean_k</b> - Neighbor count for statistical (8 default)</li>
    <li><b>multiplier</b> - Std dev multiplier (3.0 default)</li>
    <li><b>radius</b> - Search radius for radius method</li>
    <li><b>min_k</b> - Min neighbors in radius (4 default)</li>
</ul>

<h3>Range Filter</h3>
<p>Filter points by dimension values.</p>
<ul>
    <li><b>limits</b> - "Dimension[min:max]"</li>
    <li>Examples: "Classification[2:2]", "Z[0:100]", "Intensity[50:]"</li>
</ul>

<h2>Spatial Filters</h2>

<h3>Crop Filter</h3>
<p>Extract spatial subset of points.</p>
<ul>
    <li><b>bounds</b> - "([xmin, xmax], [ymin, ymax])"</li>
    <li><b>polygon</b> - WKT polygon string</li>
    <li><b>ogr</b> - Path to shapefile/vector file</li>
    <li><b>outside</b> - Keep points outside (false default)</li>
</ul>

<h2>Downsampling Filters</h2>

<h3>Decimation</h3>
<p>Keep every Nth point.</p>
<ul>
    <li><b>step</b> - Keep every Nth point (10 default)</li>
</ul>

<h3>Voxel Grid</h3>
<p>Uniform voxel-based downsampling.</p>
<ul>
    <li><b>leaf_x, leaf_y, leaf_z</b> - Voxel size in each dimension</li>
</ul>
"""
    }
}


class HelpDialog(QDialog):
    """Comprehensive in-app help system."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("PDAL Pipeline Builder - Help")
        self.resize(900, 700)
        
        self.setup_ui()
        self.load_default_content()
        
        # Apply dark theme
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0a1628,
                    stop:0.5 #132840,
                    stop:1 #0a1628
                );
                color: #e8f0ff;
            }
            QTreeWidget {
                background: rgba(30, 30, 50, 0.8);
                border: 1px solid #2d5a8c;
                border-radius: 4px;
                color: #e8f0ff;
                font-size: 12px;
            }
            QTreeWidget::item {
                padding: 8px;
                border-radius: 4px;
            }
            QTreeWidget::item:selected {
                background: rgba(59, 130, 246, 0.4);
            }
            QTreeWidget::item:hover {
                background: rgba(59, 130, 246, 0.2);
            }
            QTextBrowser {
                background: rgba(30, 30, 50, 0.8);
                border: 1px solid #2d5a8c;
                border-radius: 4px;
                color: #e8f0ff;
                padding: 15px;
                font-size: 13px;
            }
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2563eb,
                    stop:1 #1e40af
                );
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3b82f6,
                    stop:1 #2563eb
                );
            }
        """)
    
    def setup_ui(self):
        """Setup the help dialog UI."""
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Title
        title = QLabel("📚 Help & Documentation")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Splitter for tree and content
        splitter = QSplitter(Qt.Horizontal)
        layout.addWidget(splitter)
        
        # Tree widget for navigation
        self.tree = QTreeWidget()
        self.tree.setHeaderLabel("Topics")
        self.tree.setMinimumWidth(200)
        self.tree.itemClicked.connect(self.on_topic_selected)
        splitter.addWidget(self.tree)
        
        # Text browser for content
        self.content_browser = QTextBrowser()
        self.content_browser.setOpenExternalLinks(True)
        splitter.addWidget(self.content_browser)
        
        # Set splitter proportions
        splitter.setSizes([250, 650])
        
        # Buttons
        button_layout = QHBoxLayout()
        
        btn_close = QPushButton("Close")
        if HAS_QTAWESOME:
            btn_close.setIcon(qta.icon('fa5s.times', color='white'))
        btn_close.clicked.connect(self.accept)
        
        button_layout.addStretch()
        button_layout.addWidget(btn_close)
        layout.addLayout(button_layout)
        
        # Populate tree
        self.populate_tree()
    
    def populate_tree(self):
        """Populate the help topics tree."""
        for topic, data in HELP_CONTENT.items():
            item = QTreeWidgetItem([topic])
            if HAS_QTAWESOME and 'icon' in data:
                item.setIcon(0, qta.icon(data['icon'], color='#3b82f6'))
            self.tree.addTopLevelItem(item)
    
    def load_default_content(self):
        """Load the default help content."""
        first_topic = list(HELP_CONTENT.keys())[0]
        self.load_content(first_topic)
        self.tree.setCurrentItem(self.tree.topLevelItem(0))
    
    def on_topic_selected(self, item, column):
        """Handle topic selection."""
        topic = item.text(0)
        self.load_content(topic)
    
    def load_content(self, topic: str):
        """Load content for a specific topic."""
        if topic in HELP_CONTENT:
            content = HELP_CONTENT[topic]['content']
            
            # Apply HTML styling
            styled_content = f"""
            <html>
            <head>
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; }}
                h1 {{ color: #3b82f6; border-bottom: 2px solid #3b82f6; padding-bottom: 10px; }}
                h2 {{ color: #60a5fa; margin-top: 20px; }}
                h3 {{ color: #93c5fd; }}
                code {{ background: rgba(0, 0, 0, 0.3); padding: 2px 6px; border-radius: 3px; font-family: Consolas, monospace; }}
                pre {{ background: rgba(0, 0, 0, 0.3); padding: 10px; border-radius: 6px; overflow-x: auto; }}
                kbd {{ 
                    background: #1e40af; 
                    padding: 3px 8px; 
                    border-radius: 4px; 
                    border: 1px solid #3b82f6;
                    font-family: Consolas, monospace;
                    font-size: 11px;
                }}
                table {{ border-collapse: collapse; width: 100%; margin: 10px 0; }}
                th {{ background: rgba(59, 130, 246, 0.3); padding: 10px; text-align: left; }}
                td {{ padding: 8px; }}
                tr:nth-child(even) {{ background: rgba(255, 255, 255, 0.05); }}
                a {{ color: #60a5fa; }}
                ul, ol {{ margin-left: 20px; }}
                li {{ margin: 5px 0; }}
            </style>
            </head>
            <body>
            {content}
            </body>
            </html>
            """
            
            self.content_browser.setHtml(styled_content)


# Tooltip helper function
def get_stage_tooltip(stage_type: str) -> str:
    """Get tooltip text for a specific stage type."""
    tooltips = {
        'readers.las': 'Read ASPRS LAS/LAZ point cloud files. Supports LAS 1.0-1.4 and compressed LAZ format.',
        'readers.e57': 'Read ASTM E57 3D imaging data files commonly used for terrestrial laser scanning.',
        'readers.copc': 'Read Cloud Optimized Point Cloud files for efficient streaming and web viewing.',
        'readers.text': 'Read delimited text files (CSV, TXT, XYZ) with point cloud data.',
        'filters.outlier': 'Remove outlier points using statistical or radius-based methods.',
        'filters.smrf': 'Simple Morphological Filter for ground classification. Fast and reliable.',
        'filters.csf': 'Cloth Simulation Filter for ground classification. Good for complex terrain.',
        'filters.pmf': 'Progressive Morphological Filter for ground classification.',
        'filters.range': 'Filter points based on dimension value ranges (e.g., Classification[2:2]).',
        'filters.crop': 'Crop points spatially using bounds, WKT polygon, or shapefile.',
        'filters.reprojection': 'Transform point cloud to different coordinate reference system.',
        'filters.hag_nn': 'Compute Height Above Ground using nearest neighbor ground points.',
        'filters.decimation': 'Reduce point density by keeping every Nth point.',
        'filters.voxelgrid': 'Downsample using voxel grid for uniform point distribution.',
        'filters.ferry': 'Copy dimension values from one dimension to another.',
        'filters.hexbin': 'Extract boundary polygon from point cloud using hexagonal binning.',
        'writers.las': 'Write point cloud to LAS or compressed LAZ format.',
        'writers.gdal': 'Write raster output (DTM/DSM) using GDAL. Supports various statistics.',
        'writers.ply': 'Write point cloud or mesh to Stanford PLY format.',
        'writers.text': 'Export point cloud data to CSV or TXT format.',
    }
    
    return tooltips.get(stage_type, 'PDAL processing stage')


def get_parameter_tooltip(stage_type: str, param_name: str) -> str:
    """Get tooltip text for a specific parameter."""
    param_tooltips = {
        'filters.outlier': {
            'method': 'Statistical: mean distance to K neighbors\nRadius: min neighbors within radius',
            'mean_k': 'Number of neighbors to consider for statistical method',
            'multiplier': 'Standard deviation multiplier threshold',
            'radius': 'Search radius for radius method',
            'min_k': 'Minimum neighbors required within radius'
        },
        'filters.range': {
            'limits': 'Format: "Dimension[min:max]"\nExamples:\n  Classification[2:2] (ground only)\n  Z[0:100] (height range)\n  Intensity[50:] (min threshold)'
        },
        'filters.crop': {
            'bounds': 'Format: ([xmin, xmax], [ymin, ymax])\nExample: ([0, 1000], [0, 1000])',
            'polygon': 'WKT polygon string\nExample: POLYGON((0 0, 100 0, 100 100, 0 100, 0 0))',
            'ogr': 'Path to shapefile (.shp) or other OGR-readable vector file',
            'outside': 'If true, keeps points OUTSIDE the boundary'
        },
        'writers.gdal': {
            'resolution': 'Cell size in coordinate system units. Larger values = coarser output.',
            'output_type': 'min: Minimum (DTM)\nmax: Maximum (DSM)\nmean: Average\nidw: Inverse Distance Weighted'
        }
    }
    
    stage_params = param_tooltips.get(stage_type, {})
    return stage_params.get(param_name, '')
