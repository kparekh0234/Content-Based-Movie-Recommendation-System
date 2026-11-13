"""
Duplicate-title investigation for the Movie Recommendation System.

This script identifies repeated movie titles and checks whether they
represent separate movies or exact duplicate rows. It does not modify data.
"""

from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "data" / "data_preparation.csv"

if not DATA_FILE.exists():
    raise FileNotFoundError(
        f"Could not find {DATA_FILE}. Run data_preparation.py first."
    )

movies = pd.read_csv(DATA_FILE)

if "title" not in movies.columns:
    raise KeyError("The prepared dataset does not contain a 'title' column.")

total_rows = len(movies)
unique_titles = movies["title"].dropna().astype(str).nunique()

print("=" * 65)
print("DUPLICATE TITLE INVESTIGATION")
print("=" * 65)
print(f"Total movie rows: {total_rows:,}")
print(f"Unique non-empty titles: {unique_titles:,}")
print(f"Difference: {total_rows - unique_titles:,}")

title_counts = movies["title"].dropna().astype(str).value_counts()
duplicate_titles = title_counts[title_counts > 1]

if duplicate_titles.empty:
    print("\nNo repeated titles found.")
else:
    print(f"\nRepeated title names found: {len(duplicate_titles)}")

    preferred_columns = [
        "id", "title", "original_title", "release_date",
        "original_language", "vote_average"
    ]
    display_columns = [
        column for column in preferred_columns if column in movies.columns
    ]

    for title, count in duplicate_titles.items():
        print("\n" + "-" * 65)
        print(f"Title: {title!r} | Rows: {count}")
        matching_rows = movies[movies["title"].astype(str) == title]

        if display_columns:
            print(matching_rows[display_columns].to_string(index=False))
        else:
            print(matching_rows.to_string(index=False))

exact_duplicate_count = int(movies.duplicated().sum())

print("\n" + "=" * 65)
print(f"Exact duplicate rows across all columns: {exact_duplicate_count}")
print("No dataset files were changed.")
