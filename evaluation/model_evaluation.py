from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from scipy.sparse import hstack

# Locate project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

# 1. LOAD DATASETS
movies = pd.read_csv(DATA_DIR / "data_preparation.csv")
labels = pd.read_csv(DATA_DIR / "evaluation_labels.csv")

print("Datasets loaded successfully!")
print("Total Movies:", len(movies))

# 2. BUILD EXPERIMENTAL VERSION 2 MODEL
feature_weights = {
    "genres_text": 1,
    "keywords_text": 3,
    "cast_text": 1,
    "director_text": 1,
    "overview_text": 3
}

feature_matrices = []

for feature, weight in feature_weights.items():

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=10000,
        ngram_range=(1, 2)
    )

    matrix = vectorizer.fit_transform(
        movies[feature].fillna("")
    )

    # Apply feature weight
    weighted_matrix = matrix * (weight ** 0.5)

    feature_matrices.append(weighted_matrix)


# Combine all feature matrices
feature_matrix = hstack(feature_matrices)

# Calculate movie similarities
similarity_matrix = cosine_similarity(feature_matrix)

print("Experimental Model Built Successfully!")

# 3. EVALUATE RECOMMENDATIONS
precision_scores = []

print("\n" + "=" * 65)
print("MODEL EVALUATION RESULTS")
print("=" * 65)

for query_movie in labels["query_movie"].unique():

    # Find the selected movie
    movie_indices = movies.index[
        movies["title"].str.lower() == query_movie.lower()
    ].tolist()

    if not movie_indices:
        print("\nMovie not found:", query_movie)
        continue

    movie_index = movie_indices[0]

    # Get similarity scores
    scores = list(
        enumerate(similarity_matrix[movie_index])
    )

    # Sort by highest similarity
    scores = sorted(
        scores,
        key=lambda x: x[1],
        reverse=True
    )

    # Select top five recommendations
    recommendations = []

    for index, score in scores:

        if index == movie_index:
            continue

        recommended_title = movies.iloc[index]["title"]

        recommendations.append(recommended_title)

        if len(recommendations) == 5:
            break

    # Get relevance labels for this movie
    movie_labels = labels[
        labels["query_movie"] == query_movie
    ]

    relevance = []

    for recommended_title in recommendations:

        matching_label = movie_labels[
            movie_labels["recommended_movie"] == recommended_title
        ]

        if matching_label.empty:
            print(
                "\nWarning: Missing label for",
                query_movie,
                "->",
                recommended_title
            )
            relevance.append(0)
        else:
            relevance.append(
                int(matching_label["relevant"].iloc[0])
            )

    # Calculate Precision@5
    precision_at_5 = sum(relevance) / 5

    precision_scores.append(precision_at_5)

    print("\nMovie:", query_movie)
    print("Recommendations:", recommendations)
    print("Relevance Labels:", relevance)
    print("Precision@5:", round(precision_at_5, 2))

# 4. CALCULATE OVERALL PRECISION
if precision_scores:

    overall_precision = (
        sum(precision_scores) / len(precision_scores)
    )

    print("\n" + "=" * 65)
    print("OVERALL MODEL PERFORMANCE")
    print("=" * 65)

    print(
        "Average Precision@5:",
        round(overall_precision, 2)
    )

    print(
        "Average Precision Percentage:",
        round(overall_precision * 100, 2),
        "%"
    )

print("\nMODEL EVALUATION COMPLETED!")