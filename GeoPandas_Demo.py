import geopandas as gpd

from tkinter import filedialog
from input_validation import *
from GisTools import *
import os


R6_FORESTS = r"C:\Users\sperks\Documents\ArcGIS\essential_layers\r6_forests.shp"
urban = r"C:\Users\sperks\Downloads\cb_2018_us_ua10_500k\cb_2018_us_ua10_500k.shp"
states = r"C:\Users\sperks\Downloads\cb_2018_us_state_500k\cb_2018_us_state_500k.shp"

ugdf = gpd.read_file(urban)
sgdf = gpd.read_file(states)

keep_urban = []
for a in ugdf["NAME10"]:
    if "OR" in a or "WA" in a or "ID" in a:
        keep_urban.append(a)

r6U = ugdf[ugdf["NAME10"].isin(keep_urban)]


r6S = sgdf[sgdf["NAME"].isin(["Oregon", "Washington", "Idaho"])].boundary
GisTools.plot_gdf([r6S])
output = r"C:\Users\sperks\Downloads\cb_2018_us_state_500k\orwaid_lines.shp"
r6S.to_file(output, driver="ESRI Shapefile")
forests_gdf = gpd.read_file(R6_FORESTS)

forests_gdf.describe()

forests_gdf.columns

forests_gdf.crs

GisTools.plot_single_gdf(forests_gdf, "FORESTNAME", title="R6 Forests")

selected_forest = select_item_by_number("Enter forest: ", error="nope!", choices=list(forests_gdf["FORESTNAME"].unique()))


forest_gdf = forests_gdf[forests_gdf["FORESTNAME"] == selected_forest]

GisTools.plot_gdf([forest_gdf], title=selected_forest)

forest_gdf.crs

point_path = filedialog.askopenfilename(filetypes=(("HI shps only", "*.shp"),))
print(type(point_path))

point_gdf = gpd.read_file(point_path)
point_gdf.crs

point_gdf = point_gdf.to_crs(forest_gdf.crs)
point_gdf.crs
GisTools.plot_gdf([forest_gdf, point_gdf])

clipped_points = gpd.overlay(point_gdf, forest_gdf, how='intersection')

GisTools.plot_gdf([forest_gdf, clipped_points])

folder = filedialog.askdirectory()
geodb_name = input("Enter geodatabase name: ")

geodb_name += ".gdb"

geo_path = os.path.join(folder, geodb_name)

forest_layer = selected_forest.replace(" ",  "_")
point_layer = os.path.basename(point_path).replace(".shp", "").replace(" ", "_")

forest_gdf.to_file(geo_path, layer=forest_layer, driver='OpenFileGDB')
clipped_points.to_file(geo_path, layer=point_layer, driver='OpenFileGDB')


####  NOTES  ####
#print(os.path.basename(R6_FORESTS).replace(".shp", ""))
#path = filedialog.askopenfilename(filetypes=(("all files", "*.*"),))
#driver='OpenFileGDB'