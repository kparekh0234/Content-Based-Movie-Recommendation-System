from pathlib import Path

import pandas as pd

# Load model comparison results
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
RESULTS_FILE = DATA_DIR / "model_comparison_results.csv"

results = pd.read_csv(RESULTS_FILE)

# Select recommendations without relevance labels
unlabeled = results[results["relevant"].isna()]

print("=" * 65)
print("RECOMMENDATIONS THAT STILL NEED LABELS")
print("=" * 65)

for movie in unlabeled["query_movie"].unique():

    print(f"\nMOVIE: {movie}")

    movie_results = unlabeled[
        unlabeled["query_movie"] == movie
    ]

    for _, row in movie_results.iterrows():

        print(
            f"{row['model']} | "
            f"Rank {row['rank']} | "
            f"{row['recommended_movie']} | "
            f"Similarity: {row['similarity']}%"
        )

print("\nTotal Unlabeled Recommendations:", len(unlabeled))

# NEW VERSION: DETAILED UNLABELED RECOMMENDATIONS
# Added to investigate all missing evaluation labels.
# Previous version is preserved above.

print("\n" + "=" * 65)
print("DETAILED UNLABELED RECOMMENDATIONS")
print("=" * 65)

print("Total unlabeled rows:", len(unlabeled))

print("\nAll unlabeled records:")
print(unlabeled.to_string(index=False))