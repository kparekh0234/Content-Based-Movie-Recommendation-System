from pathlib import Path

import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# STEP 1: LOAD DATASET
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
DATA_FILE = DATA_DIR / "data_preparation.csv"

movies = pd.read_csv(DATA_FILE)

# STEP 2: DEFINE MOVIES TO INVESTIGATE
test_cases = {
    "Inception": [
        "The Dark Knight Rises",
        "Cypher",
        "Memento",
        "Interstellar",
        "Batman Begins"
    ],

    "The Notebook": [
        "Moonlight Mile",
        "Dreaming of Joseph Lees",
        "The Switch",
        "Hidden Away",
        "My Sister's Keeper"
    ]
}

# STEP 3: DEFINE FEATURES
features = [
    "genres_text",
    "keywords_text",
    "cast_text",
    "director_text",
    "overview_text"
]

# STEP 4: CALCULATE INDIVIDUAL FEATURE SIMILARITIES
for target_movie, recommendations in test_cases.items():

    print("\n" + "=" * 70)
    print("ANALYSING:", target_movie)
    print("=" * 70)

    target_index = movies.index[
        movies["title"] == target_movie
    ][0]

    for feature in features:

        print(f"\nFEATURE: {feature}")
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

        for recommendation in recommendations:

            movie_index = movies.index[
                movies["title"] == recommendation
            ][0]

            score = similarity_scores[movie_index] * 100

            print(f"{recommendation}: {score:.2f}%")


print("\n" + "=" * 70)
print("QUALITY INVESTIGATION COMPLETED!")
print("=" * 70)