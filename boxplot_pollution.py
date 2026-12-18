
import pandas as pd
import matplotlib.pyplot as plt

files = {
    "Royapuram": "cleaned_data/Royapuram_cleaned.csv",
    "Arumbakkam": "cleaned_data/Arumbakkam_cleaned.csv",
    "Perungudi": "cleaned_data/Perungudi_cleaned.csv",
    "Velachery": "cleaned_data/Velachery_cleaned.csv"
}

pm25_data = []
pm10_data = []
stations = []

for area, path in files.items():

    df = pd.read_csv(path)

    stations.append(area)

    pm25_data.append(df["PM2.5 (µg/m³)"].dropna())
    pm10_data.append(df["PM10 (µg/m³)"].dropna())


# Zoomed PM2.5 Box Plot

plt.figure(figsize=(9, 5))

plt.boxplot(pm25_data, tick_labels=stations)

plt.title("PM2.5 Distribution Across Chennai Stations")
plt.xlabel("Monitoring Stations")
plt.ylabel("PM2.5 (µg/m³)")

plt.ylim(0, 150)

plt.tight_layout()
plt.show()


# Zoomed PM10 Box Plot

plt.figure(figsize=(9, 5))

plt.boxplot(pm10_data, tick_labels=stations)

plt.title("PM10 Distribution Across Chennai Stations")
plt.xlabel("Monitoring Stations")
plt.ylabel("PM10 (µg/m³)")

plt.ylim(0, 200)

plt.tight_layout()
plt.show()
