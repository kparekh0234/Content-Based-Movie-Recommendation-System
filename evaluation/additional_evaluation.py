import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from scipy.sparse import hstack
from pathlib import Path

# STEP 1: LOAD PREPARED DATASET
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "data" / "data_preparation.csv"

movies = pd.read_csv(DATA_FILE)
print("Dataset loaded successfully!")
print("Total Movies:", len(movies))

# STEP 2: DEFINE EXPERIMENTAL FEATURE WEIGHTS

feature_weights = {
    "genres_text": 1,
    "keywords_text": 3,
    "cast_text": 1,
    "director_text": 1,
    "overview_text": 3
}

# STEP 3: BUILD FEATURE MATRIX

feature_matrices = []

for feature, weight in feature_weights.items():

    feature_data = movies[feature].fillna("").astype(str)

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=10000,
        ngram_range=(1, 2)
    )

    feature_matrix = vectorizer.fit_transform(feature_data)

    # Apply feature importance
    weighted_matrix = feature_matrix * (weight ** 0.5)

    feature_matrices.append(weighted_matrix)

    print(
        f"{feature}: "
        f"Shape = {feature_matrix.shape}, "
        f"Weight = {weight}"
    )


# Combine all feature matrices
feature_matrix = hstack(feature_matrices).tocsr()

print("\nCombined Feature Matrix:", feature_matrix.shape)

# STEP 4: DEFINE RECOMMENDATION FUNCTION

def recommend_movies(movie_title, num_recommendations=5):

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

    # Sort movies by similarity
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

# STEP 5: TEST ADDITIONAL MOVIES

# These movies were not included in our previous evaluation.
# We are testing different genres and movie categories.

test_movies = [
    "Inception",
    "Jurassic Park",
    "The Avengers",
    "Shrek",
    "The Notebook"
]

# STEP 6: DISPLAY RECOMMENDATIONS

for title in test_movies:

    print("\n" + "=" * 60)

    print("RECOMMENDATIONS FOR:", title)

    print("=" * 60)

    results = recommend_movies(title, 5)

    for movie in results:

        print(movie)

# STEP 7: EVALUATION COMPLETED

print("\n" + "=" * 60)

print("ADDITIONAL MODEL EVALUATION COMPLETED!")

print("=" * 60)