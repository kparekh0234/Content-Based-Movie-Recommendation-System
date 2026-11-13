from pathlib import Path

import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from scipy.sparse import hstack

# STEP 1: LOAD DATASET
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "data" / "data_preparation.csv"

movies = pd.read_csv(DATA_FILE)

print("Dataset loaded successfully!")
print("Total Movies:", len(movies))

# STEP 2: DEFINE MODEL VERSION 2 WEIGHTS
# Previous experimental model.
# Preserved as our comparison baseline.

version_2_weights = {
    "genres_text": 1,
    "keywords_text": 3,
    "cast_text": 1,
    "director_text": 1,
    "overview_text": 3
}

# STEP 3: DEFINE MODEL VERSION 3 WEIGHTS
# New experimental weights.
# We are reducing genre and director influence because
# our earlier investigation showed that these features
# sometimes produce overly broad recommendations.

version_3_weights = {
    "genres_text": 0.5,
    "keywords_text": 3,
    "cast_text": 1,
    "director_text": 0.5,
    "overview_text": 3
}

# STEP 4: DEFINE TEST MOVIES
# Ten movies from different categories.
# We will use the same movies to compare both models.

test_movies = [
    "The Dark Knight",
    "Titanic",
    "Toy Story",
    "Finding Nemo",
    "Avatar",
    "Inception",
    "Jurassic Park",
    "The Avengers",
    "Shrek",
    "The Notebook"
]

# STEP 5: BUILD FEATURE MATRIX
def build_feature_matrix(weights):

    feature_matrices = []

    for feature, weight in weights.items():

        # Load individual feature text
        feature_data = movies[feature].fillna("").astype(str)

        # Create TF-IDF vectorizer
        vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=10000,
            ngram_range=(1, 2)
        )

        # Convert text into numerical vectors
        feature_matrix = vectorizer.fit_transform(feature_data)

        # Apply feature importance
        weighted_matrix = feature_matrix * (weight ** 0.5)

        feature_matrices.append(weighted_matrix)

    # Combine all feature matrices
    combined_matrix = hstack(feature_matrices).tocsr()

    return combined_matrix

# STEP 6: BUILD RECOMMENDATION FUNCTION
def recommend_movies(movie_title, feature_matrix, num_recommendations=5):

    # Find the selected movie
    movie_indices = movies.index[
        movies["title"].str.strip().str.lower()
        == movie_title.strip().lower()
    ].tolist()

    # Handle invalid movie titles
    if not movie_indices:
        print(f"Movie not found: {movie_title}")
        return []

    movie_index = movie_indices[0]

    # Calculate similarity scores
    similarity_scores = cosine_similarity(
        feature_matrix[movie_index],
        feature_matrix
    ).flatten()

    # Sort by highest similarity
    similar_movies = sorted(
        enumerate(similarity_scores),
        key=lambda x: x[1],
        reverse=True
    )

    recommendations = []

    for index, score in similar_movies:

        # Exclude selected movie
        if index != movie_index:

            recommendations.append({
                "title": movies.iloc[index]["title"],
                "similarity": round(float(score * 100), 2)
            })

        if len(recommendations) == num_recommendations:
            break

    return recommendations

# STEP 7: BUILD MODEL VERSION 2
print("\nBuilding Model Version 2...")

version_2_matrix = build_feature_matrix(version_2_weights)

print("Model Version 2 Created!")
print("Feature Matrix Shape:", version_2_matrix.shape)

# STEP 8: BUILD MODEL VERSION 3
print("\nBuilding Model Version 3...")

version_3_matrix = build_feature_matrix(version_3_weights)

print("Model Version 3 Created!")
print("Feature Matrix Shape:", version_3_matrix.shape)

# STEP 9: COMPARE BOTH MODELS
for title in test_movies:

    print("\n" + "=" * 65)

    print("MOVIE:", title)

    print("=" * 65)

    # Model Version 2 recommendations
    print("\nMODEL VERSION 2:")

    version_2_results = recommend_movies(
        title,
        version_2_matrix,
        5
    )

    for movie in version_2_results:
        print(movie)

    # Model Version 3 recommendations
    print("\nMODEL VERSION 3:")

    version_3_results = recommend_movies(
        title,
        version_3_matrix,
        5
    )

    for movie in version_3_results:
        print(movie)

# STEP 10: EXPERIMENT COMPLETED
print("\n" + "=" * 65)

print("MODEL VERSION 2 VS VERSION 3 COMPARISON COMPLETED!")

print("=" * 65)