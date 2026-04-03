from SpreadSheet_Tools import *
from Species_Tools import *
import inspect

class Inventory:

    def __init__(self,
                 df,
                 species_code=None,
                 latin_name=None,
                 common_name=None,
                 available_lbs=None,
                 lat=None,
                 lon=None,
                 seed_zone=None,
                 ecoregion=None,
                 elevation=None):
        """
        :param df: a pandas dataframe
        :param species_code: column name
        :param latin_name: column name
        :param common_name: column name
        :param available_lbs: column name
        :param lat: column name
        :param lon: column name
        :param seed_zone: column name
        :param ecoregion: column name
        :param elevation: column name
        """
        self.df = df
        self.original_columns = df.columns
        self.species_code = species_code
        self.latin_name = latin_name
        self.common_name = common_name
        self.available_lbs = available_lbs
        self.lat = lat
        self.lon = lon
        self.seed_zone = seed_zone
        self.ecoregion = ecoregion
        self.elevation = elevation


    def get_param_names(self):
        # Get the signature of the __init__ method
        signature = inspect.signature(self.__init__)

        # Extract parameter names, excluding "self" and "df"
        param_names = [param.name for param in signature.parameters.values()
                       if param.name not in ["self", "df", "original_columns"]]

        return param_names

    def choose_column_names(self):
        params = self.get_param_names()
        old_cols = list(self.original_columns)
        old_cols.append(None)
        col_dict = {}
        print("For each parameter, choose the equivalent column name from the dataframe: ")
        for p in params:
            print(p)
            col = select_item_by_number(
                f"Select the column equivalent to {p}: ",
                "Column does not exist",
                old_cols)
            col_dict[p] = col
        return col_dict

    def set_column_names(self):
        col_dict = Inventory.choose_column_names(self)
        self.df = self.df.rename(col_dict)

    def print(self):
        print(f"""
        {self.df.head()}
        {self.species_code}
        {self.latin_name}
        {self.common_name}
        {self.available_lbs}
        {self.lat}
        {self.lon}
        {self.seed_zone}
        {self.ecoregion}
        {self.elevation}
        """)


if __name__ == "__main__":
    i1 = Inventory(Spreadsheet_Tools.load_single_spreadsheet())
    i1.print()
    i1.set_column_names()
    i1.print()
