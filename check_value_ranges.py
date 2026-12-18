
import pandas as pd

files = {
    "Royapuram": "cleaned_data/Royapuram_cleaned.csv",
    "Arumbakkam": "cleaned_data/Arumbakkam_cleaned.csv",
    "Perungudi": "cleaned_data/Perungudi_cleaned.csv",
    "Velachery": "cleaned_data/Velachery_cleaned.csv"
}

for area, path in files.items():

    print("\n" + "=" * 60)
    print("VALUE RANGE CHECK:", area.upper())
    print("=" * 60)

    df = pd.read_csv(path)

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    for col in numeric_columns:

        minimum = df[col].min()
        maximum = df[col].max()

        print(
            f"{col:<25} | Min: {minimum:>10.2f} | Max: {maximum:>10.2f}"
        )

print("\n" + "=" * 60)
print("VALUE RANGE CHECK COMPLETED")
print("=" * 60)
