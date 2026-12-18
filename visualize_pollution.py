
import pandas as pd
import matplotlib.pyplot as plt

files = {
    "Royapuram": "cleaned_data/Royapuram_cleaned.csv",
    "Arumbakkam": "cleaned_data/Arumbakkam_cleaned.csv",
    "Perungudi": "cleaned_data/Perungudi_cleaned.csv",
    "Velachery": "cleaned_data/Velachery_cleaned.csv"
}

stations = []
pm25_means = []
pm10_means = []

for area, path in files.items():

    df = pd.read_csv(path)

    stations.append(area)

    pm25_means.append(df["PM2.5 (µg/m³)"].mean())
    pm10_means.append(df["PM10 (µg/m³)"].mean())


# PM2.5 Bar Chart

plt.figure(figsize=(8, 5))

plt.bar(stations, pm25_means)

plt.title("Average PM2.5 Levels Across Chennai Stations")
plt.xlabel("Monitoring Stations")
plt.ylabel("Average PM2.5 (µg/m³)")

plt.tight_layout()
plt.show()


# PM10 Bar Chart

plt.figure(figsize=(8, 5))

plt.bar(stations, pm10_means)

plt.title("Average PM10 Levels Across Chennai Stations")
plt.xlabel("Monitoring Stations")
plt.ylabel("Average PM10 (µg/m³)")

plt.tight_layout()
plt.show()
