
import pandas as pd
import os

files = {
    "Royapuram": "data/Royapuram.csv",
    "Arumbakkam": "data/Arumbakkam.csv",
    "Perungudi": "data/Perungudi.csv",
    "Velachery": "data/Velachery.csv"
}

all_reports = []

for area, path in files.items():

    if not os.path.exists(path):
        print(f"{area}: File not found!")
        continue

    df = pd.read_csv(path)

    total_rows = len(df)

    missing_count = df.isnull().sum()
    missing_percent = (missing_count / total_rows) * 100

    report = pd.DataFrame({
        "Area": area,
        "Column": df.columns,
        "Missing Count": missing_count.values,
        "Missing Percentage": missing_percent.round(2).values
    })

    all_reports.append(report)

    print("\n" + "=" * 55)
    print("MISSING VALUES:", area.upper())
    print("=" * 55)

    # Show only columns that contain missing values
    print(
        report[report["Missing Count"] > 0]
        .to_string(index=False)
    )

    # Show completely empty columns
    empty_columns = report[
        report["Missing Percentage"] == 100
    ]["Column"].tolist()

    print("\nCompletely empty columns:")
    print(empty_columns)

# Combine all four area reports
final_report = pd.concat(all_reports, ignore_index=True)

final_report.to_csv("missing_values_by_area.csv", index=False)

print("\nComplete report saved as missing_values_by_area.csv")
