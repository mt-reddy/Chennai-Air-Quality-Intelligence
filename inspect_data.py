
import pandas as pd
import os

# ==========================================================
# 1. DEFINE DATASET PATHS
# ==========================================================

files = {
    "Royapuram": "data/Royapuram.csv",
    "Arumbakkam": "data/Arumbakkam.csv",
    "Perungudi": "data/Perungudi.csv",
    "Velachery": "data/Velachery.csv"
}


# ==========================================================
# 2. INSPECT EACH AREA DATASET
# ==========================================================

for area, path in files.items():

    print("\n")
    print("=" * 70)
    print("CHENNAI AIR QUALITY DATASET:", area.upper())
    print("=" * 70)

    # Check whether file exists
    if not os.path.exists(path):
        print("ERROR: File not found!")
        print("Expected location:", path)
        continue

    # Check file size
    size = os.path.getsize(path)

    print("\nFILE INFORMATION")
    print("-" * 50)
    print("File name:", path)
    print("File size:", size, "bytes")

    if size == 0:
        print("ERROR: This CSV file is empty!")
        continue

    try:

        # Read CSV
        df = pd.read_csv(path)

        # --------------------------------------------------
        # 3. BASIC DATASET INFORMATION
        # --------------------------------------------------

        print("\n1. DATASET DIMENSIONS")
        print("-" * 50)

        print("Total rows:", df.shape[0])
        print("Total columns:", df.shape[1])
        print("Total cells:", df.size)

        # --------------------------------------------------
        # 4. COLUMN INFORMATION
        # --------------------------------------------------

        print("\n2. COLUMN NAMES")
        print("-" * 50)

        for col in df.columns:
            print(col)

        # --------------------------------------------------
        # 5. FIRST AND LAST RECORDS
        # --------------------------------------------------

        print("\n3. FIRST 5 RECORDS")
        print("-" * 50)
        print(df.head())

        print("\n4. LAST 5 RECORDS")
        print("-" * 50)
        print(df.tail())

        # --------------------------------------------------
        # 6. DATA TYPES
        # --------------------------------------------------

        print("\n5. DATA TYPES")
        print("-" * 50)

        print(df.dtypes)

        # --------------------------------------------------
        # 7. MISSING VALUES
        # --------------------------------------------------

        print("\n6. MISSING VALUES")
        print("-" * 50)

        missing = df.isnull().sum()

        print(missing)

        print("\nTotal missing values:", missing.sum())

        print("\nMissing value percentage:")

        missing_percentage = (df.isnull().sum() / len(df)) * 100

        print(missing_percentage.round(2))

        # --------------------------------------------------
        # 8. DUPLICATE RECORDS
        # --------------------------------------------------

        print("\n7. DUPLICATE RECORDS")
        print("-" * 50)

        duplicates = df.duplicated().sum()

        print("Total duplicate rows:", duplicates)

        # --------------------------------------------------
        # 9. STATISTICAL SUMMARY
        # --------------------------------------------------

        print("\n8. STATISTICAL SUMMARY")
        print("-" * 50)

        print(df.describe(include="all"))

        # --------------------------------------------------
        # 10. UNIQUE VALUES
        # --------------------------------------------------

        print("\n9. UNIQUE VALUES IN EACH COLUMN")
        print("-" * 50)

        for col in df.columns:

            print("\nColumn:", col)
            print("Unique values:", df[col].nunique())

        # --------------------------------------------------
        # 11. NUMERIC COLUMN ANALYSIS
        # --------------------------------------------------

        print("\n10. NUMERIC COLUMN ANALYSIS")
        print("-" * 50)

        numeric_df = df.select_dtypes(include="number")

        if not numeric_df.empty:

            print("Minimum values:")
            print(numeric_df.min())

            print("\nMaximum values:")
            print(numeric_df.max())

            print("\nAverage values:")
            print(numeric_df.mean())

        else:
            print("No numeric columns found.")

        # --------------------------------------------------
        # 12. DATE COLUMN CHECK
        # --------------------------------------------------

        print("\n11. DATE COLUMN CHECK")
        print("-" * 50)

        date_columns = [
            col for col in df.columns
            if "date" in col.lower() or "time" in col.lower()
        ]

        if date_columns:

            for col in date_columns:

                print("\nDate column:", col)

                dates = pd.to_datetime(df[col], errors="coerce")

                print("Valid dates:", dates.notna().sum())
                print("Invalid or missing dates:", dates.isna().sum())

                print("Earliest date:", dates.min())
                print("Latest date:", dates.max())

        else:
            print("No obvious date/time column found.")

    except pd.errors.EmptyDataError:

        print("ERROR: No columns to parse. CSV is empty.")

    except pd.errors.ParserError as e:

        print("CSV FORMAT ERROR:", e)

    except Exception as e:

        print("UNEXPECTED ERROR:", e)


# ==========================================================
# 13. FINAL SUMMARY
# ==========================================================

print("\n")
print("=" * 70)
print("INSPECTION OF ALL CHENNAI AIR QUALITY DATASETS COMPLETED")
print("=" * 70)
