"""
Adaptive 3D/2D Preview System for PDAL Pipeline Builder
Handles different data types with appropriate visualization methods
"""
import os
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QCheckBox, QPushButton
from PySide6.QtCore import Qt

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
    import numpy as np
    HAS_LASPY = True
except ImportError:
    HAS_LASPY = False

try:
    import rasterio
    HAS_RASTERIO = True
except ImportError:
    HAS_RASTERIO = False

try:
    import geopandas as gpd
    HAS_GEOPANDAS = True
except ImportError:
    HAS_GEOPANDAS = False


class AdaptivePreviewWindow(QDialog):
    """
    Adaptive preview window that automatically selects the best visualization method
    based on file type and data characteristics.
    """
    
    def __init__(self, filename, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Preview: {os.path.basename(filename)}")
        self.resize(1200, 800)
        self.setStyleSheet("background-color: #2b2b2b; color: white;")
        
        self.filename = filename
        self.file_ext = os.path.splitext(filename)[1].lower()
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)
        
        if not HAS_PYVISTA:
            self.layout.addWidget(QLabel("PyVista not installed. Run 'pip install pyvista pyvistaqt'."))
            return
        
        # Determine data type and visualization mode
        self.data_type = self._detect_data_type()
        self.visualization_mode = self._select_visualization_mode()
        
        # Setup UI
        self._setup_controls()
        self._setup_plotter()
        self._load_and_visualize()
    
    def _detect_data_type(self):
        """Detect the type of geospatial data"""
        ext = self.file_ext
        
        # Raster formats (DEM, TIN, GeoTIFF)
        if ext in ['.tif', '.tiff', '.geotiff', '.asc', '.dem', '.hgt', '.img']:
            return 'raster'
        
        # Vector formats (Shapefile, GeoJSON)
        elif ext in ['.shp', '.geojson', '.json', '.kml', '.kmz', '.gpkg']:
            return 'vector'
        
        # Point cloud formats
        elif ext in ['.las', '.laz', '.ply', '.e57', '.xyz', '.pts']:
            return 'pointcloud'
        
        # Mesh formats
        elif ext in ['.obj', '.stl', '.ply', '.vtk', '.vtp']:
            return 'mesh'
        
        else:
            return 'unknown'
    
    def _select_visualization_mode(self):
        """Select appropriate visualization mode based on data type"""
        if self.data_type == 'raster':
            return '3d_terrain'  # DEM/TIN as 3D terrain
        elif self.data_type == 'vector':
            return '2d_flat'  # Shapefiles as 2D flat
        elif self.data_type == 'pointcloud':
            return '3d_points'  # Point clouds as 3D points
        elif self.data_type == 'mesh':
            return '3d_mesh'  # Meshes as 3D surfaces
        else:
            return '3d_auto'  # Auto-detect
    
    def _setup_controls(self):
        """Setup control panel"""
        controls_layout = QHBoxLayout()
        controls_layout.setContentsMargins(10, 10, 10, 10)
        
        # Data type indicator
        type_label = QLabel(f"Type: {self.data_type.upper()}")
        type_label.setStyleSheet("color: #3b82f6; font-weight: bold; font-size: 12px;")
        controls_layout.addWidget(type_label)
        
        # Visualization mode indicator
        mode_label = QLabel(f"Mode: {self.visualization_mode.replace('_', ' ').title()}")
        mode_label.setStyleSheet("color: #10b981; font-weight: bold; font-size: 12px;")
        controls_layout.addWidget(mode_label)
        
        controls_layout.addSpacing(20)
        
        # Color/Scalar selector
        controls_layout.addWidget(QLabel("Color By:"))
        self.scalar_selector = QComboBox()
        self.scalar_selector.setMinimumWidth(150)
        self.scalar_selector.setStyleSheet("background: #3d3d3d; border: 1px solid #555; padding: 4px;")
        self.scalar_selector.currentTextChanged.connect(self._on_scalar_changed)
        controls_layout.addWidget(self.scalar_selector)
        
        # View mode toggle (for rasters)
        if self.data_type == 'raster':
            self.view_mode_combo = QComboBox()
            self.view_mode_combo.addItems(["3D Terrain", "2D Flat", "Contours"])
            self.view_mode_combo.setStyleSheet("background: #3d3d3d; border: 1px solid #555; padding: 4px;")
            self.view_mode_combo.currentTextChanged.connect(self._on_view_mode_changed)
            controls_layout.addWidget(QLabel("View:"))
            controls_layout.addWidget(self.view_mode_combo)
        
        # EDL toggle
        self.edl_checkbox = QCheckBox("Eye Dome Lighting")
        self.edl_checkbox.setChecked(True)
        self.edl_checkbox.stateChanged.connect(self._toggle_edl)
        controls_layout.addWidget(self.edl_checkbox)
        
        # Exaggeration slider (for terrain)
        if self.data_type == 'raster':
            controls_layout.addWidget(QLabel("Z-Scale:"))
            self.exaggeration_combo = QComboBox()
            self.exaggeration_combo.addItems(["0.5x", "1x", "2x", "3x", "5x", "10x"])
            self.exaggeration_combo.setCurrentText("1x")
            self.exaggeration_combo.setStyleSheet("background: #3d3d3d; border: 1px solid #555; padding: 4px;")
            self.exaggeration_combo.currentTextChanged.connect(self._on_exaggeration_changed)
            controls_layout.addWidget(self.exaggeration_combo)
        
        controls_layout.addStretch()
        self.layout.addLayout(controls_layout)
    
    def _setup_plotter(self):
        """Setup PyVista plotter"""
        self.plotter = QtInteractor(self)
        self.layout.addWidget(self.plotter.interactor)
        self.mesh = None
        self.actor = None
        self.current_exaggeration = 1.0
    
    def _load_and_visualize(self):
        """Load data and create appropriate visualization"""
        try:
            self.plotter.clear()
            self.plotter.add_text(
                f"Loading {os.path.basename(self.filename)}...", 
                position='upper_left', 
                font_size=14, 
                color='white'
            )
            
            if self.data_type == 'raster':
                self._load_raster()
            elif self.data_type == 'vector':
                self._load_vector()
            elif self.data_type == 'pointcloud':
                self._load_pointcloud()
            elif self.data_type == 'mesh':
                self._load_mesh()
            else:
                self._load_generic()
            
            # Setup scene
            self.plotter.add_axes()
            self.plotter.set_background("#1e1e1e")
            
            if self.edl_checkbox.isChecked():
                self.plotter.enable_eye_dome_lighting()
            
        except Exception as e:
            self.plotter.clear()
            self.plotter.add_text(
                f"Error loading file.\nDetails: {str(e)}", 
                color='red', 
                font_size=12
            )
    
    def _load_raster(self):
        """Load raster data (DEM/TIN) as 3D terrain"""
        if not HAS_RASTERIO:
            raise ImportError("rasterio required for raster visualization. Install: pip install rasterio")
        
        with rasterio.open(self.filename) as src:
            # Read elevation data
            elevation = src.read(1)
            
            # Get transform
            transform = src.transform
            
            # Create coordinate arrays
            height, width = elevation.shape
            x = np.arange(width) * transform.a + transform.c
            y = np.arange(height) * transform.e + transform.f
            
            # Create meshgrid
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
            
            # Create PyVista mesh
            cloud = pv.PolyData(points)
            
            # Create surface from points
            self.mesh = cloud.delaunay_2d()
            
            # Add elevation as scalar
            self.mesh.point_data['Elevation'] = self.mesh.points[:, 2]
            
            # Populate scalar selector
            self.scalar_selector.blockSignals(True)
            self.scalar_selector.clear()
            self.scalar_selector.addItems(['Elevation', 'Hillshade'])
            self.scalar_selector.setCurrentText('Elevation')
            self.scalar_selector.blockSignals(False)
            
            # Render as 3D terrain
            self._render_terrain()
    
    def _load_vector(self):
        """Load vector data (shapefile) as 2D flat"""
        if not HAS_GEOPANDAS:
            raise ImportError("geopandas required for vector visualization. Install: pip install geopandas")
        
        gdf = gpd.read_file(self.filename)
        
        # Extract coordinates
        points_list = []
        for geom in gdf.geometry:
            if geom.geom_type == 'Point':
                points_list.append([geom.x, geom.y, 0])
            elif geom.geom_type in ['LineString', 'Polygon']:
                coords = list(geom.coords) if geom.geom_type == 'LineString' else list(geom.exterior.coords)
                for coord in coords:
                    points_list.append([coord[0], coord[1], 0])
        
        if not points_list:
            raise ValueError("No valid geometries found in vector file")
        
        points = np.array(points_list)
        self.mesh = pv.PolyData(points)
        
        # Populate scalar selector
        self.scalar_selector.blockSignals(True)
        self.scalar_selector.clear()
        self.scalar_selector.addItem('None')
        self.scalar_selector.blockSignals(False)
        
        # Render as 2D flat
        self._render_flat()
    
    def _load_pointcloud(self):
        """Load point cloud data"""
        if self.file_ext in ['.las', '.laz']:
            if not HAS_LASPY:
                raise ImportError("laspy required. Install: pip install laspy")
            
            with laspy.open(self.filename) as f:
                las = f.read()
                points = np.vstack((las.x, las.y, las.z)).transpose()
                self.mesh = pv.PolyData(points)
                
                # Add attributes
                if hasattr(las, 'intensity'):
                    self.mesh.point_data['Intensity'] = las.intensity
                if hasattr(las, 'classification'):
                    self.mesh.point_data['Classification'] = las.classification
                if hasattr(las, 'red'):
                    self.mesh.point_data['Red'] = las.red
        else:
            # Try PyVista's built-in reader
            self.mesh = pv.read(self.filename)
        
        # Populate scalar selector
        self.scalar_selector.blockSignals(True)
        self.scalar_selector.clear()
        available_scalars = list(self.mesh.point_data.keys())
        if not available_scalars:
            self.scalar_selector.addItem("None")
        else:
            self.scalar_selector.addItems(available_scalars)
            # Set default
            if 'Classification' in available_scalars:
                self.scalar_selector.setCurrentText('Classification')
            elif 'Intensity' in available_scalars:
                self.scalar_selector.setCurrentText('Intensity')
        self.scalar_selector.blockSignals(False)
        
        # Render as 3D points
        self._render_points()
    
    def _load_mesh(self):
        """Load mesh data"""
        self.mesh = pv.read(self.filename)
        
        # Populate scalar selector
        self.scalar_selector.blockSignals(True)
        self.scalar_selector.clear()
        available_scalars = list(self.mesh.point_data.keys())
        if not available_scalars:
            self.scalar_selector.addItem("None")
        else:
            self.scalar_selector.addItems(available_scalars)
        self.scalar_selector.blockSignals(False)
        
        # Render as 3D mesh
        self._render_mesh()
    
    def _load_generic(self):
        """Generic loader for unknown types"""
        self.mesh = pv.read(self.filename)
        self._render_mesh()
    
    def _render_terrain(self):
        """Render as 3D terrain with elevation"""
        if self.actor:
            self.plotter.remove_actor(self.actor)
        
        # Apply Z exaggeration
        mesh_copy = self.mesh.copy()
        mesh_copy.points[:, 2] *= self.current_exaggeration
        
        self.actor = self.plotter.add_mesh(
            mesh_copy,
            scalars='Elevation',
            cmap='terrain',
            show_scalar_bar=True,
            scalar_bar_args={
                'title': 'Elevation (m)',
                'color': 'white',
                'title_font_size': 16,
                'label_font_size': 14
            },
            lighting=True,
            smooth_shading=True
        )
        
        self.plotter.reset_camera()
    
    def _render_flat(self):
        """Render as 2D flat (for vectors)"""
        if self.actor:
            self.plotter.remove_actor(self.actor)
        
        self.actor = self.plotter.add_mesh(
            self.mesh,
            color='cyan',
            point_size=5,
            render_points_as_spheres=True,
            show_scalar_bar=False
        )
        
        # Set camera to top-down view
        self.plotter.view_xy()
        self.plotter.reset_camera()
    
    def _render_points(self):
        """Render as 3D point cloud"""
        if self.actor:
            self.plotter.remove_actor(self.actor)
        
        scalar_field = self.scalar_selector.currentText()
        scalars = None if scalar_field == "None" else scalar_field
        cmap = 'viridis'
        
        if scalar_field == 'Classification':
            cmap = 'tab10'
        elif scalar_field == 'Intensity':
            cmap = 'gray'
        
        self.actor = self.plotter.add_mesh(
            self.mesh,
            scalars=scalars,
            cmap=cmap,
            point_size=2,
            render_points_as_spheres=True,
            show_scalar_bar=(scalars is not None),
            scalar_bar_args={
                'color': 'white',
                'title_font_size': 16,
                'label_font_size': 14
            }
        )
        
        self.plotter.reset_camera()
    
    def _render_mesh(self):
        """Render as 3D mesh"""
        if self.actor:
            self.plotter.remove_actor(self.actor)
        
        scalar_field = self.scalar_selector.currentText()
        scalars = None if scalar_field == "None" else scalar_field
        
        self.actor = self.plotter.add_mesh(
            self.mesh,
            scalars=scalars,
            cmap='viridis',
            show_scalar_bar=(scalars is not None),
            lighting=True,
            smooth_shading=True,
            scalar_bar_args={
                'color': 'white',
                'title_font_size': 16,
                'label_font_size': 14
            }
        )
        
        self.plotter.reset_camera()
    
    def _on_scalar_changed(self, field_name):
        """Handle scalar field change"""
        if self.data_type == 'raster':
            self._render_terrain()
        elif self.data_type == 'pointcloud':
            self._render_points()
        elif self.data_type == 'mesh':
            self._render_mesh()
    
    def _on_view_mode_changed(self, mode):
        """Handle view mode change for rasters"""
        if mode == "3D Terrain":
            self._render_terrain()
        elif mode == "2D Flat":
            self._render_flat()
        elif mode == "Contours":
            # Add contour lines
            if self.actor:
                self.plotter.remove_actor(self.actor)
            contours = self.mesh.contour(isosurfaces=10, scalars='Elevation')
            self.actor = self.plotter.add_mesh(contours, color='white', line_width=2)
            self.plotter.reset_camera()
    
    def _on_exaggeration_changed(self, value):
        """Handle Z-scale exaggeration change"""
        self.current_exaggeration = float(value.replace('x', ''))
        if self.data_type == 'raster':
            self._render_terrain()
    
    def _toggle_edl(self, state):
        """Toggle Eye Dome Lighting"""
        if self.edl_checkbox.isChecked():
            self.plotter.enable_eye_dome_lighting()
        else:
            self.plotter.disable_eye_dome_lighting()
        self.plotter.render()
    
    def closeEvent(self, event):
        """Clean up resources"""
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
