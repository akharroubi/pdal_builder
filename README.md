# PDAL Pipeline Designer

<p align="center">
  <img src="logo.ico" alt="PDAL Pipeline Designer" width="128">
</p>

<p align="center">
  <strong>A visual node-based pipeline editor for PDAL (Point Data Abstraction Library)</strong>
</p>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#installation">Installation</a> •
  <a href="#usage">Usage</a> •
  <a href="#templates">Templates</a> •
  <a href="#license">License</a>
</p>

---

## Overview

**PDAL Pipeline Designer** is a powerful, user-friendly desktop application that provides a visual interface for creating, editing, and executing PDAL pipelines. Built with Python and Qt (PySide6), it allows users to design complex point cloud processing workflows through an intuitive drag-and-drop node graph interface.

Whether you're performing ground classification, generating DTM/DSM rasters, computing height above ground, or converting between formats, this tool makes point cloud processing accessible to both beginners and experts.

## Features

### 🎨 Visual Pipeline Editor
- **Node-based interface** - Drag and drop PDAL stages onto a canvas
- **Smart connections** - Connect nodes visually with automatic validation
- **Real-time JSON preview** - See the generated PDAL pipeline JSON as you build
- **Undo/Redo support** - Full history management for all operations

### 📊 Comprehensive PDAL Support
- **Readers** - LAS, LAZ, E57, PLY, PCD, CSV, TXT, GeoTIFF, and more
- **Filters** - SMRF, CSF, HAG, outlier removal, decimation, reprojection, clustering, and 30+ filters
- **Writers** - LAS/LAZ, COPC, GeoTIFF, PLY, E57, glTF, CSV, and more

### 🔧 Built-in Tools
- **Quick Format Converter** - Convert between point cloud formats with a simple dialog
- **Pipeline Validator** - Check your pipeline for errors before execution
- **3D Viewer** - Preview point clouds and meshes with PyVista integration
- **Data Inspector** - Examine point cloud attributes and statistics

### 📋 Template System
- **Pre-built templates** - Start with common workflows:
  - Ground Classification (SMRF & CSF algorithms)
  - DTM Generation (Digital Terrain Model)
  - DSM Generation (Digital Surface Model)
  - Height Above Ground (HAG) normalization
- **Custom templates** - Save your own pipelines as reusable templates
- **Template management** - Edit, rename, and delete templates

### 🎯 User Experience
- **Welcome screen** - Quick access to recent projects and templates
- **Dark theme** - Modern, eye-friendly interface
- **Contextual help** - Tooltips and documentation for all stages
- **Smart suggestions** - Get recommendations based on your workflow
- **Keyboard shortcuts** - Efficient workflow with hotkeys

## Installation

### Prerequisites

- **Python 3.9+**
- **PDAL** (with Python bindings)
- **Conda** (recommended for PDAL installation)

### Step 1: Install PDAL

Using Conda (recommended):
```bash
conda create -n pdal_env python=3.10
conda activate pdal_env
conda install -c conda-forge pdal python-pdal
```

### Step 2: Clone the Repository

```bash
git clone https://github.com/yourusername/pdal-pipeline-designer.git
cd pdal-pipeline-designer
```

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
python main.py
```

## Usage

### Creating a Pipeline

1. **Launch the application** - Run `python main.py`
2. **Add nodes** - Right-click on the canvas or use the stage palette
3. **Connect nodes** - Click and drag from output port to input port
4. **Configure parameters** - Select a node and edit properties in the panel
5. **Execute** - Click the Run button or press `Ctrl+R`

### Using Templates

1. Click on a template from the **Welcome Screen**, or
2. Go to **Templates** tab in the side panel
3. Click **Load** on any template to populate the canvas

### Quick Format Conversion

1. Go to **Tools → Quick Converter** or press `Ctrl+Shift+C`
2. Select input file and output format
3. Click **Convert**

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+N` | New project |
| `Ctrl+O` | Open project |
| `Ctrl+S` | Save project |
| `Ctrl+Shift+S` | Save as |
| `Ctrl+R` | Run pipeline |
| `Ctrl+Z` | Undo |
| `Ctrl+Y` | Redo |
| `Delete` | Delete selected node |
| `Ctrl+A` | Select all nodes |
| `Ctrl+Shift+C` | Quick Converter |
| `F1` | Help |

## Templates

### Ground Classification (SMRF)
Simple Morphological Filter for terrain extraction. Best for general-purpose ground classification.

### Ground Classification (CSF)
Cloth Simulation Filter - simulates draping a cloth over the point cloud. Better for complex terrain with vegetation.

### DTM Generation
Creates a Digital Terrain Model (raster) from classified ground points. Outputs a GeoTIFF with minimum elevation values.

### DSM Generation
Creates a Digital Surface Model capturing the highest points (canopy, buildings). Outputs a GeoTIFF with maximum elevation values.

### Height Above Ground (HAG)
Normalizes the point cloud so ground is at Z=0 and all points show their height above terrain.

## Project Structure

```
pdal-pipeline-designer/
├── main.py                 # Application entry point
├── config.py               # PDAL stage definitions and templates
├── config_manager.py       # Configuration management
├── config_ui.py            # Settings UI
├── widgets.py              # Core UI widgets
├── enhanced_widgets.py     # Advanced UI components
├── enhanced_viewers.py     # 3D visualization
├── welcome_screen.py       # Welcome/start screen
├── converter_dialog.py     # Format converter dialog
├── pipeline_validator.py   # Pipeline validation logic
├── pipeline_logic.py       # Pipeline execution
├── validation.py           # Input validation
├── template_manager.py     # Template system
├── template_editor.py      # Template editing UI
├── help_system.py          # Help and documentation
├── tips_system.py          # Tips and hints
├── onboarding.py           # First-run experience
├── smart_suggestions.py    # Workflow suggestions
├── suggestions_ui.py       # Suggestions UI
├── theme_manager.py        # Theme/styling
├── splash.py               # Splash screen
├── logo.ico                # Application icon
└── requirements.txt        # Python dependencies
```

## Requirements

```
PySide6>=6.5.0
qtawesome>=1.2.0
pyvista>=0.42.0
pyvistaqt>=0.11.0
numpy>=1.24.0
pdal>=3.2.0
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [PDAL](https://pdal.io/) - Point Data Abstraction Library
- [PySide6](https://www.qt.io/qt-for-python) - Qt for Python
- [PyVista](https://pyvista.org/) - 3D visualization
- [QtAwesome](https://github.com/spyder-ide/qtawesome) - Icon fonts

## Screenshots

*Coming soon*

---

<p align="center">
  Made with ❤️ for the point cloud community
</p>
