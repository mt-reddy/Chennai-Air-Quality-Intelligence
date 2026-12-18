
import pandas as pd
import os

files = {
    "Royapuram": "data/Royapuram.csv",
    "Arumbakkam": "data/Arumbakkam.csv",
    "Perungudi": "data/Perungudi.csv",
    "Velachery": "data/Velachery.csv"
}

summary = []

for area, path in files.items():

    if not os.path.exists(path):
        print(f"{area}: FILE NOT FOUND")
        continue

    df = pd.read_csv(path)

    df["Timestamp"] = pd.to_datetime(
        df["Timestamp"], errors="coerce", utc=True
    )

    summary.append({
        "Area": area,
        "Total Rows": len(df),
        "Total Columns": len(df.columns),
        "Missing Timestamps": df["Timestamp"].isna().sum(),
        "Duplicate Rows": df.duplicated().sum(),
        "Duplicate Timestamps": df["Timestamp"].dropna().duplicated().sum(),
        "PM2.5 Missing %": round(df["PM2.5 (µg/m³)"].isna().mean() * 100, 2),
        "PM10 Missing %": round(df["PM10 (µg/m³)"].isna().mean() * 100, 2),
        "NO2 Missing %": round(df["NO2 (µg/m³)"].isna().mean() * 100, 2),
        "SO2 Missing %": round(df["SO2 (µg/m³)"].isna().mean() * 100, 2)
    })

report = pd.DataFrame(summary)

print("\n===== CHENNAI AIR QUALITY DATA SUMMARY =====\n")

# Display the report in smaller sections
print("\n--- BASIC DATASET INFORMATION ---")
print(report[
    ["Area", "Total Rows", "Total Columns",
     "Missing Timestamps", "Duplicate Rows",
     "Duplicate Timestamps"]
].to_string(index=False))

print("\n--- POLLUTANT MISSING VALUES (%) ---")
print(report[
    ["Area", "PM2.5 Missing %", "PM10 Missing %",
     "NO2 Missing %", "SO2 Missing %"]
].to_string(index=False))

report.to_csv("air_quality_summary.csv", index=False)

print("\nReport saved as air_quality_summary.csv")
