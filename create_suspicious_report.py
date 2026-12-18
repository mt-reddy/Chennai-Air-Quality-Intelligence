
import pandas as pd
import os

files = {
    "Royapuram": "cleaned_data/Royapuram_cleaned.csv",
    "Arumbakkam": "cleaned_data/Arumbakkam_cleaned.csv",
    "Perungudi": "cleaned_data/Perungudi_cleaned.csv",
    "Velachery": "cleaned_data/Velachery_cleaned.csv"
}

reports = []

for area, path in files.items():

    df = pd.read_csv(path)

    for col in ["PM2.5 (µg/m³)", "PM10 (µg/m³)"]:

        suspicious = df[df[col] >= 900].copy()

        if len(suspicious) > 0:

            report = pd.DataFrame({
                "Station": area,
                "Timestamp": suspicious["Timestamp"],
                "Pollutant": col,
                "Value": suspicious[col],
                "Exactly_1000": suspicious[col] == 1000
            })

            reports.append(report)

if reports:

    final_report = pd.concat(reports, ignore_index=True)

    os.makedirs("reports", exist_ok=True)

    final_report.to_csv(
        "reports/suspicious_readings_report.csv",
        index=False
    )

    print("Suspicious readings report created!")
    print("Total suspicious readings:", len(final_report))
    print("Readings exactly 1000:",
          final_report["Exactly_1000"].sum())

else:
    print("No suspicious readings found.")
