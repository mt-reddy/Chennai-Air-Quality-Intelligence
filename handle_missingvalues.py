
import pandas as pd
import os

# Original datasets
files = {
    "Royapuram": "data/Royapuram.csv",
    "Arumbakkam": "data/Arumbakkam.csv",
    "Perungudi": "data/Perungudi.csv",
    "Velachery": "data/Velachery.csv"
}

# Create a separate folder for cleaned datasets
os.makedirs("cleaned_data", exist_ok=True)


# Function to fill only short missing gaps
def fill_short_gaps(series):

    missing = series.isna()

    # Identify consecutive groups of missing values
    groups = missing.ne(missing.shift()).cumsum()

    # Calculate interpolated values
    interpolated = series.interpolate(method="time")

    for group_id, group in series[missing].groupby(groups[missing]):

        # Fill only gaps containing 4 or fewer readings
        if len(group) <= 4:
            series.loc[group.index] = interpolated.loc[group.index]

    return series


# Process each area
for area, path in files.items():

    print("\n" + "=" * 50)
    print("PROCESSING:", area.upper())
    print("=" * 50)

    df = pd.read_csv(path)

    # Convert Timestamp into datetime format
    df["Timestamp"] = pd.to_datetime(
        df["Timestamp"],
        errors="coerce",
        utc=True
    )

    # Remove rows with invalid timestamps
    df = df.dropna(subset=["Timestamp"])

    # Sort data chronologically
    df = df.sort_values("Timestamp")

    # Set Timestamp as index for time-based interpolation
    df = df.set_index("Timestamp")

    # Remove completely empty columns
    empty_columns = df.columns[df.isna().all()].tolist()

    df = df.drop(columns=empty_columns)

    print("Completely empty columns removed:", empty_columns)

    # Select numeric columns, excluding Station ID
    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    numeric_columns = [
        col for col in numeric_columns
        if col != "Station ID"
    ]

    # Record missing values before cleaning
    missing_before = df.isna().sum().sum()

    # Fill short gaps in numeric columns
    for col in numeric_columns:
        df[col] = fill_short_gaps(df[col])

    # Record missing values after cleaning
    missing_after = df.isna().sum().sum()

    # Save cleaned dataset separately
    output_path = f"cleaned_data/{area}_cleaned.csv"

    df.reset_index().to_csv(output_path, index=False)

    print("Missing values before cleaning:", missing_before)
    print("Missing values after cleaning:", missing_after)
    print("Dataset saved:", output_path)

print("\n" + "=" * 50)
print("MISSING VALUE HANDLING COMPLETED")
print("=" * 50)
