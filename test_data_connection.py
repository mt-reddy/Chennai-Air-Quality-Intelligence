
import pandas as pd

files = {
    "Royapuram": "cleaned_data/Royapuram_cleaned.csv",
    "Arumbakkam": "cleaned_data/Arumbakkam_cleaned.csv",
    "Perungudi": "cleaned_data/Perungudi_cleaned.csv",
    "Velachery": "cleaned_data/Velachery_cleaned.csv"
}

for area, path in files.items():

    print("\n" + "=" * 50)
    print("AREA:", area.upper())
    print("=" * 50)

    df = pd.read_csv(path)

    df["Timestamp"] = pd.to_datetime(
        df["Timestamp"], utc=True
    )

    print("Dataset loaded successfully!")
    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("First timestamp:", df["Timestamp"].min())
    print("Last timestamp:", df["Timestamp"].max())

    print("\nAvailable pollutants:")

    for col in df.columns:
        if col not in ["Station ID", "State", "City",
                       "Station Name", "Timestamp"]:
            print(col)
