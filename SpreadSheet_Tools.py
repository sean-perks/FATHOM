from input_validation import *
import pandas as pd
import re

class Spreadsheet_Tools:

    @staticmethod
    def remove_naughty_characters(input_string):
        out_string = re.sub(r'[\\/*?:"<>|;{}%$!@~`=+&^#]', "", input_string)

        if out_string[0].isdigit() or out_string[0] == '_':
            print(f"Forbidden first character: '{out_string[0]}'")
            out_string = "a" + out_string
            print(f"An 'a' was added to the beginning and is now: {out_string}")

        if input_string != out_string:
            print(f"'{input_string}' changed to '{out_string}'")

        return out_string


    @staticmethod
    def split_column_values(df, col, sep, before=True):
        """
        :param df: dataframe
        :param col: column name of values to split
        :param sep: value to split at. For example 'ANMA - Anaphalis margaratacea' with sep=' - ' would return 'ANMA'
        :param before: if true, keeps value before the split, else keeps value after the split.
        :return: df with column split with the input sep

        usage example:
        df:
                species
            0   ANMA - Anaphalis margaratacea
            1   ACMI2 - Achillea millefolium

            df = split_column_values(df, "species", " -")
        df:
                species
            0   ANMA
            1   ACMI2
        """
        sep_list = []
        for string in df[col]:
            try:
                if before:
                    sep_list.append(string[:string.index(sep)])
                else:
                    sep_list.append(string[string.index(sep):])
            except (ValueError, AttributeError):
                sep_list.append(string)

        df[col] = sep_list

        return df


    @classmethod
    def add_to_list(cls, listy):
        print("\nEnter species to add one at a time and hit 'Enter'")
        print("Enter 'x' to stop!\n")
        listy2 = cls.create_sheet_manual_entry()
        new_list = listy + listy2
        try:
            new_list.sort()
        except Exception as e:
            print("List of mixed values not sorted.\n")

        return new_list

    @classmethod
    def remove_item_from_list(cls, listy):
        rem = 0
        while rem != len(listy):
            choices = listy + ["DONE"]
            rem = select_item_by_number(choices=choices, prompt="\nEnter item number to remove: ", error="Invalid choice.", number=True)
            if rem + 1 == len(choices):
                return listy
            else:
                deleted = listy[rem]
                del listy[rem]
                print(f"{deleted} Has been removed!\n")
        return listy


    @classmethod
    def edit_list_item(cls, listy):
        ed = 0
        while ed != len(listy):
            choices = listy + ["DONE"]
            ed = select_item_by_number(choices=choices, prompt="\nEnter item number to edit: ",
                                        error="Invalid choice.", number=True)
            if ed + 1 == len(choices):
                return listy
            else:
                old_val = listy[ed]
                print(f"\nOld value: {old_val}")
                new_val = input_string(prompt="Enter new value: ", error="What the hell did you type? No.")
                listy[ed] = new_val
                print(f"'{old_val}' has been changed to '{new_val}'\n")
        return listy

    @classmethod
    def edit_dictionary_values(cls, dictionary):
        ed = 0
        while ed != len(dictionary):
            choices = list(dictionary.keys()) + ["DONE"]
            ed = select_item_by_number(choices=choices, prompt="\nEnter item number to edit: ",
                                       error="Invalid choice.", number=False)
            print(ed)
            if ed == "DONE":
                return dictionary
            else:
                old_val = dictionary[ed]
                print(f"\nOld value: {old_val}")
                new_val = input_string(prompt="Enter new value: ", error="What the hell did you type? No.")
                dictionary[ed] = new_val
                print(f"'{old_val}' has been changed to '{new_val}'\n")

        return dictionary

    @classmethod
    def edit_list_item_menu(cls, listy):
        print(f"Your list is: {listy}")
        print("""

                1. Save List
                2. Edit item

                """)
        r = input_string("Select option: ", "Invalid. Enter a # 1- 2")
        while r != '1':
            if r == '2':
                listy = cls.edit_list_item(listy)
            print(f"Your list is: {listy}")
            print("""
                            1. Save List
                            2. Edit item

                            """)
            r = input_string("Select option: ", "Invalid. Enter a # 1- 2")

        return listy


    @classmethod
    def add_remove_edit_list_menu(cls, listy):
        print(f"Your list is: {listy}")
        print("""
        
        1. Save List
        2. Add to List
        3. Remove item
        4. Edit item
        
        """)
        r = input_string("Select option: ", "Invalid. Enter a # 1- 3")
        while r != '1':
            if r == '2':
                listy = cls.add_to_list(listy)
            elif r == '3':
                listy = cls.remove_item_from_list(listy)
            elif r == '4':
                listy = cls.edit_list_item(listy)
            print(f"Your list is: {listy}")
            print("""
                    1. Save List
                    2. Add to List
                    3. Remove item
                    4. Edit item

                    """)
            r = input_string("Select option: ", "Invalid. Enter a # 1- 3")

        return listy


    @classmethod
    def user_entered_list(cls, elem_label=None):
        """Gets a list of n size from user. No checks on what they can enter. Up to them to not
              enter anything bad. It will be spell checked anyway"""
        c = 1
        elem = ''
        listy = []
        if elem_label is None:
            elem_label = "item"

        while elem != 'x':
            elem = input_string(f"Enter {elem_label} {c}: ")
            if elem != 'x':
                listy.append(elem)
            c += 1

        listy = cls.add_remove_edit_list_menu(listy)

        return listy


    @classmethod
    def create_sheet_manual_entry(cls):
        df = pd.DataFrame()
        listy = cls.user_entered_list("species")
        df["species"] = listy

        return df


    @staticmethod
    def load_single_spreadsheet(path=None, sheets=False):
        """
        Loads a spreadsheet from .csv or excel. can specify if want to specify a sheet but only loads one sheet.
        :param path: if None then the user is prompted to open a file with filedialoge
        :param sheets: if True then prompts user to specify the sheet they want
        :return: pandas dataframe
        """
        if path is None:
            path = ask_open_file_or_folder(file=True, file_types=(
                ("csv Files", "*.csv"),
                ("xlsx files", "*.xlsx"),
                ("xls file", "*.xls")))
            if path == "":
                print("Canceled, returning empty DataFrame\n")
                return pd.DataFrame
        if path.endswith(".csv"):
            try:
                df = pd.read_csv(path)
            except Exception as e:
                print(f"{e} FAILED TO LOAD")
                df = None
        else:
            if sheets:
                df = None
                while df is None:
                    sn = input_int("Enter the sheet name (ENTER '0' for sheet 1, '1' for sheet 2 etc..): ")
                    try:
                        df = pd.read_excel(path, sheet_name=int(sn))
                    except:
                        try:
                            df = pd.read_excel(path)
                        except Exception as e:
                            print(f"{e} FAILED TO LOAD")
                            return None
                        df = None
            else:
                df = pd.read_excel(path)
        return df

    @classmethod
    def easy_concat(cls, df1, df2, df1_cols=[], df2_cols=[]):
        """
        Renames cols as needed or prompts user to select the cols from one column that match the other.
        For example from df1 if there is 'species' and 'total_lbs' but in df1 it is 'Scientific Name' and 'Lbs avail',
        The function will just rename the cols that are equivalent from df2 to the ones from df1

        :param df1:
        :param df2:
        :param df1_cols:
        :param df2_cols:
        :return:
        """
        if len(df1_cols) == 0:
            print("Choose the columns from df1 to keep\n")
            df1_cols = cls.get_multiple_col_names(df1)
            print(f"df1 keep columns: {df1_cols}")
        if len(df2_cols) == 0:
            print("\nChoose the columns from df1 to keep\n")
            df2_cols = cls.get_multiple_col_names(df2)
            print(f"df2 keep columns: {df2_cols}\n\n")

        df1 = df1[df1_cols]
        df2 = df2[df2_cols]

        equiv = y_n("Would you like to check for column equivalence between df1 and df2? (y/n): ")

        if equiv:
            print("\nEquivalent columns from df2 will be renamed to df1 columns.")

            rename_dict = cls.create_rename_dictionary(df1_cols, df2_cols)
            if len(rename_dict) > 0:
                df2 = df2.rename(columns=rename_dict)

        combined_df = pd.concat([df1, df2], axis=0, ignore_index=True)

        return combined_df


    @classmethod
    def create_rename_dictionary(cls,df1_cols, df2_cols):
        """
        Create a dictionary to prepare to rename list2 names with list1 equivalents
        :param li1: column names of df1
        :param li2: column names of df2
        :return: dictionary
        """
        rename_dict = {}
        print("\nEquivalent columns from df2 will be renamed to df1 columns.")
        df2_cols.append("No Match")
        for c1 in df1_cols:
            print(f"\nDoes {c1} have an equivalent or matching column name in df2?")
            c2 = select_item_by_number(
                prompt=f"Select the number of the equivalent to {c1}, or no match: ",
                error="No matching column",
                choices=df2_cols
            )
            if c2 != 'No Match':
                rename_dict[c2] = c1

        return rename_dict



    @classmethod
    def get_multiple_col_names(
            cls,
            df,
            prompt="Enter the column number of your choice: ",
            error="column does not exist (enter number)"):
        """
        Returns a list of column names from a df
        :param df: pandas DataFrame
        :param prompt: message for prompt
        :param error: message for error
        :return: list of column names
        """
        cols = []
        cont = True
        confirm = False
        while cont and not confirm:
            col = cls.get_col_name(df)
            cols.append(col)
            cont = y_n("Add another column to the keep list for df1? (y/n): ")
            if not cont:
                print(f"Column name list is: {cols}")
                confirm = y_n("Confirm choice (y) or start over (n): ")
                if not confirm:
                    cont = True
                    cols = []
        return cols

    @classmethod
    def get_col_name(cls, df, prompt="Enter the column number of your choice: ", error="column does not exist (enter number)"):
        """
        Returns a column name from a df chosen by user. If prev is true then the user can
        preview column data before selection.

        :param df: pandas dataframe
        :param prompt: default ask to enter column name
        :param error: col name does not exist. edit if needed
        :return: a single column name
        """
        prev = y_n("Would you like to preview column data before committing? (y/n): ")

        while prev:
            col = select_item_by_number(prompt, error, df.columns)
            print(f"{col}:")
            print(df[col].head())
            cont = y_n("\nEnter 'y' confirm choice, or 'n' to choose again (y/n): ")
            if cont:
                return col

        col = select_item_by_number(prompt, error, df.columns)

        return col




if __name__ == "__main__":
    print("hi")
    str1 = input("Enter string: ")
    str2 = Spreadsheet_Tools.remove_naughty_characters(str1)


    asd
    out = r"C:\Users\sperks\Box\NR-Restor-RestorServicesTeamRestricted\Projects\MarysPeak\Seed Information\2025 seed inventories\test.csv"
    df1 = Spreadsheet_Tools.load_single_spreadsheet(r"C:\Users\sperks\Box\NR-Restor-RestorServicesTeamRestricted\Projects\MarysPeak\Seed Information\2025 seed inventories\mp_5122025_inventory.csv")
    df2 = Spreadsheet_Tools.load_single_spreadsheet(r"C:\Users\sperks\Box\NR-Restor-RestorServicesTeamRestricted\Projects\MarysPeak\Seed Information\2025 seed inventories\natives-r6rst-202308.xlsx")
    print(df1.columns)
    print(df2.columns)

    df2 = Spreadsheet_Tools.split_column_values(df2, "SPECIES", " - ")

    df1_cols = ["Code", "Scientific name", "Source code", "Available lb", "Latitude", "Longitude"]
    df2_cols = ["SPECIES", "SOURCE CODE", "BALANCE (LBS)", "LAT", "LONG"]

    my_df = Spreadsheet_Tools.easy_concat(df1, df2, df1_cols, df2_cols)
    my_df.to_csv(out, index=False)
