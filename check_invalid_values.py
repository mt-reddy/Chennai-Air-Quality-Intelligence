
import pandas as pd

files = {
    "Royapuram": "cleaned_data/Royapuram_cleaned.csv",
    "Arumbakkam": "cleaned_data/Arumbakkam_cleaned.csv",
    "Perungudi": "cleaned_data/Perungudi_cleaned.csv",
    "Velachery": "cleaned_data/Velachery_cleaned.csv"
}

for area, path in files.items():

    print("\n" + "=" * 60)
    print("CHECKING:", area.upper())
    print("=" * 60)

    df = pd.read_csv(path)

    # Select numerical columns
    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    print("\n1. NEGATIVE VALUES")

    for col in numeric_columns:

        count = (df[col] < 0).sum()

        if count > 0:
            print(col, ":", count)

    print("\n2. EXTREMELY HIGH VALUES")

    for col in numeric_columns:

        if df[col].notna().sum() == 0:
            continue

        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)

        iqr = q3 - q1
        upper_limit = q3 + (1.5 * iqr)

        count = (df[col] > upper_limit).sum()

        if count > 0:
            print(
                col,
                "| Possible outliers:",
                count,
                "| Upper limit:",
                round(upper_limit, 2)
            )

    print("\n3. DATA TYPES")

    print(df.dtypes)

print("\n" + "=" * 60)
print("INVALID VALUE CHECK COMPLETED")
print("=" * 60)
