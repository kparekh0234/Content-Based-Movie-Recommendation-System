import pandas as pd
from pathlib import Path
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Locate the main project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# 1. LOAD DATA
movies = pd.read_csv(PROJECT_DIR / "data" / "data_preparation.csv")
labels = pd.read_csv(PROJECT_DIR / "data" / "evaluation_labels.csv")

test_movies = [
    "Toy Story",
    "Jurassic Park",
    "The Avengers",
    "Shrek",
    "Inception",
    "Titanic",
    "The Dark Knight",
    "Finding Nemo",
    "Avatar"
]

print("Dataset loaded successfully!")
print("Total Movies:", len(movies))

# 2. DEFINE MODEL WEIGHTS
original_weights = {
    "genres_text": 3,
    "keywords_text": 3,
    "cast_text": 2,
    "director_text": 2,
    "overview_text": 2
}

experimental_weights = {
    "genres_text": 1,
    "keywords_text": 3,
    "cast_text": 1,
    "director_text": 1,
    "overview_text": 3
}

# 3. GENERATE TOP FIVE RECOMMENDATIONS
def generate_recommendations(weights, model_name):

    feature_matrices = []

    for feature, weight in weights.items():

        vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=10000,
            ngram_range=(1, 2)
        )

        matrix = vectorizer.fit_transform(
            movies[feature].fillna("")
        )

        weighted_matrix = matrix * (weight ** 0.5)

        feature_matrices.append(weighted_matrix)

    feature_matrix = hstack(feature_matrices).tocsr()

    print(f"\n{model_name} built successfully!")

    results = []

    for query_movie in test_movies:

        movie_indices = movies.index[
            movies["title"].str.lower() == query_movie.lower()
        ].tolist()

        if not movie_indices:
            print("Movie not found:", query_movie)
            continue

        movie_index = movie_indices[0]

        # Calculate similarity against all movies
        scores = cosine_similarity(
            feature_matrix[movie_index],
            feature_matrix
        ).flatten()

        # Get highest similarity indices
        ranked_indices = scores.argsort()[::-1]

        count = 0

        for index in ranked_indices:

            if index == movie_index:
                continue

            recommended_title = movies.iloc[index]["title"]

            results.append({
                "query_movie": query_movie,
                "model": model_name,
                "rank": count + 1,
                "recommended_movie": recommended_title,
                "similarity": round(float(scores[index]) * 100, 2)
            })

            count += 1

            if count == 5:
                break

    return results

# 4. BUILD BOTH MODELS
original_results = generate_recommendations(
    original_weights,
    "Original"
)

experimental_results = generate_recommendations(
    experimental_weights,
    "Experimental_V2"
)

all_results = original_results + experimental_results

# 5. MATCH EXISTING RELEVANCE LABELS
labels["relevant"] = pd.to_numeric(
    labels["relevant"],
    errors="coerce"
)

results_df = pd.DataFrame(all_results)

results_df = results_df.merge(
    labels[["query_movie", "recommended_movie", "relevant"]],
    on=["query_movie", "recommended_movie"],
    how="left"
)

results_df = results_df[
    [
        "query_movie",
        "model",
        "rank",
        "recommended_movie",
        "similarity",
        "relevant"
    ]
]

# 6. SAVE COMPARISON RESULTS
results_df.to_csv(
    PROJECT_DIR / "data" / "model_comparison_results.csv",
    index=False
)

print("\n" + "=" * 65)
print("MODEL COMPARISON COMPLETED")
print("=" * 65)

print("\nTotal Recommendations Generated:", len(results_df))

print(
    "Already Labelled:",
    results_df["relevant"].notna().sum()
)

print(
    "Still Need Labels:",
    results_df["relevant"].isna().sum()
)

print("\nResults saved to model_comparison_results.csv")

print("\nNext step: Review the new recommendations and label them.")