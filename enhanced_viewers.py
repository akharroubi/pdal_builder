"""
Enhanced Multi-Format Data Viewers for PDAL Pipeline Builder
Supports: Point Clouds, Meshes, Rasters (2D/2.5D), Shapefiles
Production-ready with professional controls and interactions
"""
import os
import numpy as np
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, 
                                QCheckBox, QPushButton, QSlider, QSpinBox, QGroupBox,
                                QTabWidget, QWidget, QTextEdit, QSplitter)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont

try:
    import pyvista as pv
    from pyvistaqt import QtInteractor
    import vtk
    pv.global_theme.show_edges = False
    vtk.vtkObject.GlobalWarningDisplayOff()
    HAS_PYVISTA = True
except ImportError:
    HAS_PYVISTA = False

try:
    import laspy
    HAS_LASPY = True
except ImportError:
    HAS_LASPY = False

try:
    import rasterio
    from rasterio.plot import show as rasterio_show
    HAS_RASTERIO = True
except ImportError:
    HAS_RASTERIO = False

try:
    import geopandas as gpd
    import shapely
    HAS_GEOPANDAS = True
except ImportError:
    HAS_GEOPANDAS = False

try:
    import matplotlib
    matplotlib.use('Qt5Agg')
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
    from matplotlib.figure import Figure
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


class UniversalDataViewer(QDialog):
    """
    Universal data viewer that automatically detects format and uses appropriate visualization
    """
    
    def __init__(self, filename, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Data Viewer: {os.path.basename(filename)}")
        self.resize(1400, 900)
        self.setStyleSheet("""
            QDialog { background-color: #1e1e1e; color: #e0e0e0; }
            QGroupBox { 
                border: 2px solid #3d3d3d; 
                border-radius: 6px; 
                margin-top: 12px; 
                padding-top: 12px;
                font-weight: bold;
                color: #3b82f6;
            }
            QGroupBox::title { 
                subcontrol-origin: margin; 
                left: 10px; 
                padding: 0 5px; 
            }
        """)
        
        self.filename = filename
        self.file_ext = os.path.splitext(filename)[1].lower()
        self.data_type = self._detect_data_type()
        
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)
        
        if not HAS_PYVISTA:
            self.layout.addWidget(QLabel("PyVista not installed. Run: pip install pyvista pyvistaqt"))
            return
        
        # Create main splitter for controls and viewer
        self.splitter = QSplitter(Qt.Horizontal)
        self.layout.addWidget(self.splitter)
        
        # Left panel: Controls
        self.controls_widget = self._create_controls_panel()
        self.splitter.addWidget(self.controls_widget)
        
        # Right panel: Viewer
        self.viewer_widget = QWidget()
        self.viewer_layout = QVBoxLayout()
        self.viewer_widget.setLayout(self.viewer_layout)
        
        # Info bar
        self._create_info_bar()
        
        # 3D Viewer
        self.plotter = QtInteractor(self.viewer_widget)
        self.viewer_layout.addWidget(self.plotter.interactor)
        
        self.splitter.addWidget(self.viewer_widget)
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 4)
        
        # Data storage
        self.mesh = None
        self.actor = None
        self.current_exaggeration = 1.0
        self.point_size = 2
        self.metadata = {}
        
        # Load and visualize
        self._load_and_visualize()
    
    def _detect_data_type(self):
        """Detect data type from file extension"""
        ext = self.file_ext
        
        if ext in ['.las', '.laz', '.e57', '.xyz', '.pts', '.pcd']:
            return 'pointcloud'
        elif ext in ['.tif', '.tiff', '.geotiff', '.asc', '.dem', '.hgt', '.img']:
            return 'raster'
        elif ext in ['.shp', '.geojson', '.json', '.kml', '.kmz', '.gpkg']:
            return 'vector'
        elif ext in ['.obj', '.stl', '.ply', '.vtk', '.vtp', '.vtu']:
            return 'mesh'
        else:
            return 'unknown'
    
    def _create_info_bar(self):
        """Create information bar"""
        info_frame = QWidget()
        info_frame.setStyleSheet("""
            QWidget { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2563eb, stop:1 #1e40af);
                border-radius: 4px;
                padding: 8px;
            }
            QLabel { background: transparent; color: white; font-weight: bold; }
        """)
        info_layout = QHBoxLayout()
        info_frame.setLayout(info_layout)
        
        self.type_label = QLabel(f"📊 Type: {self.data_type.upper()}")
        self.points_label = QLabel("Points: -")
        self.bounds_label = QLabel("Bounds: -")
        
        info_layout.addWidget(self.type_label)
        info_layout.addWidget(QLabel("|"))
        info_layout.addWidget(self.points_label)
        info_layout.addWidget(QLabel("|"))
        info_layout.addWidget(self.bounds_label)
        info_layout.addStretch()
        
        self.viewer_layout.addWidget(info_frame)
    
    def _create_controls_panel(self):
        """Create comprehensive controls panel"""
        controls = QWidget()
        controls.setFixedWidth(320)
        controls_layout = QVBoxLayout()
        controls.setLayout(controls_layout)
        
        # Title
        title = QLabel("Visualization Controls")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #3b82f6; padding: 10px;")
        controls_layout.addWidget(title)
        
        # Rendering Group
        render_group = QGroupBox("Rendering")
        render_layout = QVBoxLayout()
        
        # Color by
        color_layout = QHBoxLayout()
        color_layout.addWidget(QLabel("Color By:"))
        self.scalar_selector = QComboBox()
        self.scalar_selector.setStyleSheet("background: #2d2d2d; border: 1px solid #3d3d3d; padding: 4px;")
        self.scalar_selector.currentTextChanged.connect(self._on_scalar_changed)
        color_layout.addWidget(self.scalar_selector)
        render_layout.addLayout(color_layout)
        
        # Colormap
        cmap_layout = QHBoxLayout()
        cmap_layout.addWidget(QLabel("Colormap:"))
        self.cmap_selector = QComboBox()
        self.cmap_selector.addItems(['viridis', 'plasma', 'inferno', 'magma', 'cividis', 
                                      'terrain', 'rainbow', 'jet', 'gray', 'hot', 'cool'])
        self.cmap_selector.setStyleSheet("background: #2d2d2d; border: 1px solid #3d3d3d; padding: 4px;")
        self.cmap_selector.currentTextChanged.connect(self._on_cmap_changed)
        cmap_layout.addWidget(self.cmap_selector)
        render_layout.addLayout(cmap_layout)
        
        # Point size (for point clouds)
        if self.data_type == 'pointcloud':
            size_layout = QHBoxLayout()
            size_layout.addWidget(QLabel("Point Size:"))
            self.point_size_slider = QSlider(Qt.Horizontal)
            self.point_size_slider.setRange(1, 10)
            self.point_size_slider.setValue(2)
            self.point_size_slider.valueChanged.connect(self._on_point_size_changed)
            size_layout.addWidget(self.point_size_slider)
            self.point_size_label = QLabel("2")
            size_layout.addWidget(self.point_size_label)
            render_layout.addLayout(size_layout)
        
        # EDL
        self.edl_checkbox = QCheckBox("Eye Dome Lighting")
        self.edl_checkbox.setChecked(True)
        self.edl_checkbox.stateChanged.connect(self._toggle_edl)
        render_layout.addWidget(self.edl_checkbox)
        
        # Scalar bar
        self.scalar_bar_checkbox = QCheckBox("Show Scalar Bar")
        self.scalar_bar_checkbox.setChecked(True)
        self.scalar_bar_checkbox.stateChanged.connect(self._toggle_scalar_bar)
        render_layout.addWidget(self.scalar_bar_checkbox)
        
        render_group.setLayout(render_layout)
        controls_layout.addWidget(render_group)
        
        # Terrain-specific controls
        if self.data_type == 'raster':
            terrain_group = QGroupBox("Terrain Controls")
            terrain_layout = QVBoxLayout()
            
            # View mode
            view_layout = QHBoxLayout()
            view_layout.addWidget(QLabel("View Mode:"))
            self.view_mode_combo = QComboBox()
            self.view_mode_combo.addItems(["3D Terrain", "2D Flat", "Contours", "Hillshade"])
            self.view_mode_combo.setStyleSheet("background: #2d2d2d; border: 1px solid #3d3d3d; padding: 4px;")
            self.view_mode_combo.currentTextChanged.connect(self._on_view_mode_changed)
            view_layout.addWidget(self.view_mode_combo)
            terrain_layout.addLayout(view_layout)
            
            # Z exaggeration
            exag_layout = QHBoxLayout()
            exag_layout.addWidget(QLabel("Z-Scale:"))
            self.exag_slider = QSlider(Qt.Horizontal)
            self.exag_slider.setRange(1, 100)
            self.exag_slider.setValue(10)
            self.exag_slider.valueChanged.connect(self._on_exaggeration_changed)
            exag_layout.addWidget(self.exag_slider)
            self.exag_label = QLabel("1.0x")
            exag_layout.addWidget(self.exag_label)
            terrain_layout.addLayout(exag_layout)
            
            terrain_group.setLayout(terrain_layout)
            controls_layout.addWidget(terrain_group)
        
        # Camera Group
        camera_group = QGroupBox("Camera")
        camera_layout = QVBoxLayout()
        
        # View presets
        view_btns_layout = QHBoxLayout()
        btn_top = QPushButton("Top")
        btn_top.clicked.connect(lambda: self.plotter.view_xy())
        btn_front = QPushButton("Front")
        btn_front.clicked.connect(lambda: self.plotter.view_xz())
        btn_side = QPushButton("Side")
        btn_side.clicked.connect(lambda: self.plotter.view_yz())
        btn_iso = QPushButton("Iso")
        btn_iso.clicked.connect(lambda: self.plotter.view_isometric())
        
        for btn in [btn_top, btn_front, btn_side, btn_iso]:
            btn.setStyleSheet("background: #2d2d2d; padding: 6px; border-radius: 3px;")
            view_btns_layout.addWidget(btn)
        
        camera_layout.addLayout(view_btns_layout)
        
        # Reset camera
        btn_reset = QPushButton("Reset Camera")
        btn_reset.setStyleSheet("background: #2563eb; padding: 8px; border-radius: 4px; font-weight: bold;")
        btn_reset.clicked.connect(lambda: self.plotter.reset_camera())
        camera_layout.addWidget(btn_reset)
        
        camera_group.setLayout(camera_layout)
        controls_layout.addWidget(camera_group)
        
        # Statistics Group
        stats_group = QGroupBox("Statistics")
        stats_layout = QVBoxLayout()
        
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        self.stats_text.setMaximumHeight(150)
        self.stats_text.setStyleSheet("""
            QTextEdit { 
                background: #0d1117; 
                color: #4caf50; 
                font-family: 'Consolas', monospace; 
                font-size: 10px;
                border: 1px solid #3d3d3d;
                border-radius: 4px;
            }
        """)
        stats_layout.addWidget(self.stats_text)
        
        stats_group.setLayout(stats_layout)
        controls_layout.addWidget(stats_group)
        
        controls_layout.addStretch()
        
        # Export button
        btn_export = QPushButton("📸 Export Screenshot")
        btn_export.setStyleSheet("background: #10b981; padding: 10px; border-radius: 4px; font-weight: bold;")
        btn_export.clicked.connect(self._export_screenshot)
        controls_layout.addWidget(btn_export)
        
        return controls
    
    def _load_and_visualize(self):
        """Load data and visualize"""
        try:
            self.plotter.clear()
            
            # Load data
            if self.data_type == 'pointcloud':
                self._load_pointcloud()
            elif self.data_type == 'raster':
                self._load_raster()
            elif self.data_type == 'vector':
                self._load_vector()
            elif self.data_type == 'mesh':
                self._load_mesh()
            else:
                self._load_generic()
            
            # Setup scene
            self.plotter.add_axes()
            self.plotter.set_background("#1e1e1e")
            
            if self.edl_checkbox.isChecked():
                self.plotter.enable_eye_dome_lighting()
            
            # Update info
            self._update_info()
            self._update_statistics()
            
        except Exception as e:
            self.plotter.clear()
            self.plotter.add_text(
                f"Error loading file.\n{str(e)}", 
                color='red', 
                font_size=12
            )
    
    def _load_pointcloud(self):
        """Load point cloud data"""
        if self.file_ext in ['.las', '.laz']:
            if not HAS_LASPY:
                raise ImportError("laspy required. Install: pip install 'laspy[lazrs]'")
            
            with laspy.open(self.filename) as f:
                las = f.read()
                points = np.vstack((las.x, las.y, las.z)).transpose()
                self.mesh = pv.PolyData(points)
                
                # Add all available attributes
                if hasattr(las, 'intensity'):
                    self.mesh.point_data['Intensity'] = las.intensity
                if hasattr(las, 'classification'):
                    self.mesh.point_data['Classification'] = las.classification
                if hasattr(las, 'return_number'):
                    self.mesh.point_data['ReturnNumber'] = las.return_number
                if hasattr(las, 'number_of_returns'):
                    self.mesh.point_data['NumberOfReturns'] = las.number_of_returns
                if hasattr(las, 'red') and hasattr(las, 'green') and hasattr(las, 'blue'):
                    # LAS RGB values are 16-bit (0-65535), normalize to 8-bit (0-255)
                    rgb = np.vstack((las.red / 256.0, las.green / 256.0, las.blue / 256.0)).transpose().astype(np.uint8)
                    self.mesh.point_data['RGB'] = rgb
                
                # Store metadata
                self.metadata['point_count'] = len(las.x)
                self.metadata['point_format'] = las.point_format.id
                self.metadata['version'] = f"{las.header.version.major}.{las.header.version.minor}"
        else:
            # Try PyVista's built-in reader
            self.mesh = pv.read(self.filename)
            self.metadata['point_count'] = self.mesh.n_points
        
        # Populate scalar selector
        self.scalar_selector.blockSignals(True)
        self.scalar_selector.clear()
        available_scalars = list(self.mesh.point_data.keys())
        
        if not available_scalars:
            self.scalar_selector.addItem("None")
        else:
            self.scalar_selector.addItem("None")
            self.scalar_selector.addItems(available_scalars)
            
            # Set default
            if 'Classification' in available_scalars:
                self.scalar_selector.setCurrentText('Classification')
                self.cmap_selector.setCurrentText('tab10')
            elif 'Intensity' in available_scalars:
                self.scalar_selector.setCurrentText('Intensity')
                self.cmap_selector.setCurrentText('gray')
            elif 'RGB' in available_scalars:
                self.scalar_selector.setCurrentText('RGB')
        
        self.scalar_selector.blockSignals(False)
        
        # Render
        self._render_pointcloud()
    
    def _load_raster(self):
        """Load raster data as 3D terrain"""
        if not HAS_RASTERIO:
            raise ImportError("rasterio required. Install: pip install rasterio")
        
        with rasterio.open(self.filename) as src:
            elevation = src.read(1)
            transform = src.transform
            
            # Store metadata
            self.metadata['width'] = src.width
            self.metadata['height'] = src.height
            self.metadata['crs'] = str(src.crs)
            self.metadata['bounds'] = src.bounds
            
            # Create coordinate arrays
            height, width = elevation.shape
            x = np.arange(width) * transform.a + transform.c
            y = np.arange(height) * transform.e + transform.f
            
            xx, yy = np.meshgrid(x, y)
            
            # Handle nodata
            nodata = src.nodata
            if nodata is not None:
                elevation = np.where(elevation == nodata, np.nan, elevation)
            
            # Create structured grid
            points = np.c_[xx.ravel(), yy.ravel(), elevation.ravel()]
            
            # Remove NaN points
            valid_mask = ~np.isnan(points[:, 2])
            points = points[valid_mask]
            
            cloud = pv.PolyData(points)
            self.mesh = cloud.delaunay_2d()
            
            # Add elevation
            self.mesh.point_data['Elevation'] = self.mesh.points[:, 2]
            
            # Calculate hillshade
            self._calculate_hillshade()
            
            # Populate selector
            self.scalar_selector.blockSignals(True)
            self.scalar_selector.clear()
            self.scalar_selector.addItems(['Elevation', 'Hillshade'])
            self.scalar_selector.setCurrentText('Elevation')
            self.scalar_selector.blockSignals(False)
            
            self.cmap_selector.setCurrentText('terrain')
        
        # Render
        self._render_terrain()
    
    def _calculate_hillshade(self):
        """Calculate hillshade for terrain"""
        if self.mesh is None:
            return
        
        # Simple hillshade calculation
        z = self.mesh.points[:, 2]
        hillshade = z - z.min()
        hillshade = hillshade / (hillshade.max() + 1e-10)
        self.mesh.point_data['Hillshade'] = hillshade
    
    def _load_vector(self):
        """Load vector data (shapefile)"""
        if not HAS_GEOPANDAS:
            raise ImportError("geopandas required. Install: pip install geopandas")
        
        gdf = gpd.read_file(self.filename)
        
        # Store metadata
        self.metadata['feature_count'] = len(gdf)
        self.metadata['crs'] = str(gdf.crs)
        self.metadata['geometry_type'] = gdf.geom_type.unique().tolist()
        
        # Extract coordinates
        points_list = []
        for geom in gdf.geometry:
            if geom.geom_type == 'Point':
                points_list.append([geom.x, geom.y, 0])
            elif geom.geom_type == 'LineString':
                for coord in geom.coords:
                    points_list.append([coord[0], coord[1], 0])
            elif geom.geom_type == 'Polygon':
                for coord in geom.exterior.coords:
                    points_list.append([coord[0], coord[1], 0])
        
        if not points_list:
            raise ValueError("No valid geometries found")
        
        points = np.array(points_list)
        self.mesh = pv.PolyData(points)
        
        # Populate selector
        self.scalar_selector.blockSignals(True)
        self.scalar_selector.clear()
        self.scalar_selector.addItem('None')
        self.scalar_selector.blockSignals(False)
        
        # Render
        self._render_vector()
    
    def _load_mesh(self):
        """Load mesh data"""
        self.mesh = pv.read(self.filename)
        
        # Store metadata
        self.metadata['n_points'] = self.mesh.n_points
        self.metadata['n_cells'] = self.mesh.n_cells
        
        # Populate selector
        self.scalar_selector.blockSignals(True)
        self.scalar_selector.clear()
        available_scalars = list(self.mesh.point_data.keys())
        
        if not available_scalars:
            self.scalar_selector.addItem("None")
        else:
            self.scalar_selector.addItem("None")
            self.scalar_selector.addItems(available_scalars)
        
        self.scalar_selector.blockSignals(False)
        
        # Render
        self._render_mesh()
    
    def _load_generic(self):
        """Generic loader"""
        self.mesh = pv.read(self.filename)
        self._render_mesh()
    
    def _render_pointcloud(self):
        """Render point cloud"""
        # Save current camera position (only if actor already exists)
        camera_position = None
        is_initial_load = (self.actor is None)
        
        if self.actor and hasattr(self.plotter, 'camera_position'):
            try:
                camera_position = self.plotter.camera_position
            except:
                pass
        
        if self.actor:
            self.plotter.remove_actor(self.actor)
        
        scalar_field = self.scalar_selector.currentText()
        scalars = None if scalar_field == "None" else scalar_field
        cmap = self.cmap_selector.currentText()
        
        # For RGB, use rgb=True and disable colormap
        if scalar_field == "RGB":
            self.actor = self.plotter.add_mesh(
                self.mesh,
                scalars=scalars,
                rgb=True,
                point_size=self.point_size,
                render_points_as_spheres=True,
                show_scalar_bar=False,
                reset_camera=is_initial_load
            )
        else:
            self.actor = self.plotter.add_mesh(
                self.mesh,
                scalars=scalars,
                cmap=cmap,
                point_size=self.point_size,
                render_points_as_spheres=True,
                show_scalar_bar=self.scalar_bar_checkbox.isChecked() and scalars is not None,
                scalar_bar_args={
                    'color': 'white',
                    'title_font_size': 16,
                    'label_font_size': 14,
                    'shadow': True
                },
                reset_camera=is_initial_load
            )
        
        # Restore camera position if it existed (for updates only)
        if camera_position is not None and not is_initial_load:
            try:
                self.plotter.camera_position = camera_position
            except:
                pass
        
        self.plotter.render()
    
    def _render_terrain(self):
        """Render terrain"""
        # Save current camera position (only if actor already exists)
        camera_position = None
        is_initial_load = (self.actor is None)
        
        if self.actor and hasattr(self.plotter, 'camera_position'):
            try:
                camera_position = self.plotter.camera_position
            except:
                pass
        
        if self.actor:
            self.plotter.remove_actor(self.actor)
        
        mesh_copy = self.mesh.copy()
        mesh_copy.points[:, 2] *= self.current_exaggeration
        
        scalar_field = self.scalar_selector.currentText()
        cmap = self.cmap_selector.currentText()
        
        self.actor = self.plotter.add_mesh(
            mesh_copy,
            scalars=scalar_field,
            cmap=cmap,
            show_scalar_bar=self.scalar_bar_checkbox.isChecked(),
            scalar_bar_args={
                'title': scalar_field,
                'color': 'white',
                'title_font_size': 16,
                'label_font_size': 14
            },
            lighting=True,
            smooth_shading=True,
            reset_camera=is_initial_load  # Reset camera on initial load, preserve on updates
        )
        
        # Restore camera position if it existed (for updates only)
        if camera_position is not None and not is_initial_load:
            try:
                self.plotter.camera_position = camera_position
            except:
                pass
        
        self.plotter.render()
    
    def _render_vector(self):
        """Render vector data"""
        if self.actor:
            self.plotter.remove_actor(self.actor)
        
        self.actor = self.plotter.add_mesh(
            self.mesh,
            color='cyan',
            point_size=5,
            render_points_as_spheres=True,
            show_scalar_bar=False
        )
        
        self.plotter.view_xy()
        self.plotter.reset_camera()
    
    def _render_mesh(self):
        """Render mesh"""
        # Save current camera position (only if actor already exists)
        camera_position = None
        is_initial_load = (self.actor is None)
        
        if self.actor and hasattr(self.plotter, 'camera_position'):
            try:
                camera_position = self.plotter.camera_position
            except:
                pass
        
        if self.actor:
            self.plotter.remove_actor(self.actor)
        
        scalar_field = self.scalar_selector.currentText()
        scalars = None if scalar_field == "None" else scalar_field
        cmap = self.cmap_selector.currentText()
        
        self.actor = self.plotter.add_mesh(
            self.mesh,
            scalars=scalars,
            cmap=cmap,
            show_scalar_bar=self.scalar_bar_checkbox.isChecked() and scalars is not None,
            lighting=True,
            smooth_shading=True,
            scalar_bar_args={
                'color': 'white',
                'title_font_size': 16,
                'label_font_size': 14
            },
            reset_camera=is_initial_load  # Reset camera on initial load, preserve on updates
        )
        
        # Restore camera position if it existed (for updates only)
        if camera_position is not None and not is_initial_load:
            try:
                self.plotter.camera_position = camera_position
            except:
                pass
        
        self.plotter.render()
    
    def _update_info(self):
        """Update info bar"""
        if self.mesh:
            self.points_label.setText(f"Points: {self.mesh.n_points:,}")
            bounds = self.mesh.bounds
            self.bounds_label.setText(f"Bounds: [{bounds[0]:.1f}, {bounds[1]:.1f}] × [{bounds[2]:.1f}, {bounds[3]:.1f}]")
    
    def _update_statistics(self):
        """Update statistics panel"""
        stats = []
        stats.append(f"File: {os.path.basename(self.filename)}")
        stats.append(f"Type: {self.data_type.upper()}")
        stats.append("")
        
        if self.mesh:
            stats.append(f"Points: {self.mesh.n_points:,}")
            stats.append(f"Cells: {self.mesh.n_cells:,}")
            
            bounds = self.mesh.bounds
            stats.append(f"\nBounds:")
            stats.append(f"  X: [{bounds[0]:.2f}, {bounds[1]:.2f}]")
            stats.append(f"  Y: [{bounds[2]:.2f}, {bounds[3]:.2f}]")
            stats.append(f"  Z: [{bounds[4]:.2f}, {bounds[5]:.2f}]")
            
            stats.append(f"\nDimensions:")
            stats.append(f"  Width:  {bounds[1] - bounds[0]:.2f}")
            stats.append(f"  Height: {bounds[3] - bounds[2]:.2f}")
            stats.append(f"  Depth:  {bounds[5] - bounds[4]:.2f}")
        
        if self.metadata:
            stats.append("\nMetadata:")
            for key, value in self.metadata.items():
                stats.append(f"  {key}: {value}")
        
        self.stats_text.setText("\n".join(stats))
    
    def _on_scalar_changed(self, field_name):
        """Handle scalar field change"""
        if self.data_type == 'pointcloud':
            self._render_pointcloud()
        elif self.data_type == 'raster':
            self._render_terrain()
        elif self.data_type == 'mesh':
            self._render_mesh()
    
    def _on_cmap_changed(self, cmap):
        """Handle colormap change"""
        self._on_scalar_changed(self.scalar_selector.currentText())
    
    def _on_point_size_changed(self, value):
        """Handle point size change"""
        self.point_size = value
        self.point_size_label.setText(str(value))
        if self.data_type == 'pointcloud':
            self._render_pointcloud()
    
    def _on_view_mode_changed(self, mode):
        """Handle view mode change"""
        if mode == "3D Terrain":
            self._render_terrain()
        elif mode == "2D Flat":
            self._render_vector()
        elif mode == "Contours":
            if self.actor:
                self.plotter.remove_actor(self.actor)
            contours = self.mesh.contour(isosurfaces=15, scalars='Elevation')
            self.actor = self.plotter.add_mesh(contours, color='white', line_width=2)
            self.plotter.reset_camera()
        elif mode == "Hillshade":
            self.scalar_selector.setCurrentText('Hillshade')
            self.cmap_selector.setCurrentText('gray')
            self._render_terrain()
    
    def _on_exaggeration_changed(self, value):
        """Handle exaggeration change"""
        self.current_exaggeration = value / 10.0
        self.exag_label.setText(f"{self.current_exaggeration:.1f}x")
        if self.data_type == 'raster':
            self._render_terrain()
    
    def _toggle_edl(self, state):
        """Toggle EDL"""
        if self.edl_checkbox.isChecked():
            self.plotter.enable_eye_dome_lighting()
        else:
            self.plotter.disable_eye_dome_lighting()
        self.plotter.render()
    
    def _toggle_scalar_bar(self, state):
        """Toggle scalar bar"""
        self._on_scalar_changed(self.scalar_selector.currentText())
    
    def _export_screenshot(self):
        """Export screenshot"""
        from PySide6.QtWidgets import QFileDialog
        filename, _ = QFileDialog.getSaveFileName(
            self, 
            "Save Screenshot", 
            f"{os.path.splitext(self.filename)[0]}_screenshot.png",
            "PNG Image (*.png);;JPEG Image (*.jpg)"
        )
        if filename:
            self.plotter.screenshot(filename)
            self.stats_text.append(f"\n✓ Screenshot saved: {filename}")
    
    def closeEvent(self, event):
        """Clean up"""
        if hasattr(self, 'plotter'):
            try:
                self.plotter.disable_eye_dome_lighting()
                if hasattr(self.plotter, 'renderer'):
                    self.plotter.renderer.RemoveAllViewProps()
                    self.plotter.renderer.SetPass(None)
                self.plotter.clear()
                self.plotter.close()
            except:
                pass
        event.accept()
