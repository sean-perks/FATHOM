from GisTools import *
import os
"""

Local paths to stuff

"""

USER = os.getlogin()


##############  OTHER DATA and CSV's

ERROR_LOGS_FOLDER = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/error_logs"

MEGA_DF = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/Database/mega_species_list_pickle.pkl"

AGOL_SPECIES_PATH = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/AGOL/drop_down_csvs/PLANT_LIST_for_AGOL.csv"

AGOL_ARCADE_TXT_PATH = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/AGOL/drop_down_csvs/PLANT_LIST_ARCADE_CODE.txt"

LOCATIONS = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/Database/locations.json"


############ other IS

R6_FORESTS = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/r6_forests.shp"


### start menu
from Project_Manager import *


print("""

Before we start...

A location and a species list are required for this program. 
    (choose any project if you only plan to spell check)

""")

PROJECT_MANAGER = ProjectManager()
PROJECT_MANAGER.location_menu()
state = PROJECT_MANAGER.get_current_project_state()
if "Oregon" in state or "Washington" in state:
    PSZ_ECO = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/sz_er_or_and_wa.shp"
    ELEVATION = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/r6_dem/PRISM_us_dem_800m_bil_R6.bil"
    STATES = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/states/or_wa.shp"
elif "Idaho" in state or "Montana" in state:
    PSZ_ECO = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/sz_er_id_and_mt.shp"
    ELEVATION = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/dems/id_mt_wc2.1_5m_elev.tif"
    STATES = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/states/id_mt.shp"
else:
    PSZ_ECO = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/sz_er_or_wa_id_mt.shp"
    ELEVATION = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/dems/or_wa_id_mt_wc2.1_5m_elev.tif"
    STATES = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/states/or_wa_id_mt.shp"


"""
LOCATION = None
while LOCATION not in ["1", "2", "3", "4"]:
    LOCATION = input("Select location of interest (1 - 4): ")

if LOCATION == "1":
    PSZ_ECO = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/sz_er_or_and_wa.shp"
    ELEVATION = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/dems/or_wa_wc2.1_5m_elev.tif"
    STATES = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/states/or_wa.shp"
    PROJECT_MANAGER = ProjectManager()
elif LOCATION == "2":
    PSZ_ECO = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/sz_er_id_and_mt.shp"
    ELEVATION = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/dems/id_mt_wc2.1_5m_elev.tif"
    STATES = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/states/id_mt.shp"
    PROJECT_MANAGER = ProjectManager()
elif LOCATION == "3":
    PSZ_ECO = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/sz_er_or_wa_id_mt.shp"
    ELEVATION = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/dems/or_wa_id_mt_wc2.1_5m_elev.tif"
    STATES = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/states/or_wa_id_mt.shp"
    PROJECT_MANAGER = ProjectManager()
else:
    PROJECT_MANAGER = ProjectManager()
    PROJECT_MANAGER.location_menu()
    state = PROJECT_MANAGER.get_current_project_state()
    if "Oregon" in state or "Washington" in state:
        PSZ_ECO = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/sz_er_or_and_wa.shp"
        ELEVATION = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/dems/or_wa_wc2.1_5m_elev.tif"
        STATES = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/states/or_wa.shp"
    elif "Idaho" in state or "Montana" in state:
        PSZ_ECO = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/sz_er_id_and_mt.shp"
        ELEVATION = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/dems/id_mt_wc2.1_5m_elev.tif"
        STATES = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/states/id_mt.shp"
    else:
        PSZ_ECO = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/sz_er_or_wa_id_mt.shp"
        ELEVATION = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/dems/or_wa_id_mt_wc2.1_5m_elev.tif"
        STATES = f"C:/Users/{USER}/Box/DorenaGRC/Nursery/Nursery/SeedCollection/FATHOM/essential_layers/states/or_wa_id_mt.shp"


"""
if __name__ == "__main__":
    print()