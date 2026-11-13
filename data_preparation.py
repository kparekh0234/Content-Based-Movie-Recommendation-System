# STEP 1: IMPORT REQUIRED LIBRARIES

import pandas as pd
import json
import re
import unicodedata
from pathlib import Path

# Set project and data folder paths
PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"

# STEP 2: LOAD AND COMBINE DATASETS
movies = pd.read_csv(DATA_DIR / "tmdb_5000_movies.csv")

credits = pd.read_csv(DATA_DIR / "tmdb_5000_credits.csv")

movies = movies.merge(
    credits,
    left_on="id",
    right_on="movie_id",
    suffixes=("", "_credits")
)

print("Combined Dataset Shape:", movies.shape)

print("\nTotal Movies Loaded:", len(movies))

# STEP 3: EXTRACT INFORMATION FROM JSON COLUMNS
def extract_names(data):

    # Handle missing or invalid JSON data
    if not isinstance(data, str):
        return []

    try:

        items = json.loads(data)

        if not isinstance(items, list):
            return []

        # Extract valid names
        return [
            item["name"]
            for item in items
            if isinstance(item, dict)
            and isinstance(item.get("name"), str)
            and item["name"].strip()
        ]

    except (ValueError, TypeError):
        return []


def extract_director(data):

    # Handle missing data
    if not isinstance(data, str):
        return []

    try:

        crew = json.loads(data)

        if not isinstance(crew, list):
            return []

        directors = [
            person["name"]
            for person in crew
            if isinstance(person, dict)
            and person.get("job") == "Director"
            and isinstance(person.get("name"), str)
            and person["name"].strip()
        ]

        return directors

    except (ValueError, TypeError):
        return []


# Display sample extracted information

print("\nSample Movie Information:")

print("\nGenres:")
print(extract_names(movies["genres"].iloc[0]))

print("\nKeywords:")
print(extract_names(movies["keywords"].iloc[0]))

print("\nCast:")
print(extract_names(movies["cast"].iloc[0])[:5])

print("\nDirector:")
print(extract_director(movies["crew"].iloc[0]))

# STEP 4: EXTRACT FEATURES FOR ALL MOVIES
movies["genres_list"] = movies["genres"].apply(extract_names)

movies["keywords_list"] = movies["keywords"].apply(extract_names)

# Extract the first five actors
movies["cast_list"] = movies["cast"].apply(
    lambda x: extract_names(x)[:5]
)

movies["director_list"] = movies["crew"].apply(extract_director)

# STEP 5: CREATE SEPARATE TEXT FEATURES
# Keep each feature separate.
# This allows the recommendation model to assign
# different importance to each feature.

movies["genres_text"] = movies["genres_list"].apply(
    lambda x: " ".join(x)
)

movies["keywords_text"] = movies["keywords_list"].apply(
    lambda x: " ".join(x)
)

movies["cast_text"] = movies["cast_list"].apply(
    lambda x: " ".join(x)
)

movies["director_text"] = movies["director_list"].apply(
    lambda x: " ".join(x)
)

movies["overview_text"] = movies["overview"].fillna("")

# STEP 6: IMPROVED TEXT CLEANING
def clean_text(text):

    # Handle missing values
    if pd.isna(text):
        return ""

    # Convert to string
    text = str(text)

    # Normalize Unicode characters.
    # This makes text representation more consistent
    # while preserving accented characters.
    text = unicodedata.normalize("NFKC", text)

    # Separate camelCase words when present.
    # Example: movieStory becomes movie Story.
    text = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text)

    # Convert text to lowercase
    text = text.lower()

    # Replace punctuation and special symbols with spaces.
    # Unicode letters and numbers are preserved.
    text = re.sub(
        r"[^\w\s]",
        " ",
        text,
        flags=re.UNICODE
    )

    # Replace underscores with spaces
    text = text.replace("_", " ")

    # Normalize repeated whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text

# STEP 7: CLEAN ALL FEATURE COLUMNS
feature_columns = [
    "genres_text",
    "keywords_text",
    "cast_text",
    "director_text",
    "overview_text"
]

for column in feature_columns:

    movies[column] = movies[column].apply(clean_text)

# STEP 8: VALIDATE PREPARED DATA
print("\nChecking Prepared Data...")

# Check whether all required feature columns exist
missing_columns = [
    column
    for column in feature_columns
    if column not in movies.columns
]

if missing_columns:

    raise ValueError(
        f"Missing feature columns: {missing_columns}"
    )


# Check missing values in feature columns
missing_features = movies[feature_columns].isnull().sum()

print("\nMissing Values in Feature Columns:")
print(missing_features)


# Check whether feature columns contain empty values
print("\nEmpty Feature Values:")

for column in feature_columns:

    empty_count = (movies[column].str.strip() == "").sum()

    print(f"{column}: {empty_count}")

# STEP 9: DISPLAY PREPARED MOVIE FEATURES
print("\nPrepared Movie Features:")

print(
    movies[
        ["title"] + feature_columns
    ].head(3).to_string(index=False)
)

print("\nTotal Movies Prepared:", len(movies))

# STEP 10: SAVE PREPARED DATASET
movies.to_csv(DATA_DIR / "data_preparation.csv", index=False)

print("\nPrepared dataset saved successfully!")

print("\nPrepared Feature Columns:")
print(feature_columns)

print("\nTotal Prepared Movies:", len(movies))

# STEP 11: DISPLAY TEXT CLEANING EXAMPLES
print("\nText Cleaning Examples:")

sample_titles = [
    "Avatar",
    "Pirates of the Caribbean: At World's End",
    "Spectre"
]

sample_movies = movies[
    movies["title"].isin(sample_titles)
]

print(
    sample_movies[
        ["title", "cast_text", "overview_text"]
    ].to_string(index=False)
)

print("\nDATA PREPARATION COMPLETED SUCCESSFULLY!")