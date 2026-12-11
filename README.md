# FATHOM
Fast Accurate Taxonomy // Habitat and Occurrence Mapping

FATHOM is a Python-based GIS application designed to streamline botanical data management, habitat mapping, and species occurrence analysis.

The application integrates botanical reference data, spatial datasets, and external occurrence records to create reusable GIS workflows for ecological research and land management.

### Key Features

- Botanical data management: Scientific name validation, spelling correction, species codes, and common-name lookup.
- GIS processing: Reusable geospatial tools for coordinate reference systems, spatial overlays, area calculations, and vector/raster data operations.
- Habitat mapping: Creation of spatial map packages incorporating seed zones, ecoregions, and elevation data.
- Occurrence data: Retrieval and processing of species occurrence records from GBIF.
- ArcGIS Online integration: Packaging and publishing spatial datasets to ArcGIS Online.
- Data management: Spreadsheet import/export and automated data organization.

### Technologies

Python, GeoPandas, Rasterio, Shapely, Pandas, NumPy, ArcGIS Python API, PyGBIF, and Tkinter.

### Architecture

The application is organized into modular Python components, separating GIS operations, botanical data processing, spreadsheet management, input validation, and ArcGIS Online publishing.

`main.py` serves as the primary application entry point.
### Status

Developed as an applied ecological GIS tool. Some components and workflows are experimental and may require configuration of external spatial datasets and Python dependencies.

See the setup instructions for environment configuration and usage.
