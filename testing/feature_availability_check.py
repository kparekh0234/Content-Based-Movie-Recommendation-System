import pandas as pd
from pathlib import Path

# Locate the main project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Load prepared movie dataset
DATA_FILE = PROJECT_DIR / "data" / "data_preparation.csv"
movies = pd.read_csv(DATA_FILE)

# Features used by our recommendation model
feature_columns = [
    "genres_text",
    "keywords_text",
    "cast_text",
    "director_text",
    "overview_text"
]

print("=" * 65)
print("FEATURE AVAILABILITY REPORT")
print("=" * 65)

# Check how much information each feature contains
for column in feature_columns:

    total_movies = len(movies)

    available_movies = (
        movies[column]
        .fillna("")
        .str.strip()
        .ne("")
        .sum()
    )

    missing_movies = total_movies - available_movies

    availability_percentage = (
        available_movies / total_movies
    ) * 100

    print(f"\nFeature: {column}")
    print("Available Movies:", available_movies)
    print("Missing Movies:", missing_movies)
    print(
        "Availability:",
        round(availability_percentage, 2),
        "%"
    )

print("\n" + "=" * 65)
print("FEATURE AVAILABILITY CHECK COMPLETED!")
print("=" * 65)