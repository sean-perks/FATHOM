import numpy as np

from Project_Manager import *
from load_layers import *
from PublishToAgol import *
from Species_Tools import *
from Seems import *
import os



class Oh_Sheet:
    def __init__(self, df=None, latin="latin", symbol="symbol", common="common", output_folder=None):
        """
        Loads a pandas DataFrame is none is passed in.
        :param df: pandas dataframe
        :param latin: string COLUMN PROPERTY name of latin name column
        :param symbol: string COLUMN PROPERTY name of symbol column
        :param common: string COLUMN PROPERTY name of common name column
        """
        self.output_folder = output_folder
        self.map_package = {}

        if df is None:
            Oh_Sheet.set_df(self)
        else:
            self.df = df.apply(SpellCheck.strip_whitespace)

            self.latin = latin
            self.symbol = symbol
            self.common = common



    def set_df(self, path=None, sheets=False):
        self.df = Spreadsheet_Tools.load_single_spreadsheet(path, sheets).apply(SpellCheck.strip_whitespace)

    def latin_name_formatting(self):
        checked = []
        for l in self.df[self.latin]:
            l = SpellCheck.capitol_first_letter(l)
            checked.append(l)
        self.set_latin_data(checked)

    def set_latin_data(self, data):
        """data is a list"""
        self.df[self.latin] = data

    def set_symbol_data(self, data):
        """data is a list"""
        self.df[self.symbol] = data

    def set_common_data(self, data):
        """data is a list"""
        self.df[self.common] = data

    def set_output(self, output):
        self.output = output

    def get_latin_col(self):
        return self.latin

    def get_symbol_col(self):
        return self.symbol

    def get_common_col(self):
        return self.common

    def get_length(self):
        return len(self.df)
    def get_latin_list(self):
        return list(self.df[self.latin])

    def get_symbol_list(self):
        return list(self.df[self.symbol])

    def get_common_list(self):
        return list(self.df[self.common])

    def get_cols(self):
        return list(self.df.columns)

    def choose_column(self):
        return Spreadsheet_Tools.get_col_name(self.df)

    def set_all_column_properties(self):
        properties = {"Latin Name": "", "USDA Symbol (plant code)": "", "Common Name": ""}
        choices = Oh_Sheet.get_cols(self)
        choices.append("No Match")
        for p in properties.keys():
            print("\nAvailable Columns:")
            c = select_item_by_number(
                prompt=f"Select the equivalent to {p}, or no match: ",
                error="No matching column",
                choices=choices
            )
            if c == "No Match":
                c = None
            properties[p] = c


        self.latin = properties["Latin Name"] or "latin_name"
        self.symbol = properties["USDA Symbol (plant code)"] or "symbol"
        self.common = properties["Common Name"] or "common"

        #self.set_symbol_data(["" for x in range(len(df))])
        #self.set_common_data(["" for x in range(len(df))])
    
    def verify_df_columns(self):
        has_cols = False
        if self.latin not in self.df.columns:
            self.set_latin_data(["" for x in range(len(self.df))])
        else:
            has_cols = True

        if self.symbol not in self.df.columns:
            self.set_symbol_data(["" for x in range(len(self.df))])
        else:
            has_cols = True

        if self.common not in self.df.columns:
            self.set_common_data(["" for x in range(len(self.df))])
        else:
            has_cols = True

        if not has_cols:
            print("NO DATA, Byeeeeee")
            quit(0)
    
    def spell_check_latin(self, count=3):
        checked_list = SpellCheck.spell_check_list2(Oh_Sheet.get_latin_list(self), count)
        self.set_latin_data(checked_list)
        return checked_list

    def get_name_from_latin_or_code(self):
        c = select_item_by_number(
            prompt=f"Select which to use to lookup the common name: ",
            error="Invalid option",
            choices=["Latin Name", "Symbol", "Both", "Back"]
        )
        if c == "Latin Name":
            common = [SpellCheck.lookup_common(latin=s) for s in self.get_latin_list()]
        elif c == "Symbol":
            common = [SpellCheck.lookup_common(symbol=s) for s in self.get_symbol_list()]
        elif c == "Both":
            common = [SpellCheck.lookup_common(latin=l, symbol=s) for l, s in zip(self.get_latin_list(), self.get_symbol_list())]
        else:
            return None
        print("\n")
        self.set_common_data(common)


    def get_symbols_from_latin(self):
        symbols = [SpellCheck.lookup_symbol_from_latin(s) for s in self.df[self.latin]]
        Oh_Sheet.set_symbol_data(self, symbols)
        return symbols

    def get_latin_from_symbols(self):
        latin_names = []
        for s, l in zip(self.df[self.symbol], self.df[self.latin]):
            if s is None or s == "" or s is np.nan:
                latin_names.append(l)
            else:
                latin_names.append(SpellCheck.lookup_symbol(s))
        Oh_Sheet.set_latin_data(self, latin_names)
        return latin_names


    def save_spreadsheet(self):
        print("\nSelect output folder!")
        out = ask_open_file_or_folder(file=False)
        out = os.path.join(out, "my_sheet_.xlsx")

        self.df.to_excel(out, index=False)

        print(f"\nYour sheet has been saved as: {out}")

    def save_map_package(self):
        if len(self.map_package) < 1:
            print("\nMap package is empty!")
            return False

        if self.output_folder is None:
            fold_name = input_string(prompt="Enter output folder name: ", error="Nope!")
            print(f"\nChoose output folder location!")
            folder = ask_open_file_or_folder(file=False)
            folder = os.path.join(folder, fold_name)
            os.mkdir(folder)
            self.output_folder = folder
        else:
            folder = self.output_folder

        for filename, gdf in self.map_package.items():
            filepath = os.path.join(folder, filename)
            gdf.to_file(filepath, driver='ESRI Shapefile')

        return True



    def publish_map_package_to_agol(self):
        if len(self.map_package) < 1:
            print("Map package is EMPTY :)")
            return None

        print("Attempting to connect to ArcGIS Online..")
        gis = PublishToAGOL.ESRI_login()

        feature_name = input_string("Enter a name for the feature service: ")
        feature_name = Spreadsheet_Tools.remove_naughty_characters(feature_name)

        if gis is None:
            print("Esri login failed. Make sure you are logged into rcGIS Pro and are using an arcpy environment.")
            print("contact sean.perks@usda.gov for questions.")

            return None

        if self.output_folder is None or not os.path.exists(self.output_folder):
            saved = self.save_map_package()
            if saved == False:
                return None

        PublishToAGOL.publish(self.output_folder, gis, feature_name)

        return True


    def get_szer_elev_layer(self, projectManager):
        location_dict = projectManager.get_current_project()
        gdf = Seems.make_szer_elevation_gdf(location=location_dict)
        GisTools.add_gdf_to_map_package(gdf, self.map_package)
        return gdf

    def get_gbif_data(self, projectManager):
        #print("\nUse the location manager below to select the 'Area of Interest (AOI)'")
        #print("The area of interest is a box comprised of northeast and southwest coordinates.\n")
        if projectManager.get_current_project() is None:
            loc_dict = projectManager.location_menu()
        else:
            loc_dict = projectManager.get_current_project()
        if loc_dict is None:
            print("No location selected!")
            return None

        gdfs = GisTools.get_df_from_gbif(self.get_latin_list(),
                                        sw_lat=loc_dict["sw_lat"],
                                        sw_lon=loc_dict["sw_lon"],
                                        ne_lat=loc_dict["ne_lat"],
                                        ne_lon=loc_dict["ne_lon"])

        if gdfs is not None:
            if len(gdfs) > 0:
                for gdf in gdfs:

                    filename = list(gdf["species"])[0] + ".shp"
                    GisTools.add_gdf_to_map_package(gdf, self.map_package, filename)

        ## IMPORTANT if user selected a state not a project, this keeps the project None
        #if LOCATION in ["1", "2", "3"]:
         #   projectManager.reset()

    def plot_map_package(self):
        if len(self.map_package) < 1:
            print("Map Package is EMPTY :)")
        else:
            gdfs = []
            for k, v in self.map_package.items():
                if v is not None and len(v) > 0:
                    gdfs.append(v)
                    if v.crs != gdfs[0].crs:
                        v = v.to_crs(gdfs[0].crs)
            if len(gdfs) > 0:
                GisTools.plot_gdf(gdfs, "Map Package", basemap=STATES)
            else:
                print("\nNo valid GIS!")

    def print_df(self):
        print(f"\nColumns: {self.get_cols()}\n")
        print(self.df)

    def update_agol_list(self, agol_species_list_path=AGOL_SPECIES_PATH, arcade_text_path=AGOL_ARCADE_TXT_PATH):
        try:
            df = pd.read_csv(AGOL_SPECIES_PATH)
        except Exception as e:
            print(e)
            print("UNABLE TO CONNECT TO BOX")
            print("make sure you have cascading permission (permission to the rood DorenaGRC folder")
            return None
        a = y_n("This updates the agol list on BOX. ARE YOU SURE? (it's probs fine) (enter y/n): ", "Enter y/n.")
        if a:
            latin_sheet = self.spell_check_latin()
            print(type(latin_sheet))

            l1 = df.iloc[:, 0].tolist()
            l1 = [SpellCheck.strip_whitespace(s) for s in l1]
            for s in latin_sheet:
                if s not in l1:
                    l1.append(s)
                else:
                    print(f"{s} already on agol list!")
            #fixme this needs to extend the df!
            l1.sort()
            new_df = pd.DataFrame(columns=['Other (add to notes)', 'Other (see notes)'])
            new_df.iloc[:, 0] = l1
            new_df.iloc[:, 1] = l1
            try:
                new_df.to_csv(agol_species_list_path, index=False)
                print("Please wait while the arcade code is generated. This may take up to 2 minutes...")
                print(
                    "\nYou can copy and paste the code printed here into the correct calculation on Field Maps Designer\n")
                print(f"Or go to {arcade_text_path} to see the code saved in a text file.")
                arcade = Species_Tools.generate_arcade_domains(l1)
                print(arcade)
                file_object = open(arcade_text_path, 'w')
                file_object.write(arcade)
                file_object.close()
                print(f"\n\nArcade code saved here: {arcade_text_path}")


            except Exception as e:
               print(e)
               print("something has changed.. maybe it is you?")
        else:
            print("good choice.")
            return None



if __name__ == "__main__":
    ### Testing only
    #states_fold = r"C:\Users\sperks\Documents\ArcGIS\essential_layers\states"
    #dest_fold = f"C:/Users/sperks/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/states"
    """
    for f in os.listdir(states_fold):
        if f.endswith(".shp"):
            file = os.path.join(states_fold, f)
            print(file)
            gdf = gpd.read_file(file)
            gdf = gdf.boundary
            dest = os.path.join(dest_fold, f)
            gdf.to_file(dest, index=False)
    """
    pass
    #sheets = Oh_Sheet()
    #sheets.set_all_column_properties()
    #sheets.update_agol_list()

    #sheets.spell_check_latin()
    #sheets.get_symbols_from_latin()
    #sheets.save()
