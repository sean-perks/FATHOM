# -*- coding: utf-8 -*-
"""
Created on Thu Aug  3 11:37:31 2023
This is old code that was not built using definitions and needs to be refactored eventually.
It works as is and is fairly accurate at spell check. it is VERY slow, so that needs fixing also

fixme KNOWN ISSUE: If the user has a SYNONYM tht is spelt incorrectly, it will correct the spelling of the synonym but
not change the synonym to the correct name.

@author: sperks
"""
from dask import delayed, compute
import dask.dataframe as dd
from load_layers import *
from input_validation import *
from os.path import expanduser
import numpy as np
from Levenshtein import distance as levenshtein
import pandas as pd




class SpellCheck:
    mega_df = pd.read_pickle(MEGA_DF)
    mega_df = dd.from_pandas(mega_df, npartitions=4)
    mega_df = mega_df.fillna("NONE")

    ALL_SPECIES = set(mega_df["scientific_name"].compute())
    ALL_CODES = set(mega_df["Symbol"].compute())

    SYNONYM_DF = mega_df[mega_df["Synonym Symbol"] != "NONE"]
    SYNONYMS = set(SYNONYM_DF["scientific_name"].compute())
    SYNONYM_CODES = set(SYNONYM_DF["Synonym Symbol"].compute())

    @staticmethod
    def strip_whitespace(x):
        if isinstance(x, str):
            return x.strip()
        return x


    @classmethod
    def symbol_to_latin_lists(cls, symbol_list):
        symbol_list = list(symbol_list)  # in case a series is passed
        # fixme : finish this

    @classmethod
    def spell_code(cls, code, count=3):
        def compute_distances(df):
            df["lev_distance"] = df["Symbol"].apply(
                lambda x: levenshtein(code, x)
            )
            df_sorted = df.sort_values("lev_distance", ascending=True).head(count)

            # get best matches
            return df_sorted[["Symbol", "lev_distance"]]

        meta = pd.DataFrame(columns=["Symbol", "lev_distance"], dtype='object')
        closest_matches = cls.mega_df.map_partitions(compute_distances, meta=meta)
        closest_combined = closest_matches.compute().sort_values("lev_distance", ascending=True).head(
            count).reset_index()

        word_dict = {str(i + 1): row["Symbol"] for i, row in closest_combined.iterrows()}
        return word_dict

    @classmethod
    def spell(cls, word, count=3):
        def compute_distances(df):
            df["lev_distance"] = df["scientific_name"].apply(
                lambda x: levenshtein(word, x)
            )
            df_sorted = df.sort_values("lev_distance", ascending=True).head(count)

            # get best matches
            return df_sorted[["scientific_name", "lev_distance"]]

        meta = pd.DataFrame(columns=["scientific_name", "lev_distance"], dtype='object')
        closest_matches = cls.mega_df.map_partitions(compute_distances, meta=meta)
        closest_combined = closest_matches.compute().sort_values("lev_distance", ascending=True).head(count).reset_index()

        word_dict = {str(i+1): row["scientific_name"] for i, row in closest_combined.iterrows()}
        return word_dict

    @classmethod
    def lookup(cls, name, src_column, target_column):
        # This is still using Dask but performs better with pandas for small lookups
        df = cls.mega_df[cls.mega_df[src_column] == name]
        row = df.compute()
        if not row.empty:
            return row[target_column].iloc[0]
        return None

    @classmethod
    def lookup_symbol(cls, symbol):
        """lookup LATIN from symbol"""
        if not symbol or symbol is np.nan:
            return None
        symbol = symbol.upper()
        # Looking up a scientific name based on its symbol
        return SpellCheck.lookup(symbol, "Symbol", "scientific_name")


    @classmethod
    def lookup_symbol_from_latin(cls, latin):
        # Looking up a latin name based on its symbol
        # This is still using Dask but performs better with pandas for small lookups
        latin = cls.capitol_first_letter(latin)
        return SpellCheck.lookup(latin, "scientific_name", "Symbol")

    @classmethod
    def lookup_common(cls, latin=None, symbol=None):
        if not latin and not symbol:
            return None
        if latin and symbol:
            latin = cls.capitol_first_letter(latin)
            l_cn = SpellCheck.lookup(latin, "scientific_name", "Common Name")
            s_cn = SpellCheck.lookup(symbol, "Symbol", "Common Name")
            if not l_cn and not s_cn:
                print("no match")
                return None
            if l_cn != s_cn:
                print("Common names do not match between the symbol and scientific name: " + l_cn + ", " + s_cn)
                choice = select_item(
                    prompt="\nSelect correct answer: ",
                    error=f"Answer must be in: {[l_cn, s_cn]}",
                    choices=[l_cn, s_cn],
                )
                print(choice)
                return choice
            else:
                print(l_cn)
                return l_cn
        if latin:
            latin = cls.capitol_first_letter(latin)
            com = SpellCheck.lookup(latin, "scientific_name", "Common Name")
            print(com)
            return com
        if symbol:
            com = SpellCheck.lookup(symbol, "Symbol", "Common Name")
            print(com)
            return com

    @classmethod
    def check_synonym(cls, word):
        # Check if the word is a synonym, return the correct name if it's a synonym
        if word not in cls.SYNONYMS:
            return word
        synonym_row = cls.SYNONYM_DF[cls.SYNONYM_DF["scientific_name"] == word]
        synonym_row = synonym_row.compute()
        if not synonym_row.empty:
            new_name = cls.lookup_symbol(synonym_row["Symbol"].iloc[0])
            if new_name is not None:
                return new_name
        return word

    @staticmethod
    def capitol_first_letter(word):
        word = str(word)
        word = word.lower()
        return word[0].upper() + word[1:] if len(word) > 0 else word

    @classmethod
    def check_synonym_codes(cls, code):
        # Check if the word is a synonym, return the correct name if it's a synonym
        if code not in cls.SYNONYM_CODES:
            return code
        synonym_row = cls.SYNONYM_DF[cls.SYNONYM_DF["Synonym Symbol"] == code]
        synonym_row = synonym_row.compute()
        print(synonym_row.head())
        if not synonym_row.empty:
            new_name = synonym_row["Symbol"].iloc[0]
            if new_name is not None:
                return new_name
        return code

    @staticmethod
    def print_dict(dict):
        # Utility function to print the dictionary
        for k, v in dict.items():
            print(f"{k}. {v}")

    @classmethod
    def spell_check_list(cls, species_list, count=3):
        # Main spell-checking function
        new_list = []
        if species_list is None:
            return new_list

        for word in species_list:
            if not word or word is np.nan:
                new_list.append(word)
            else:
                # Word found in the mega USDA list
                if word in cls.ALL_SPECIES:  # We compute the Dask DataFrame for this check
                    checked_word = cls.check_synonym(word)
                    if checked_word != word:
                        accept_synonym = y_n(
                            f"\n{word} is a synonym! Would you like to use the new name: {checked_word}? (y/n): ")
                        if accept_synonym:
                            word = checked_word
                        else:
                            new_list.append(word)
                    else:
                        new_list.append(checked_word)
                # Word not in mega USDA list (spelt wrong)
                else:
                    word_dict = cls.spell(word, count)  # Call the spell method for Levenshtein distance
                    word_dict[str(len(word_dict) + 1)] = "None of these"
                    choices = list(word_dict.keys())
                    print(f"\n\nOriginal spelling: {word}")
                    cls.print_dict(word_dict)

                    choice = select_item(
                        prompt="\nSelect correct spelling: ",
                        error=f"Answer must be in: {list(word_dict.keys())}",
                        choices=choices,
                    )
                    if choice == choices[-1]:
                        new_list.append(word)
                    else:
                        new_list.append(word_dict[choice])

        if new_list == species_list:
            print("\nNo Spelling Errors!")
        return new_list

    @classmethod
    def spell_check_list2(cls, species_list, count=3):
        # Main spell-checking function
        new_list = []
        if species_list is None:
            return new_list

        for word in species_list:
            if not word or word is np.nan:
                new_list.append(word)
            else:
                correct = False
                synonym = False
                checked_word = None
                # Word found in the mega USDA list
                if word in cls.ALL_SPECIES:  # We compute the Dask DataFrame for this check
                    checked_word = cls.check_synonym(word)
                    if checked_word != word:
                        synonym = True
                    else:
                        new_list.append(checked_word)
                        correct = True

                if not correct:
                    # Word not in mega USDA list (spelt wrong)
                    syn_choice = None
                    word_dict = cls.spell(word, count)  # Call the spell method for Levenshtein distance
                    if synonym:
                        syn_choice = f"Synonym Detected: {checked_word}"
                        word_dict[str(len(word_dict) + 1)] = syn_choice
                    word_dict[str(len(word_dict) + 1)] = "None of these"
                    choices = list(word_dict.keys())
                    print(f"\n\nOriginal spelling: {word}")
                    cls.print_dict(word_dict)
                    choice = select_item(
                        prompt="\nSelect correct spelling: ",
                        error=f"Answer must be in: {list(word_dict.keys())}",
                        choices=choices,
                    )
                    if word_dict[choice] == syn_choice:
                        new_list.append(checked_word)
                    if choice == choices[-1]:
                        new_list.append(word)
                    else:
                        word = word_dict[choice]
                        if word in cls.ALL_SPECIES:  # We compute the Dask DataFrame for this check
                            checked_word = cls.check_synonym(word)
                            if checked_word != word:
                                accept_synonym = y_n(
                                    f"\n{word} is a synonym! Would you like to use the new name: {checked_word}? (y/n): ")
                                if accept_synonym:
                                    new_list.append(checked_word)
                                else:
                                    new_list.append(word)
                            else:
                                new_list.append(word)

        if new_list == species_list:
            print("\nNo Spelling Errors!")
        return new_list

if __name__ == "__main__":

    word = input("Enter species name (or'x' to quit!): ")
    while word != "x":
        word = SpellCheck.spell_check_list2([word])
        sym = SpellCheck.lookup_symbol_from_latin(word[0])
        common = SpellCheck.lookup_common(latin=word[0], symbol=sym)
        print(word[0], sym, common)
        print(f"{sym}, {word[0]}")
        word = input("\nEnter species name: ")

    #print(f"The common name for {word[0]} is: {SpellCheck.lookup_common(latin=word[0], symbol=sym)}")
    #print(f"The common name for {word[0]} is: {SpellCheck.lookup_common(latin='Taxus brevifolia', symbol=sym)}")

    #test = ["Eriophyllum laum", "achila millyfoluim", "taxus brevinfolium", "rubuss parvinflorum"]
    #test_result = SpellCheck.spell_check_list(test, 5)
    #file = r"C:\Users\sperks\Box\DorenaGRC\Nursery\Nursery\SeedCollection\AGOL\fixed plant list\PLANT_LIST_for_AGOL_natives_and_weeds.csv"
    '''
    plants = pd.read_csv(file)
    plants = plants.applymap(SpellCheck.strip_whitespace)
    plant_list = list(plants["Other (add to notes)"])

    results = SpellCheck.spell_check_list(plant_list, 5)
    for c in plants.columns:
        plants[c] = results
    plant_list = list(plants["Other (add to notes)"])
    SpellCheck.spell_check_list(plant_list, 5)
    #plants.to_csv(file, index=False)
    '''