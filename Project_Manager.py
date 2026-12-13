from input_validation import *
from SpreadSheet_Tools import *
import pandas as pd
import json
from load_layers import *

class ProjectManager:

    def __init__(self, current_location=None, data=None, data_file=LOCATIONS):

        self.data_file = data_file
        self.current_location = current_location

        if data is None:
            try:
                with open(data_file, 'r') as f:
                    # Parsing the JSON file into a Python dictionary
                    self.data = json.load(f)

            except Exception as e:
                print(e)
                exit(0)
        else:
            self.data = data


    def save(self):
        with open(self.data_file, 'w') as out_file:
            json.dump(self.data, out_file, indent=4,
                      ensure_ascii=False)

    def reset(self):
        self.current_location = None

    def set_current_location(self, location):
        self.current_location = location

    def select_location(self):
        self.print_data()
        print(f"\n{len(self.data) + 1}. ADD NEW")
        print(f"{len(self.data) + 2}. BACK\n")

        choices = list(self.data.keys()) + ["ADD NEW"] + ["BACK"]
        sel = input_int("Select item: ", error=f"Must be between 1 - {len(choices) + 2}.", ge= 1, le=len(choices))
        choice = choices[sel - 1]

        if choice == "ADD NEW":
            proj = self.get_new_data()
            self.set_current_location(proj)
            return proj

        elif choice == "BACK":
            return None

        else:
            self.set_current_location(choice)
            return choice

    def location_menu(self):
        def menu():
            print("\nLocation Menu")
            print(f"Available projects: {list(self.data.keys())}")

            print("\n1. Select Location")
            print("2. Add new Location")
            print("3. Plot Locations")
            print("4. Print locations")
            print("\n5. BACK\n")
        menu()

        sel = 0
        while sel != 5:
            sel = input_int("Select choice: ", "Nope.", ge=1, le=5)

            if sel == 1:
                proj = self.select_location()
                if proj is not None:
                    return self.get_current_project()
            elif sel == 2:
                self.get_new_data()
            elif sel == 3:
                print("Plotting is under construction...")
            elif sel == 4:
                self.print_data()
            menu()

        return None




    def print_data(self):
        if len(self.data) < 1:
            print("Empty Data!")
        c = 1
        for key, value in self.data.items():
            print(f"\n{c}. {key}:")
            for k, v in value.items():
                print(f"    {k}: {v}")

            c += 1

    def get_new_data(self):
        location_dict = {}
        project = input_string("Enter project name: ").lower()
        description = input_string(f"Enter a description for {project}: ")
        box = input_lat_lon_box()
        location_dict["project"] = project
        location_dict["description"] = description
        location_dict["ne_lat"] = box['ne_lat']
        location_dict["ne_lon"] = box['ne_lon']
        location_dict["sw_lat"] = box['sw_lat']
        location_dict["sw_lon"] = box['sw_lon']

        print(f"Your data:\n{location_dict}\n")
        location_dict = Spreadsheet_Tools.edit_dictionary_values(location_dict)
        self.data[project] = location_dict
        self.data = dict(sorted(self.data.items()))
        self.save()

        return project

    def add_data(self):
        new_data_dict = self.get_new_data()
        df_dictionary = pd.DataFrame([new_data_dict])
        self.data = pd.concat([self.data, df_dictionary], ignore_index=True)
        return True

    def get_current_project(self):
        if self.current_location is None:
            return None
        return self.data[self.current_location]

    def get_current_project_state(self):
        if self.current_location is None:
            return None
        return self.data[self.current_location]["State"]



if __name__ == "__main__":
    def cat(ld):
        ld.location_menu()
        return ld
    ld = ProjectManager()
    print(ld.get_current_project())
    d = cat(ld)
    f = d.get_current_project()
    print(f)
    print(type(f))
    print(d.get_current_project_state())





