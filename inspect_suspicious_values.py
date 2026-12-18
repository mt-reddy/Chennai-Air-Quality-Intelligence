
import pandas as pd

files = {
    "Royapuram": "cleaned_data/Royapuram_cleaned.csv",
    "Arumbakkam": "cleaned_data/Arumbakkam_cleaned.csv",
    "Perungudi": "cleaned_data/Perungudi_cleaned.csv",
    "Velachery": "cleaned_data/Velachery_cleaned.csv"
}

# Inspect suspicious PM2.5 and PM10 readings in all stations

for area, path in files.items():

    df = pd.read_csv(path)

    print("\n" + "=" * 50)
    print("STATION:", area.upper())
    print("=" * 50)

    columns = ["PM2.5 (µg/m³)", "PM10 (µg/m³)"]

    for col in columns:

        if col not in df.columns:
            continue

        print("\n" + "-" * 40)
        print("COLUMN:", col)
        print("-" * 40)

        suspicious = df[df[col] >= 900]

        print("Number of readings >= 900:", len(suspicious))

        print("\nActual readings:")
        print(suspicious[["Timestamp", col]].head(10))

        print("\nMaximum value:", df[col].max())

        print("Readings exactly 1000:", (df[col] == 1000).sum())

    # Check whether both pollutants equal 1000 simultaneously

    both_max = df[
        (df["PM2.5 (µg/m³)"] == 1000) &
        (df["PM10 (µg/m³)"] == 1000)
    ]

    print("\nBoth PM2.5 and PM10 equal to 1000:")
    print("Number of readings:", len(both_max))

    print(both_max[[
        "Timestamp",
        "PM2.5 (µg/m³)",
        "PM10 (µg/m³)"
    ]])


print("\n" + "=" * 50)
print("SUSPICIOUS VALUE INSPECTION COMPLETED")
print("=" * 50)
