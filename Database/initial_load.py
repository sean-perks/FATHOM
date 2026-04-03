import pandas as pd
from SpellCheck import *
from connect import *



if __name__ == "__main__":
    client = connect_and_test()


    ### cleanup stuff from Kathy's original RST DB###
    """
    df = pd.read_excel("raw_data/species.xlsx")
    
    df = df.applymap(SpellCheck.strip_whitespace)
    
    ln = []
    for index, row in df.iterrows():
        if row["SPECIES"] == "sp":
            ln.append(row["GENUS"])
        else:
            ln.append(row["GENUS"] + " " + row["SPECIES"])
    
    df["LATIN_NAME"] = ln
    print(ln)
    df.to_excel("raw_data/species2.xlsx", index=False)
    """