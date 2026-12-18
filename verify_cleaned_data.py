
import pandas as pd
import os

files = {
    "Royapuram": "cleaned_data/Royapuram_cleaned.csv",
    "Arumbakkam": "cleaned_data/Arumbakkam_cleaned.csv",
    "Perungudi": "cleaned_data/Perungudi_cleaned.csv",
    "Velachery": "cleaned_data/Velachery_cleaned.csv"
}

for area, path in files.items():

    print("\n" + "=" * 50)
    print("VERIFYING:", area.upper())
    print("=" * 50)

    if not os.path.exists(path):
        print("File not found!")
        continue

    df = pd.read_csv(path)

    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])
    print("Total missing values:", df.isna().sum().sum())
    print("Duplicate rows:", df.duplicated().sum())
    print("Duplicate timestamps:", df["Timestamp"].duplicated().sum())

    print("\nRemaining missing values (Top 10):")
    print(df.isna().sum().sort_values(ascending=False).head(10))

print("\nVERIFICATION COMPLETED")
