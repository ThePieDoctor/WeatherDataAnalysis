# Weather Data Analysis
# Author: Evan Barrett

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

NUMERIC_COLUMNS = [
    "Temperature_C",
    "Humidity_pct",
    "Precipitation_mm",
    "Wind_Speed_kmh",
]
REQUIRED_COLUMNS = ["Location", "Date_Time", *NUMERIC_COLUMNS]
DATA_FILE = Path(__file__).parent / "weather_data.csv" / "weather_data.csv"

# Load, normalize, and validate the weather CSV.
def load_data(file_path: Path) -> pd.DataFrame:

    if not file_path.is_file():
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    data = pd.read_csv(file_path, skipinitialspace=True)
    data.columns = data.columns.str.strip()
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
    # Error if any columns are missing
    if missing_columns:
        raise ValueError(f"CSV is missing required columns: {', '.join(missing_columns)}")
    # Normalize data types
    data["Location"] = data["Location"].astype("string").str.strip()
    data["Date_Time"] = pd.to_datetime(data["Date_Time"], errors="coerce")
    for column in NUMERIC_COLUMNS:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    # Drop rows with missing values
    original_count = len(data)
    data = data.dropna(subset=REQUIRED_COLUMNS).copy()
    dropped_count = original_count - len(data)
    if dropped_count:
        print(f"Skipped {dropped_count:,} rows with missing or invalid values.")
    # Filter to only see 2024 values
    original_count = len(data)
    data = data[data["Date_Time"].dt.year == 2024].copy()
    outside_year_count = original_count - len(data)
    if outside_year_count:
        print(f"Skipped {outside_year_count:,} rows outside 2024.")
    if data.empty:
        raise ValueError("The CSV contains no valid weather observations from 2024.")
    return data

# Filter the data by city and date range, raising an error if no observations match.
def filter_data(
    data: pd.DataFrame,
    city: str | None,
    start_date: str | None,
    end_date: str | None,
) -> pd.DataFrame:
    # Filter observations by city and inclusive calendar dates.
    filtered = data
    if city:
        filtered = filtered[
            filtered["Location"].str.casefold() == city.strip().casefold()
        ]
    if start_date:
        filtered = filtered[filtered["Date_Time"] >= pd.to_datetime(start_date)]
    if end_date:
        end_exclusive = pd.to_datetime(end_date) + pd.Timedelta(days=1)
        filtered = filtered[filtered["Date_Time"] < end_exclusive]

    if filtered.empty:
        raise ValueError("No observations match the selected city and date range.")
    return filtered.copy()

# Reporting functions to answer the project's questions and show supporting statistics.
def print_report(data: pd.DataFrame, metric: str, top_n: int) -> None:
    # Answer the project's questions and show supporting statistics.
    print(f"\nObservations analyzed: {len(data):,}")
    print(f"Locations: {data['Location'].nunique()}")
    print(
        "Date range: "
        f"{data['Date_Time'].min():%Y-%m-%d} to "
        f"{data['Date_Time'].max():%Y-%m-%d}"
    )
    # Sort by average temperature
    average_temperature = (
        data.groupby("Location")["Temperature_C"]
        .mean()
        .sort_values(ascending=False)
    )
    # Question 1
    print("\nQuestion 1: Which location had the highest average temperature?")
    print(average_temperature.head(top_n).round(2).to_string())
    # Sort by average humidity
    average_humidity = (
        data.groupby("Location")["Humidity_pct"]
        .mean()
        .sort_values(ascending=False)
    )
    # Question 2
    print("\nQuestion 2: Which location had the highest average humidity?")
    print(average_humidity.head(top_n).round(2).to_string())
    
    # Calculate Z-scores and identify outliers for the specified metric.
    standard_deviation = data[metric].std(ddof=0)
    if standard_deviation == 0:
        print(f"\n{metric} has no variation, so Z-scores cannot be calculated.")
    else:
        z_scores = (data[metric] - data[metric].mean()) / standard_deviation
        outliers = data.loc[z_scores.abs() >= 3].copy()
        outliers["Z_score"] = z_scores.loc[outliers.index]
        outliers = outliers.reindex(
            outliers["Z_score"].abs().sort_values(ascending=False).index
        )
        print(f"\n{metric} Z-score outliers (absolute Z-score >= 3): {len(outliers):,}")
        if outliers.empty:
            print("No observations meet the outlier threshold.")
        else:
            print(
                outliers[
                    ["Date_Time", "Location", metric, "Z_score"]
                ].head(top_n).to_string(index=False, float_format=lambda value: f"{value:.2f}")
            )

    chronological = data.sort_values(["Location", "Date_Time"]).reset_index(drop=True)
    changes = (
        chronological.groupby("Location")[metric]
        .pct_change(fill_method=None)
        .mul(100)
    )
    changes = changes.mask(changes.isin([float("inf"), float("-inf")])).dropna()

    if changes.empty:
        print(f"\nNot enough nonzero consecutive {metric} values to calculate percentage change.")
    else:
        largest_change_index = changes.abs().idxmax()
        largest_change = changes.loc[largest_change_index]
        observation = chronological.loc[largest_change_index]
        previous_value = (
            chronological.groupby("Location")[metric]
            .shift(1)
            .loc[largest_change_index]
        )
        print(
            f"\nLargest absolute consecutive {metric} change: "
            f"{largest_change:+.2f}% for {observation['Location']} "
            f"({previous_value:.6g} to {observation[metric]:.6g}) "
            f"at {observation['Date_Time']}"
        )
        print("\nNote: percentage changes can be very large when the previous measurement is close to zero.")

def print_sorted_rows(
    data: pd.DataFrame, column: str, top_n: int, ascending: bool
) -> None:
    # Display the requested rows after sorting by any CSV column.
    sorted_data = data.sort_values(column, ascending=ascending).head(top_n)
    print(f"\nFirst {len(sorted_data)} rows sorted by {column}:")
    print(sorted_data[REQUIRED_COLUMNS].to_string(index=False))

# Save a bar chart comparing average temperatures by location.
def save_temperature_chart(data: pd.DataFrame, output_path: Path) -> None:
    # Save a bar chart comparing average temperatures by location.
    averages = data.groupby("Location")["Temperature_C"].mean().sort_values()
    axis = averages.plot(
        kind="bar",
        figsize=(10, 6),
        color="steelblue",
        title="Average 2024 Temperature by Location",
    )
    axis.set_xlabel("Location")
    axis.set_ylabel("Average temperature (°C)")
    axis.figure.tight_layout()
    axis.figure.savefig(output_path, dpi=150)
    plt.close(axis.figure)
    print(f"\nChart saved to {output_path}")

def positive_integer(value: str) -> int:
    # Parse a positive integer command-line argument.
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number

# Parse command-line arguments for the weather data analysis.
def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze weather observations for U.S. cities in 2024."
    )
    parser.add_argument("--data", type=Path, default=DATA_FILE, help="path to the CSV file")
    parser.add_argument("--city", help="filter by a city, such as Chicago")
    parser.add_argument("--start-date", help="include observations on or after YYYY-MM-DD")
    parser.add_argument("--end-date", help="include observations on or before YYYY-MM-DD")
    parser.add_argument(
        "--metric",
        choices=NUMERIC_COLUMNS,
        default="Wind_Speed_kmh",
        help="numeric column used for Z-scores and percentage change",
    )
    parser.add_argument(
        "--top", type=positive_integer, default=10, help="number of rows to display"
    )
    parser.add_argument(
        "--sort-by",
        choices=REQUIRED_COLUMNS,
        help="also display rows sorted by this CSV column",
    )
    parser.add_argument(
        "--ascending",
        action="store_true",
        help="sort from low to high instead of high to low",
    )
    parser.add_argument(
        "--plot", action="store_true", help="save a chart of average temperature by city"
    )
    return parser.parse_args()

# Main function to execute the weather data analysis
def main() -> None:
    arguments = parse_arguments()
    data = load_data(arguments.data)
    data = filter_data(
        data, arguments.city, arguments.start_date, arguments.end_date
    )
    print_report(data, arguments.metric, arguments.top)

    if arguments.sort_by:
        print_sorted_rows(
            data, arguments.sort_by, arguments.top, arguments.ascending
        )
    if arguments.plot:
        save_temperature_chart(data, Path(__file__).parent / "weather_analysis.png")


if __name__ == "__main__":
    main()
