import pandas as pd
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Locate project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Load prepared dataset
DATA_FILE = PROJECT_DIR / "data" / "data_preparation.csv"
movies = pd.read_csv(DATA_FILE)


# Movie selected for investigation
target_movie = "Titanic"


# Movies recommended by our current model
comparison_movies = [
    "Cruel Intentions",
    "Fifty Shades of Grey",
    "Angel Eyes",
    "O",
    "Fatal Attraction"
]


# Features to investigate
features = [
    "genres_text",
    "keywords_text",
    "cast_text",
    "director_text",
    "overview_text"
]


# Find Titanic's index
target_index = movies.index[
    movies["title"] == target_movie
][0]


print("\nFEATURE-LEVEL SIMILARITY ANALYSIS")
print("=" * 65)


# Calculate similarity separately for every feature
for feature in features:

    print(f"\nFeature: {feature}")
    print("-" * 50)

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=10000,
        ngram_range=(1, 2)
    )

    feature_matrix = vectorizer.fit_transform(
        movies[feature].fillna("").astype(str)
    )

    similarity_scores = cosine_similarity(
        feature_matrix[target_index],
        feature_matrix
    ).flatten()

    for title in comparison_movies:

        movie_index = movies.index[
            movies["title"] == title
        ][0]

        score = similarity_scores[movie_index] * 100

        print(f"{title}: {score:.2f}%")


print("\nInvestigation completed!")