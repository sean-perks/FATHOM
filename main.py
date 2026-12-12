from load_layers import *
from Oh_Sheet import *
import time
import traceback
from datetime import datetime


"""

Main script to start the interactive program FATHOM. 

1 Choose a project location, 
2 spell check latin names,
3 build a habitat map package based on your location and/or
4 scrape occurance data from gbif.org
5 optionally publish to arcgis online

@author: sperks
"""


MENU_CHOICES = ["1", "2", "3"]

def location_menu():
    print("""
    Where are you interested in?
    
    1. Oregon and Washington
    2. Idaho and Montana
    3. All (OR, WA, ID, MT)
    
    """)

def load_menu():
    print("""
    Choose your path:
    
    1. Create your sheet (enter species in manually)
    2. Load a sheet from a .csv or .xlsx (must have column names)
    3. Create Seedzone/Ecoregion/Elevation layer ONLY
    
    4. Exit
    
    """)



def main_menu():
    print(
        """
        Main Menu
        
        Spell Check and Latin Name Tools: 
            1. Spell Check Latin Names
            2. Plant Codes From Latin Names
            3. Scientific Names From Plant Codes
            4. Common Names From Plant Codes or Scientific Names
            5. Print Spreadsheet 
                    
        Misc Tools
            6. Update AGOL Species List with your List (experimental)
            
        Mapping Tools
            7. Create Seedzone/Ecoregion/Elevation Layer
            8. Download Occurrence Date
            9. Plot Map Package
            
        Save
            10. Save Spreadsheet
            11. Save Map Package Locally
            12. Upload Map Package to AGOL
        
        Quit 
            13. Quit     
               
        """
    )

def run():
    print("""

                                 ~~~~~~~~~~ Welcome to FATHOM! ~~~~~~~~~~

                         Fast and Accurate Taxonomy // Habitat and Occurrence Mapping


                         * * * * * * * * * * *  Good Luck!  * * * * * * * * * * *  
                         *  *  *   * *  * *                   *     *     * *   *
                         *  *      * *    *                   *     *     * *   *
                         *  *        *    *                   *     *     * *   
                            *        *                        *           * *    
                            *        *                        *             *    
                            *                                 *             *    
                            *                                 * 
                                                              *                              
                    """)


    load_menu()
    r = input("Select menu option: ")
    while r not in ['1', '2', '3', '4']:
        r = input("Try again! (enter # 1 - 4): ")
    if r == '1':
        print("\nManual Entry")
        print("\nEnter species one at a time and type 'x' to stop!")
        df = Spreadsheet_Tools.create_sheet_manual_entry()
        sh = Oh_Sheet(df, latin="species")

        sh.set_symbol_data(["" for x in range(len(df))])
        sh.set_common_data(["" for x in range(len(df))])
        sh.latin_name_formatting()


    elif r == '2':
        print("Oh Sheet! Select your sheet!")
        print("You may need to minimize windows to find the file dialog pop-up\n")
        sh = Oh_Sheet()
        sh.set_all_column_properties()
        print(f"Loaded {sh.get_length()} records\n")

        sh.verify_df_columns()
        sh.latin_name_formatting()

    elif r == '3':
        gdf = Seems.make_szer_elevation_gdf()
        GisTools.plot_gdf([gdf], title="Seedzone, Ecoregion, and Elevation")
        GisTools.write_shapefile_from_gdf(gdf)
        exit(0)

    else:
        exit(0)

    main_menu()
    prompt = "Select action (1 - 13): "

    r = input(prompt)
    while r != "13":
        if r == "1":
            sh.spell_check_latin()
        elif r == "2":
            sh.get_symbols_from_latin()
        elif r == "3":
            sh.get_latin_from_symbols()
        elif r == "4":
            sh.get_name_from_latin_or_code()
        elif r == "5":
            sh.print_df()
        elif r == "6":
            sh.update_agol_list()
        elif r == "7":
            print("Loading...")
            # project manager is defined on load before everything else from load_layers.py
            sh.get_szer_elev_layer(PROJECT_MANAGER)
        elif r == "8":
            sh.get_gbif_data(PROJECT_MANAGER)
        elif r == "9":
            print("Plotting map package...")
            sh.plot_map_package()
        elif r == "10":
            sh.save_spreadsheet()
        elif r == "11":
            print("Saving map package locally..")
            sh.save_map_package()
        elif r == "12":
            sh.publish_map_package_to_agol()

        else:
            print("I can't FATHOM what you just typed in.. but no")
        main_menu()
        r = input(prompt)

    print("\n\nI can't FATHOM why you would quit, but Byeeeeee :)")




if __name__ == "__main__":

    try:
        run()
    except Exception as e:
        # name error log
        log = os.path.join(ERROR_LOGS_FOLDER, (
            str(datetime.now()).replace("-", "_").replace(":", "").replace(
                " ", "_").replace(".", "_")) + ".txt")
        error_text = traceback.format_exc()
        print("AN ERROR HAS OCCURRED. Contact sean.perks@usda.gov")
        with open(log, "w") as l:
            l.write(error_text)
        print(f"Error details have been saved to the error log: {log}")
        print(e)
        time.sleep(30)

