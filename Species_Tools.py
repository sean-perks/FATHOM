from SpellCheck import *

class Species_Tools:

    @staticmethod
    def list_codes_to_species(codes):
        """From a list of plant codes, returns list of latin names"""
        codes = list(codes)  # can take pandas series as input
        latin_list = []
        for code in codes:
            latin = SpellCheck.lookup_symbol(code)
            if latin is None:
                print(f"{code} NOT FOUND")
                latin_list.append("")
            else:
                latin_list.append(latin)

        return latin_list

    @staticmethod
    def list_species_to_codes(species):
        """from a list of latin names, return the plant codes"""
        species = list(species)
        codes_list = []
        for sp in species:
            code = SpellCheck.lookup_symbol_from_latin(sp)
            if code is None:
                print(f"{sp} NOT FOUND")
                codes_list.append("")
            else:
                codes_list.append(code)

        return codes_list

    @staticmethod
    def generate_arcade_domains(species_list, codes_list=None):
        """from a list of latin names, generates key value pairs that can be copied into arcade

        example arcade is:
        var speciesMapping = {
            "Prunella vulgaris": "PRVU",
            "Achillea millefolium": "ACMI2",
        };
        """
        if codes_list is None:
            codes_list = Species_Tools.list_species_to_codes(species_list)
            if "" in codes_list:
                print("MISSING CODES! ABORTING")
                return None
        else:
            if len(species_list) != len(codes_list):
                print("SPECIES AND CODE LISTS NOT THE SAME LENGTH, ABORTING")
                return None

        if "" in species_list:
            print("MISSING SPECIES! ABORTING")
            return None

        sp_code_dict = {}
        sp_code_dict["Other (see notes)"] = "Other (see notes)"
        for species, code in zip(species_list, codes_list):
            sp_code_dict[species] = code

        output = "var speciesMapping = {\n"
        for species, symbol in sp_code_dict.items():
            output += f'    "{species}": "{symbol}",\n'
        output = output.rstrip(",\n") + "\n};"  # Remove the last comma and add closing brace

        output += '\nreturn speciesMapping[$feature.Species];'

        return output






if __name__=="__main__":
    print("sup")
