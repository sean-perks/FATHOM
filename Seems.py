from GisTools import *
from input_validation import *
from load_layers import *


class Seems:
    @classmethod
    def get_sz_er_filter(cls, szer, location=None):
        """VERY specific to the seed zone and ecoregion layer in load_layers
        returns a dict that the user wants to filter the sz_er on columns and values.
        """
        has_sz = False
        has_er = False
        filter_d = {'seed_zone': [], 'US_L3NAME': []}
        if location:
            # protects against project having no defined sz or er
            if len(location["seed_zone"]) > 0:
                has_sz = True
                filter_d['seed_zone'] = location['seed_zone']

            if len(location['US_L3NAME']) > 0:
                has_er = True
                filter_d['US_L3NAME'] = location['US_L3NAME']

            if has_sz and has_er:
                return filter_d

        szer.sort_values(['Tmin_Class'], ascending=[True])

        if not has_sz:
            sz_choices = list(szer['seed_zone'].unique()) + ['DONE']

            print("Enter the number of the seed zone to add!")
            print("Keep adding as many as you want and select the 'DONE' option to move on")
            sz = 0
            while sz != 'DONE':
                sz = select_item_by_number(choices=sz_choices)
                if sz != 'DONE':
                    filter_d['seed_zone'].append(sz)

        if not has_er:
            er_choices = list(szer['US_L3NAME'].unique()) + ['DONE']

            print("Enter the number of the ecoregion to add!")
            print("Keep adding as many as you want and select the 'DONE' option to move on")
            er = 0
            while er != 'DONE':
                er = select_item_by_number(choices=er_choices)
                if er != 'DONE':
                    filter_d['US_L3NAME'].append(er)

        return filter_d


    @classmethod
    def make_szer_elevation_gdf(cls, location=None):
        """Location is the class ProjectManager and if it is set then it imports the location data"""
        szer = GisTools.load_shapefile(PSZ_ECO)
        sz_filter_dict = cls.get_sz_er_filter(szer, location)
        szer = GisTools.filter_gdf(szer, **sz_filter_dict)
        # location is the class ProjectManager and has properties seed_zone, ecoregion, elevation min/max
        if location:
            min = location["minimum_elevation"]
            if min is not None and min != "None":
                min = int(min)*0.3048
            max = location["maximum_elevation"]
            if max is not None and max != "None":
                max = int(max)*0.3048

            if (min is None and max is None) or (min == "None" and max == "None"):
                min, max = GisTools.get_elevation_range()
        else:
            min, max = GisTools.get_elevation_range()

        elevation = GisTools.raster_to_gdf_poly(ELEVATION, min=min, max=max)

        if elevation is None:
            return szer

        elevation = elevation.to_crs(szer.crs)
        szer_elevation_gdf = GisTools.overlay_gdfs(szer, elevation, how='intersection')
        return szer_elevation_gdf

    @classmethod
    def save_seem_locally(cls):
        gdf = cls.make_szer_elevation_gdf()

        return gdf

    @classmethod
    def add_seem_to_map_package(cls):
        gdf = cls.make_szer_elevation_gdf()
        GisTools.add_gdf_to_map_package(gdf)

        return gdf


    @staticmethod
    def seem_menu():
        print("""
    
        Welcome to Seedzone, Ecoregion, and Elevation Mapping Solution (SEEMS)
    
        SEEMS like you came to the right place! ;)
    
        """)

    @staticmethod
    def exit_menu():
        print("""
    
        Well, well, well, it SEEMS like you're done!
    
        or maybe you're just coming apart at the SEEMS!!!!
    
        """)
        return None

    @classmethod
    def run(cls):
        SEEM_MENU = {'Save Locally': Seems.save_seem_locally, 'Add to Map Package': Seems.add_seem_to_package,
                     'EXIT': Seems.exit_menu}
        Seems.seem_menu()
        ans = 0
        x = None
        while ans != 'EXIT':
            ans = select_item_by_number(choices=list(SEEM_MENU.keys()))
            x = SEEM_MENU[ans]()
            if x is not None:
                GisTools.plot_gdf([x])
        return x

if __name__ == "__main__":
    szer = GisTools.load_shapefile(PSZ_ECO)
    print()

