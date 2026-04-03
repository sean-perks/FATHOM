from input_validation import *
from SpreadSheet_Tools import *
from load_layers import *
import geopandas as gpd
import matplotlib.pyplot as plt
from tkinter import Tk
from tkinter import filedialog
from ColorTools import *
from pyproj import CRS
import rasterio
from rasterio.mask import mask
from rasterio.features import shapes
from shapely.geometry import shape
from shapely.geometry.polygon import Polygon
from shapely.geometry import box
import os
import pandas as pd
import numpy as np
from pygbif import occurrences



class GisTools:
    @staticmethod
    def generate_crs_list_by_unit(units="metre", print_list=True):
        # Filter CRS that use meters
        crs_list = []
        for epsg_code in range(1, 10000):
            # print(epsg_code) # EPSG codes range
            try:
                crs = CRS.from_epsg(epsg_code)
                if crs.axis_info[0].unit_name == units:
                    crs_list.append(str(crs))
            except Exception:
                continue
        if print_list:
            print(repr(crs_list))
        return crs_list

    @staticmethod
    def check_crs_units(crs, units="metre", display=False):
        if display:
            print(f"CRS units are: {crs.axis_info[0].unit_name}")
        if crs.axis_info[0].unit_name == units:
            return True
        else:
            return False

    @staticmethod
    def check_crs_projc(crs):
        print(crs.name)

    @staticmethod
    def pnw_gdf_check_crs_for_calcs(gdf):
        """Checks if a gdf has a suitable crs to perform calculations
        suitable for oregon and washington. """
        if gdf.crs in ["9674", "32610", "32611", "26910", "26911"]:
            return True
        else:
            return False

    @classmethod
    def pnw_check_change_gdf_crs(cls, gdf, crs="9674"):
        if gdf is not None:
            if not cls.pnw_gdf_check_crs_for_calcs(gdf):
                old_crs = gdf.crs.name
                gdf = cls.change_gdf_crs(gdf, crs)
                #print(f"Converting gdf from {old_crs} to {gdf.crs.name}")

        return gdf

    @staticmethod
    def overlay_gdfs(gdf1, gdf2, how='difference'):
        gdf = gpd.overlay(gdf1, gdf2, how=how)
        return gdf


    @staticmethod
    def ask_open_file_or_folder(file=True, file_types=(("All Files", "*.*"),)):
        """If the input is None, then prompt to open a file with Tkinter ask open file
        returns a file path either way
        """
        Tk().withdraw()
        if not file:
            path = filedialog.askdirectory()
        else:
            path = filedialog.askopenfilename(filetypes=file_types)

        return path


    @classmethod
    def load_shapefile(cls, file_path=None, crs="9674", convert_crs=True):
        """
        Takes a shapefile path as input and
        returns a geopandas geodataframe
        """
        if file_path is None:
            file_path = ask_open_file_or_folder(file_types=(("Shapefiles", "*.shp"),))
        try:
            # Load the shapefile into a GeoDataFrame
            gdf = gpd.read_file(file_path)
        except Exception as e:
            print(f"Error loading shapefile: {e}")
            gdf = None
        if convert_crs:
            gdf = cls.pnw_check_change_gdf_crs(gdf, crs)

        return gdf

    @staticmethod
    def write_shapefile_from_gdf(gdf, file_path=None):
        if file_path is None:
            file_path = ask_open_file_or_folder(file=False)
            file_name = input_string("\nEnter filename (NO FILE EXTENSION NEEDED): ")
            if not file_name.endswith(".shp"):
                file_name += ".shp"
            file_path = os.path.join(file_path, file_name)
        gdf.to_file(file_path, driver='ESRI Shapefile')

    @staticmethod
    def add_gdf_to_map_package(gdf, map_package=None, filename=None):
        if gdf is None:
            print("GIS data is empty or None. Nothing was saved to the map package.")
            return None
        if map_package is None:
            map_package = {}
        if filename is None:
            filename = input_string("\nEnter filename (NO FILE EXTENSION NEEDED): ")
            filename = Spreadsheet_Tools.remove_naughty_characters(filename)
            if not filename.endswith(".shp"):
                filename += ".shp"
        map_package[filename] = gdf
        #print(map_package)

        return map_package


    @classmethod
    def write_map_package_to_shps(cls, map_package, folder=None):
        if folder is None:
            folder = ask_open_file_or_folder(file=False)
        for key, value in map_package.items():
            path = os.path.join(folder, key)
            cls.write_shapefile_from_gdf(value, path)
            print(f"{key} saved to {folder}")

        return True


    @staticmethod
    def change_gdf_crs(gdf, crs):
        """Change the crs of a gdf and transform geometries to the new CRS."""
        if "EPSG:" in str(crs):
            crs = str(crs).replace("EPSG:", "")
        # First, set the current CRS if it's not already set
        if gdf.crs is None:
            gdf.set_crs(epsg=crs, inplace=True, allow_override=True)

        # Now transform the geometries to the new CRS
        gdf = gdf.to_crs(epsg=crs)
        return gdf

    @staticmethod
    def calculate_area(geometry):
        """Converts geometry to area"""
        area = geometry.area
        return area

    @classmethod
    def area_column_sq_meters_to_x(cls, gdf, target_unit="feet", col_name=None):
        """Checks if the units of the crs are in metre, then converts from meters
        square to either square feet or acres.
        Parameters:
            gdf: a geopandas geodataframe with a valid crs
            target_unit: either 'feet' or 'acres' or 'meters' (default feet).
            col_name: optional name of column to put area
        """
        if not cls.check_crs_units(gdf.crs, units="metre"):
            print("CRS ERROR OR CRS UNITS NOT IN SQ METERS")
            return None
        if not cls.pnw_gdf_check_crs_for_calcs(gdf):
            print("Incompatible projection")
            return None
        units = {"acre": 0.00024711, "feet": 10.7639104, "meters": 1}

        if target_unit is None:
            target_unit = "meters"
        if col_name is None:
            col_name = target_unit + "_area"
        found = False
        for key, value in units.items():
            if target_unit in key or key in target_unit:
                gdf[col_name] = cls.calculate_area(gdf.geometry) * units[key]
                found = True
                break
        if not found:
            print("unit not supported")
            return None
        return gdf


    @staticmethod
    def plot_single_gdf(gdf, value_column, title="GeoDataFrame Plot", figsize=(10, 10), alpha=0.5):
        if gdf is not None and not gdf.empty:
            # Create a color map based on unique values in the specified column
            unique_values = gdf[value_column].unique()
            rand_cmap = ColorTools.get_random_cmap()
            colors = plt.cm.get_cmap(rand_cmap, len(unique_values))  # You can choose a different colormap

            # Create a plot
            fig, ax = plt.subplots(figsize=figsize)

            # Plot each unique value with a different color
            for idx, value in enumerate(unique_values):
                gdf_subset = gdf[gdf[value_column] == value]
                gdf_subset.plot(ax=ax, color=colors(idx), alpha=alpha, label=value)


            # Set title and labels
            ax.set_title(title)
            ax.set_xlabel("Longitude")
            ax.set_ylabel("Latitude")


            # Show the plot
            plt.show()
        else:
            print("Nothing to plot")

    @staticmethod
    def plot_gdf(gdfs, title="GeoDataFrame Plot", colors=None, figsize=(10, 10), alpha=0.5, basemap=None):
        """
        plot a single, or multiple geopandas geodataframes

        Parameters:
        gdfs (list): a list of geodataframes to plot
        title (str): Title of the plot.
        figsize (tuple): Size of the figure (width, height).
        colors (tuple): Color of the geometries as touple. will not throw an error if not the same length as gdfs
        but you will really want it to be the same length of the list of gdf's
        alpha (float): Transparency level of the geometries (0 to 1).
        """
        # Create a plot
        fig, ax = plt.subplots(figsize=figsize)
        c = 0
        bm_count = 0
        if basemap is not None:
            basemaps = []
            if isinstance(basemap, list):
                for p in basemap:
                    bm = gpd.read_file(p)
                    bm = bm.to_crs(gdfs[0].crs)
                    basemaps.append(bm)
                    bm_count += 1
            else:
                bm = gpd.read_file(basemap)
                bm = bm.to_crs(gdfs[0].crs)
                basemaps.append(bm)
                bm_count += 1
            gdfs = basemaps + gdfs

        if colors is None:
            colors = ColorTools.get_random_color_list(len(gdfs) + bm_count)

        for gdf in gdfs:
            if gdf is not None:
                # Plot the GeoDataFrame
                gdf_plot = gdf.plot(ax=ax, color=colors[c % len(colors)], alpha=alpha)
                c += 1
        if c > 0:
            # Set title and labels
            ax.set_title(title)
            ax.set_xlabel("Longitude")
            ax.set_ylabel("Latitude")

            # Show the plot
            plt.show()
        else:
            print("nothing to plot")

    @staticmethod
    def plot_gdf_dict(gdf_dict, title="GeoDataFrame Plot", figsize=(10, 10), alpha=0.5, legend=None):
        """
        gdf_dict needs to look like
        """
        # Create a plot
        fig, ax = plt.subplots(figsize=figsize)
        rcolors = ColorTools.get_random_color_list(len(gdf_dict))
        c = 0
        for key, (gdf, column, colors) in gdf_dict.items():
            if gdf is not None:
                if column is not None:
                    unique_values = gdf[column].unique()
                    if colors is None:
                        colors = ColorTools.get_random_color_list(len(unique_values))

                    # Create a mapping from unique values to colors
                    color_map = dict(zip(unique_values, colors))

                    # Map colors to the GeoDataFrame based on the column
                    gdf['color'] = gdf[column].map(color_map)

                    # Plot the GeoDataFrame with the mapped colors
                    gdf_plot = gdf.plot(ax=ax, color=gdf['color'], alpha=alpha)

                    c += 1
                else:
                    # Plot the GeoDataFrame
                    if colors is None:
                        colors = rcolors
                    gdf_plot = gdf.plot(ax=ax, color=colors[c % len(colors)], alpha=alpha)
                    c += 1
        if c > 0:
            # Set title and labels
            ax.set_title(title)
            ax.set_xlabel("Longitude")
            ax.set_ylabel("Latitude")

            # Show the plot
            plt.show()
        else:
            print("nothing to plot")

    @classmethod
    def sample_points_proportional(cls, gdf, size, buffer=0):
        """
        Uses geopandas to randomly sample points in a polygon or multipolygon.
        If proportional is true it will divide points randomly for each sub polygon and sample randomly from there.
        :param gdf: a geopandas geodataframe POLYGON geometry. Might work on a line.
        :param size: number of random sampling points required
        sub polygon still gets points proportional to its size but randomly distributed within.
        If false then just num points random throughout.
        :return: a geopandas geodataframe of random POINTS within the input polygon.
        """
        areas = gdf.geometry.area
        total_area = areas.sum()

        proportions = areas / total_area
        n_points_per_polygon = (proportions * size).round().astype(int)

        # add or subtract until the series adds up to size
        total_sampled = n_points_per_polygon.sum()

        while total_sampled != size:
            print(total_sampled)
            n_points_per_polygon[n_points_per_polygon.idxmax()] += (size - total_sampled)
            total_sampled = n_points_per_polygon.sum()

        print(f"Final total sampled: {total_sampled}")

        sampled_points = []
        for polygon, n in zip(gdf.geometry, n_points_per_polygon):
            if n > 0:  # Only sample if n is greater than 0
                gdf_polygon = gpd.GeoSeries([polygon])
                # Use sample_points to sample points within the polygon
                points = gdf_polygon.sample_points(size=n)
                sampled_points.append(points)

        # Combine the sampled points into a single GeoDataFrame
        gdf_points = gpd.GeoDataFrame(geometry=np.concatenate(sampled_points))

        # smooth that multipoint into points
        gdf_points = gdf_points.explode(index_parts=False).reset_index(drop=True)

        gdf_points = cls.change_gdf_crs(gdf_points, nec_plt.crs)

        return gdf_points

    @classmethod
    def sample_points_fixed(cls, gdf, size, buffer=0):
        """
        returns a random sample of pointes FIXED, meaning each polygon in the gdf gets the same num points
        :param gdf: pandas geodataframe
        :param size: number of points PER polygon in the gdf
        :param buffer: distance between sampled plot
        :return: pandas geodataframe with same crs as input gdf
        """
        points = gdf.sample_points(size=size)
        gdf_points = gpd.GeoDataFrame(geometry=points)
        cls.change_gdf_crs(gdf_points, nec_plt.crs)
        return gdf_points

    @classmethod
    def clip_folder_of_shps(cls, clip_gdf, folder=None, overwrite=True):
        """Clips all of the shapefiles in a folder to a single polygon (cliped_gdf)"""

        if not isinstance(clip_gdf, gpd.GeoDataFrame) and clip_gdf.endswith(".shp"):
            clip_gdf = cls.load_shapefile(clip_gdf)

        if folder is None:
            folder = ask_open_file_or_folder(file=False)
        if overwrite:
            suffix = ".shp"
        else:
            suffix = "_clipped.shp"

        for file in os.listdir(folder):
            if file.endswith(".shp"):
                filepath = os.path.join(folder, file)
                gdf = cls.load_shapefile(filepath, crs=clip_gdf.crs)
                cls.plot_gdf([gdf])
                gdf2 = gdf.clip(clip_gdf)
                filepath = filepath.replace(".shp", suffix)
                # gdf.to_file(filepath)
                cls.plot_gdf([gdf2])

    @staticmethod
    def read_raster(file_path, band=1):
        """
        Parameters:
        - file_path (str): Path to the raster file.
        - band (int): The band number to read (default is 1).

        Returns:
        - data (numpy.ndarray): The raster data, clipped if bbox is provided.
        - metadata (dict): Metadata of the raster.
        """
        with rasterio.open(file_path) as src:
            # Read the raster data
            data = src.read(band)

            # Get metadata
            metadata = {
                'driver': src.driver,
                'count': src.count,
                'width': src.width,
                'height': src.height,
                'crs': src.crs,
                'transform': src.transform
            }
            #print(f"Raster loaded into ndarray.. CRS: {metadata['crs']}")

        return data, metadata

    @staticmethod
    def mask_raster_by_range(data, min_val, max_val, transform):
        """If no min or max is set then there is no filter"""
        if min is None and max is None:
            return None
        if min_val is None or min_val == "None":
            min_val = np.min(data[data != -9999])
        if max_val is None or max_val == "None":
            max_val = np.max(data[data != -9999])

        mask_array = (data >= min_val) & (data <= max_val)
        # Apply mask
        clipped_data = np.where(mask_array, data, np.nan)  # Replace unwanted values with NaN
        clipped_data = clipped_data.astype(np.float32)

        # Generate shapes from the raster data
        results = (
            {'geometry': shape(geom), 'value': value}
            for geom, value in shapes(clipped_data, mask=mask_array, transform=transform)
        )

        return results

    @classmethod
    def raster_to_gdf_poly(cls, raster, min=None, max=None, dissolve=True):
        """Converts a raster to a gdf polygon. This is usually a ton of pixel polygons so use
        dissolve=True to make it a big ol blog. min and max are the raster cell values. either or
        or both can be left as None. bbox clips the raster to a box which is useful for big old babys"""
        data, metadata = cls.read_raster(raster, 1)
        #print(metadata)  # Print metadata for reference
        # Mask the raster data by range
        print("Please wait.. This may take a LONG time depending on the raster resolution and clipped area.")
        m = cls.mask_raster_by_range(data, min, max, metadata['transform'])
        # Create a GeoDataFrame
        geometries = list(m)

        if len(geometries) < 1:
            return None
        gdf = gpd.GeoDataFrame.from_records(geometries)
        gdf = gdf.set_geometry(gdf['geometry'])
        if metadata['crs'].to_string() == 'OGC:CRS83':
            crs = 4269
        elif metadata['crs'].to_string() == 'OGC:CRS84':
            crs = 4326
        else:
            crs = input(f"Unknown crs, lookup on internet and enter the corresponding epsg #: ")
            try:
                int(crs)
            except:
                print("nope")
                return None
        gdf = cls.change_gdf_crs(gdf, crs)
        if dissolve:
            gdf = gdf.dissolve()

        return gdf

    @staticmethod
    def filter_gdf(gdf, **kwargs):
        """kwargs format: 'column_name': [list, of, values, in, column, to, filter]
        this way any # of columns can be filtered on any # values

        """
        for k, val in kwargs.items():
            gdf = gdf[gdf[k].isin(list(val))]

        return gdf

    @staticmethod
    def get_elevation_range():
        min = input_int(prompt="Enter minimum elevation (IN FEET) or '-99' for no preference: ",
                        error="Error. Must be between -99 and 29199", ge=-99, le=29199)
        max = -9999
        while max <= min:
            max = input_int(prompt="Enter maximum elevation (IN Feet) or '-99' for no preference: ",
                            error=f"Error. Must be between -99 and {max}", ge=-99, le=29199)
            if max == -99:
                break
            elif max <= min:
                print(f"Maximum elevation must be above: {min}")

        if min == -99:
            min = None
        else:
            min = int(min * 0.3048) # convert ft to meter
        if max == -99:
            max = None
        else:
            max = int(max * 0.3048) # convert ft to meter

        return min, max

    @classmethod
    def get_df_from_gbif(cls, sp_list, sw_lat, sw_lon, ne_lat, ne_lon, crs=9674):
        """Location is a dictionary like this:

        """
        gdf_list = []

        print("\nretrieving data from gbif, records come in chunks of 300")

        for spec in sp_list:
            list_of_dicts = []
            c = 300
            print(f"\n{spec}: ")
            while c == 300:
                out = occurrences.search(scientificName=spec, decimalLatitude=f'{sw_lat}, {ne_lat}',
                                         decimalLongitude=f'{sw_lon}, {ne_lon}',
                                         hasCoordinate=True, offset=len(list_of_dicts)).get('results')

                if len(out) == 300:
                    print(f"{len(list_of_dicts) + 300} records received, more on the way..")

                # new list of dicts with only desired values
                for dic in out:
                    sp_dict = {'species': dic.get('species'), 'latitude': dic.get('decimalLatitude'),
                               'longitude': dic.get('decimalLongitude'), 'date': dic.get('dateIdentified'),
                               'elev_m': dic.get('elevation'), 'references': dic.get('references'),
                               'inst_code': dic.get('institutionCode')}
                    list_of_dicts.append(sp_dict)
                c = len(out)
            # list of dictionaries to a df

            occur = pd.DataFrame.from_records(list_of_dicts)
            print(f"{len(list_of_dicts)} {spec} records total.\n")

            if len(occur) > 0:
                occur = gpd.GeoDataFrame(occur, geometry=gpd.points_from_xy(occur["longitude"], occur["latitude"]), crs="EPSG:4326")
                occur = occur.to_crs(crs)
                gdf_list.append(occur)


        if len(gdf_list) > 0:
            return gdf_list
            #df = pd.concat(gdf_list, axis=0, ignore_index=True)
            #gdf = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df["longitude"], df["latitude"]), crs="EPSG:4326")
            #gdf = gdf.to_crs(crs)
            #return gdf

        else:
            print("No species found")
            return None

    @classmethod
    def clip_raster_to_polygon(cls, raster_path, shapefile_path, output_path, band=1):
        """
        Clips a raster to the extent of a polygon defined in a shapefile.

        :param raster_path: Path to the input raster file.
        :param shapefile_path: Path to the input shapefile containing the polygon.
        :param output_path: Path to save the clipped raster.
        :param band: The band number to read from the raster (default is 1).
        """
        # Read the raster data and metadata
        data, metadata = cls.read_raster(raster_path, band)
        rcrs = metadata["crs"]
        shp = gpd.read_file(shapefile_path)
        shp = shp.to_crs(str(rcrs)[-4:])

        # Open the raster again to create a mask based on the original raster's properties
        with rasterio.open(raster_path) as src:
            out_image, out_transform = rasterio.mask.mask(src, shp.geometry, crop=True)
            out_meta = src.meta.copy()

        # Update metadata for the new raster
        out_meta.update({
            "height": out_image.shape[1],
            "width": out_image.shape[2],
            "transform": out_transform
        })

        # Write the clipped raster to a new file
        with rasterio.open(output_path, 'w', **out_meta) as dest:
            dest.write(out_image)

# testing
if __name__ == "__main__":
    raster_path = r"C:\Users\sperks\Documents\ArcGIS\essential_layers\dems\wc2.1_30s_elev\wc2.1_30s_elev.tif"

    shapefile_path = r"C:\Users\sperks\Documents\ArcGIS\essential_layers\eco_sz_unions\sz_er_or_and_wa.shp"
    output_path = r"C:\Users\sperks\Documents\ArcGIS\essential_layers\dems\wc2.1_30s_elev\wc2.1_30s_elev_or_wa.tif"

    GisTools.clip_raster_to_polygon(raster_path, shapefile_path, output_path)
    asd
    import geopandas as gpd
    import matplotlib.pyplot as plt
    from shapely.geometry import box

    # Define the coordinates for the bounding box
    northeast = (45.5435, -116.9162)  # NE (Latitude, Longitude)
    southwest = (41.991794, -124.848974)  # SW (Latitude, Longitude)

    # Create a bounding box geometry
    bounding_box = box(southwest[1], southwest[0], northeast[1], northeast[0])

    # Create a GeoDataFrame for the bounding box
    gdf_box = gpd.GeoDataFrame(geometry=[bounding_box], crs="EPSG:4326")

    GisTools.plot_gdf([gdf_box])

    asd
    gdf = GisTools.get_df_from_gbif(["Achillea millefolium", "Prunella vulgaris"])
    gdf.to_file(ask_open_file_or_folder(), driver="ESRI Shapefile")
    gdf = gdf.to_crs(9674)
    gdf.to_file(ask_open_file_or_folder(), driver="ESRI Shapefile")
    print(gdf.crs)
    GisTools.plot_gdf([gdf])
    asd
    for x in range(5):
        min, max = GisTools.get_elevation_range()
        gdf = GisTools.raster_to_gdf_poly(R6_ELEVATION, min=min, max=max)
        if gdf is not None:
            print(gdf.crs)
            GisTools.plot_gdf([gdf])

    asd
    filter_dict = {
        'SEED_ZONE': ['30 - 35 Deg. F. / < 2', '20 - 25 Deg. F. / 2 - 3'],
        'US_L3NAME': ['Willamette Valley', 'Cascades']
    }

    gdf = GisTools.load_shapefile(PSZ_ECO_R6)
    gdf.crs
    gdf2 = GisTools.filter_gdf(gdf, **filter_dict)

    GisTools.write_shapefile_from_gdf(gdf, r"C:\Users\sperks\Documents\ArcGIS\shapefiles\SEEM\tttteeesstt.shp")

    gdf2 = GisTools.raster_to_gdf_poly(R6_ELEVATION, 640, max=1219, dissolve=True)
    gdf2 = gdf.to_crs(epsg=9674)

    # GisTools.write_shapefile_from_gdf(gdf, r"C:\Users\sperks\Documents\ArcGIS\shapefiles\SEEM\test2.shp")
    GisTools.plot_gdf([gdf, gdf2], title="Region6 Elevation between x and y")
    asd

    psz_eco_gdf = GisTools.load_shapefile(PSZ_ECO_R6)

    pszeco = psz_eco_gdf[psz_eco_gdf["SEED_ZONE"] == "30 - 35 Deg. F. / < 2"]

    gdf2 = GisTools.overlay_gdfs(gdf, pszeco, how='intersection')
    GisTools.write_shapefile_from_gdf(pszeco, r"C:\Users\sperks\Documents\ArcGIS\shapefiles\SEEM\psz3035lt2.shp")
    GisTools.write_shapefile_from_gdf(gdf2, r"C:\Users\sperks\Documents\ArcGIS\shapefiles\SEEM\test3.shp")

    asd

    ## LOAD FILES ##
    nec_plt = GisTools.load_shapefile(nec_out)

    gdfs = []
    years = ["Baseline_2025", "2026", "2027", "2028"]

    for c in range(4):
        like = "n"
        while like == "n":
            gdf = GisTools.sample_points_proportional(nec_plt, 30)
            GisTools.plot_gdf([nec_plt, gdf], title="GeoDataFrame Plot", colors=("green", "black"),
                              figsize=(10, 10),
                              alpha=0.5, legend=None)
            like = input("Like it? (yn): ")
        year = years[c]
        gdf["Year"] = [year for y in range(len(gdf))]
        gdfs.append(gdf)

    combined_gdf = pd.concat(gdfs, axis=0, ignore_index=True)
    plot_ids = []
    c = 1
    for y in combined_gdf["Year"]:
        if c % 30 == 0:
            code = f"30_{y}"
        else:
            code = f"{c % 30}_{y}"
        c += 1
        plot_ids.append(code)
    combined_gdf["PLot_Id"] = plot_ids
    print(len(combined_gdf))
    GisTools.plot_gdf([nec_plt, combined_gdf], title="GeoDataFrame Plot", colors=("green", "black"), figsize=(10, 10),
                      alpha=0.5, legend=None)

    save = input("Wanna save it? (yn): ")
    if save == "y":
        GisTools.write_shapefile_from_gdf(combined_gdf, plots_out)
