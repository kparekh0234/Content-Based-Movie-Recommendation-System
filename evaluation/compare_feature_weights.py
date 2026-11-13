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

# STEP 2: DEFINE TWO SETS OF FEATURE WEIGHTS
# Original weights - our baseline model
original_weights = {
    "genres_text": 3,
    "keywords_text": 3,
    "cast_text": 2,
    "director_text": 2,
    "overview_text": 2
}


# Experimental weights - our new model
experimental_weights = {
    "genres_text": 1,
    "keywords_text": 3,
    "cast_text": 1,
    "director_text": 1,
    "overview_text": 3
}

# STEP 3: DEFINE TEST MOVIES
test_movies = [
    "The Dark Knight",
    "Titanic",
    "Toy Story",
    "Finding Nemo",
    "Avatar"
]

# STEP 4: CREATE MODEL FUNCTION
def build_feature_matrix(weights):

    feature_matrices = []

    for feature, weight in weights.items():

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

    # Combine all feature matrices
    combined_matrix = hstack(feature_matrices).tocsr()

    return combined_matrix

# STEP 5: DEFINE RECOMMENDATION FUNCTION
def recommend_movies(movie_title, feature_matrix, num_recommendations=5):

    movie_indices = movies.index[
        movies["title"].str.strip().str.lower()
        == movie_title.strip().lower()
    ].tolist()

    if not movie_indices:
        print(f"Movie not found: {movie_title}")
        return []

    movie_index = movie_indices[0]

    # Calculate similarity for the selected movie only
    similarity_scores = cosine_similarity(
        feature_matrix[movie_index],
        feature_matrix
    ).flatten()

    # Sort by similarity
    similar_movies = sorted(
        enumerate(similarity_scores),
        key=lambda x: x[1],
        reverse=True
    )

    recommendations = []

    for index, score in similar_movies:

        if index != movie_index:

            recommendations.append({
                "title": movies.iloc[index]["title"],
                "similarity": round(float(score * 100), 2)
            })

        if len(recommendations) == num_recommendations:
            break

    return recommendations

# STEP 6: BUILD ORIGINAL MODEL
print("\nBuilding Original Model...")

original_matrix = build_feature_matrix(original_weights)

print("Original Model Created!")
print("Feature Matrix Shape:", original_matrix.shape)

# STEP 7: BUILD EXPERIMENTAL MODEL
print("\nBuilding Experimental Model...")

experimental_matrix = build_feature_matrix(experimental_weights)

print("Experimental Model Created!")
print("Feature Matrix Shape:", experimental_matrix.shape)

# STEP 8: COMPARE BOTH MODELS
for title in test_movies:

    print("\n" + "=" * 65)
    print("MOVIE:", title)
    print("=" * 65)

    print("\nORIGINAL MODEL RECOMMENDATIONS:")

    original_results = recommend_movies(
        title,
        original_matrix,
        5
    )

    for movie in original_results:
        print(movie)

    print("\nEXPERIMENTAL MODEL RECOMMENDATIONS:")

    experimental_results = recommend_movies(
        title,
        experimental_matrix,
        5
    )

    for movie in experimental_results:
        print(movie)


print("\n" + "=" * 65)
print("MODEL COMPARISON COMPLETED!")
print("=" * 65)