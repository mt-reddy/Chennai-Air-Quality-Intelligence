import pandas as pd

files = {
    "Royapuram": "cleaned_data/Royapuram_cleaned.csv",
    "Arumbakkam": "cleaned_data/Arumbakkam_cleaned.csv",
    "Perungudi": "cleaned_data/Perungudi_cleaned.csv",
    "Velachery": "cleaned_data/Velachery_cleaned.csv"
}

pollutants = ["PM2.5 (µg/m³)", "PM10 (µg/m³)"]

for area, path in files.items():

    print("\n" + "=" * 60)
    print("STATION:", area.upper())
    print("=" * 60)

    df = pd.read_csv(path)

    for col in pollutants:

        if col not in df.columns:
            continue

        print("\nPOLLUTANT:", col)

        print("Available readings:", df[col].count())
        print("Missing readings:", df[col].isna().sum())
        print("Mean:", round(df[col].mean(), 2))
        print("Median:", round(df[col].median(), 2))
        print("Minimum:", round(df[col].min(), 2))
        print("Maximum:", round(df[col].max(), 2))
        print("Standard deviation:", round(df[col].std(), 2))