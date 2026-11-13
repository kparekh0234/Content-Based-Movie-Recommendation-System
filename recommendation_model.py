# UPDATED ACTIVE VERSION - VERSION 4
# WEIGHTED TF-IDF + DUPLICATE-TITLE SUPPORT + FUZZY SEARCH

# What changed in this version:
# 1. Keeps the evaluated Version 3 feature weights unchanged.
# 2. Identifies a movie by its TMDB ID, not title alone.
# 3. Provides title + release-year labels for the search interface.
# 4. Adds typo-tolerant search suggestions with RapidFuzz.
# 5. Keeps recommend_movies() backward-compatible with the old
#    title-based call while supporting an exact movie ID.
# 6. Makes fuzzy matching case- and punctuation-insensitive so live
#    suggestions work for lowercase and mixed-case user input.
#
# RapidFuzz is used when installed. A Python standard-library
# fallback is included so the recommendation model can still load.
# For best fuzzy-search quality, install RapidFuzz:
#     py -m pip install rapidfuzz

# STEP 1: IMPORT REQUIRED LIBRARIES

from pathlib import Path
import difflib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from scipy.sparse import hstack

try:
    from rapidfuzz import process, fuzz, utils
    RAPIDFUZZ_AVAILABLE = True
except ImportError:
    process = None
    fuzz = None
    utils = None
    RAPIDFUZZ_AVAILABLE = False


# STEP 2: LOAD THE PREPARED MOVIE DATASET

# Resolve the CSV path relative to this Python file so the model
# can be imported from Streamlit regardless of the terminal folder.
PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
DATA_FILE = DATA_DIR / "data_preparation.csv"

movies = pd.read_csv(DATA_FILE)

# Standardize the title column.
movies["title"] = movies["title"].fillna("").astype(str).str.strip()

# Ensure the TMDB identifier is available for exact movie selection.
if "id" not in movies.columns:
    raise ValueError(
        "The prepared dataset must contain the TMDB 'id' column."
    )

# Create a display year from release_date.
if "release_date" in movies.columns:
    release_dates = pd.to_datetime(
        movies["release_date"],
        errors="coerce"
    )
    movies["release_year"] = release_dates.dt.year.astype("Int64")
else:
    movies["release_year"] = pd.Series(
        [pd.NA] * len(movies),
        dtype="Int64"
    )

print("Movie dataset loaded successfully!")
print("Total movie records:", len(movies))


# STEP 3: DEFINE THE EVALUATED FEATURE WEIGHTS

# These are the same weights selected in Version 3.
# We are not changing recommendation logic as part of this update.

feature_weights = {
    "genres_text": 1,
    "keywords_text": 3,
    "cast_text": 1,
    "director_text": 1,
    "overview_text": 3
}


# STEP 4: CREATE SEPARATE TF-IDF MATRICES

feature_matrices = []

for feature, weight in feature_weights.items():

    if feature not in movies.columns:
        raise ValueError(
            f"Required feature column '{feature}' is missing."
        )

    feature_data = movies[feature].fillna("").astype(str)

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=10000,
        ngram_range=(1, 2)
    )

    current_matrix = vectorizer.fit_transform(feature_data)
    weighted_matrix = current_matrix * (weight ** 0.5)

    feature_matrices.append(weighted_matrix)

    print(
        f"{feature}: "
        f"Matrix Shape = {current_matrix.shape}, "
        f"Weight = {weight}"
    )


# STEP 5: COMBINE ALL FEATURE MATRICES

feature_matrix = hstack(feature_matrices).tocsr()

print("\nAll feature matrices combined successfully!")
print("Combined Feature Matrix Shape:", feature_matrix.shape)


# STEP 6: CREATE MOVIE DISPLAY LABELS

def get_movie_year(movie_row):
    """Return a readable release year, or 'Year unknown'."""
    year = movie_row.get("release_year", pd.NA)

    if pd.notna(year):
        return str(int(year))

    return "Year unknown"


def get_movie_label(movie_row):
    """Create a label that distinguishes movies with the same title."""
    return f"{movie_row['title']} ({get_movie_year(movie_row)})"


def get_movie_options():
    """
    Return every movie as a separate selectable option.

    Each option includes the TMDB ID, title, release year and display
    label. Unlike a unique-title list, this does not collapse movies
    that share the same title.
    """
    options = []

    for _, row in movies.iterrows():
        options.append({
            "id": str(row["id"]),
            "title": row["title"],
            "year": get_movie_year(row),
            "label": get_movie_label(row)
        })

    return options


def get_movie_titles():
    """
    Backward-compatible function returning unique movie titles.

    New search interfaces should use get_movie_options() instead,
    because it preserves separate movies that share a title.
    """
    return sorted(
        movies.loc[movies["title"] != "", "title"]
        .drop_duplicates()
        .tolist(),
        key=str.casefold
    )


# Pre-build searchable records once when the module is imported.
_movie_search_records = get_movie_options()
_search_labels = [item["label"] for item in _movie_search_records]


# STEP 7: ADD TYPO-TOLERANT MOVIE SEARCH

def search_movies(query, limit=10):
    """
    Find movie titles using partial text and spelling-tolerant matching.

    Parameters:
        query (str): Text typed by the user.
        limit (int): Maximum number of suggestions.

    Returns:
        list: Movie dictionaries containing id, title, year, label,
              and match_score.

    The function returns all likely suggestions, not recommendations.
    The selected movie is passed separately to recommend_movies().
    """
    if not isinstance(query, str):
        return []

    query = query.strip()

    if not query:
        return []

    if (
        not isinstance(limit, int)
        or isinstance(limit, bool)
        or limit < 1
    ):
        return []

    # First prioritize direct substring matches. This makes searches
    # such as "dark knight" return clear title matches immediately.
    query_folded = query.casefold()
    substring_matches = []

    for item in _movie_search_records:
        if query_folded in item["title"].casefold():
            result = item.copy()
            result["match_score"] = 100.0
            substring_matches.append(result)

    # Use RapidFuzz when available for fast typo-tolerant matching.
    if RAPIDFUZZ_AVAILABLE:
        fuzzy_matches = process.extract(
            query,
            _search_labels,
            scorer=fuzz.WRatio,
            processor=utils.default_process,  # Case/punctuation-insensitive matching.
            limit=max(limit * 3, 30),
            score_cutoff=35
        )

        label_to_records = {}
        for item in _movie_search_records:
            label_to_records.setdefault(item["label"], []).append(item)

        fuzzy_results = []

        for label, score, _ in fuzzy_matches:
            for item in label_to_records.get(label, []):
                result = item.copy()
                result["match_score"] = round(float(score), 2)
                fuzzy_results.append(result)

    else:
        # Standard-library fallback. RapidFuzz is recommended for
        # stronger matching and faster search across the full dataset.
        fuzzy_matches = difflib.get_close_matches(
            query,
            _search_labels,
            n=max(limit * 3, 30),
            cutoff=0.35
        )

        fuzzy_results = []

        for label in fuzzy_matches:
            matching_items = [
                item for item in _movie_search_records
                if item["label"] == label
            ]

            for item in matching_items:
                score = difflib.SequenceMatcher(
                    None,
                    query.casefold(),
                    label.casefold()
                ).ratio() * 100

                result = item.copy()
                result["match_score"] = round(score, 2)
                fuzzy_results.append(result)

    # Merge substring and fuzzy results without repeating the same
    # TMDB movie ID. Keep the best score for each movie.
    combined = {}

    for item in substring_matches + fuzzy_results:
        movie_id = item["id"]

        if (
            movie_id not in combined
            or item["match_score"] > combined[movie_id]["match_score"]
        ):
            combined[movie_id] = item

    results = list(combined.values())

    # Rank by match score, then title for stable ordering.
    results.sort(
        key=lambda item: (
            -item["match_score"],
            item["title"].casefold(),
            item["year"]
        )
    )

    return results[:limit]


# STEP 8: RECOMMEND MOVIES FOR A SPECIFIC MOVIE RECORD

def recommend_movies(
    movie_title,
    num_recommendations=5,
    movie_id=None
):
    """
    Recommend movies using weighted TF-IDF and cosine similarity.

    Parameters:
        movie_title (str): Movie title. Retained for compatibility.
        num_recommendations (int): Number of recommendations.
        movie_id (str or int, optional): Exact TMDB ID. Use this when
            the selected title may belong to more than one movie.

    Returns:
        list: Dictionaries containing title, similarity, id and year.

    If movie_id is supplied, the exact dataset record is selected.
    If no ID is supplied, the function falls back to title matching
    and selects the first matching record, as in the earlier version.
    """
    if not isinstance(movie_title, str) or not movie_title.strip():
        return []

    if (
        not isinstance(num_recommendations, int)
        or isinstance(num_recommendations, bool)
        or num_recommendations < 1
    ):
        return []

    # Prefer exact TMDB ID matching. This resolves duplicate titles.
    if movie_id is not None:
        movie_indices = movies.index[
            movies["id"].astype(str) == str(movie_id)
        ].tolist()

    else:
        # Backward compatibility for existing code that passes a title.
        movie_indices = movies.index[
            movies["title"].str.casefold()
            == movie_title.strip().casefold()
        ].tolist()

    if not movie_indices:
        print(
            f"\nMovie '{movie_title}' "
            "was not found in the dataset."
        )
        return []

    movie_index = movie_indices[0]

    # Calculate similarity for the selected movie only.
    scores = cosine_similarity(
        feature_matrix[movie_index],
        feature_matrix
    ).flatten()

    ranked_indices = scores.argsort()[::-1]

    recommendations = []

    for index in ranked_indices:

        # Exclude the selected record itself.
        if index == movie_index:
            continue

        recommended_row = movies.iloc[index]

        recommendations.append({
            "id": str(recommended_row["id"]),
            "title": recommended_row["title"],
            "year": get_movie_year(recommended_row),
            "label": get_movie_label(recommended_row),
            "similarity": float(round(scores[index] * 100, 2))
        })

        if len(recommendations) == num_recommendations:
            break

    return recommendations


# STEP 9: TEST THE UPDATED MODEL

if __name__ == "__main__":

    print("\n" + "=" * 55)
    print("TESTING RECOMMENDATIONS")
    print("=" * 55)

    test_movies = [
        "The Dark Knight",
        "Titanic",
        "Toy Story",
        "Finding Nemo",
        "Avatar"
    ]

    for title in test_movies:
        print(f"\nRecommendations for {title}:")

        results = recommend_movies(title, 5)

        for movie in results:
            print(movie)

    print("\n" + "=" * 55)
    print("TESTING FUZZY SEARCH")
    print("=" * 55)

    test_searches = [
        "Batmn",
        "Avatr",
        "Inseption",
        "Findng Nemo"
    ]

    for search_text in test_searches:
        print(f"\nSearch: {search_text}")

        for result in search_movies(search_text, 5):
            print(
                f"{result['label']} "
                f"(match: {result['match_score']}%)"
            )

    print("\n" + "=" * 55)
    print("TESTING DUPLICATE TITLE HANDLING")
    print("=" * 55)

    duplicate_rows = movies[
        movies["title"].str.casefold() == "out of the blue"
    ]

    for _, row in duplicate_rows.iterrows():
        print(
            f"Found: {get_movie_label(row)} "
            f"| TMDB ID: {row['id']}"
        )

        result = recommend_movies(
            row["title"],
            num_recommendations=3,
            movie_id=row["id"]
        )

        print("Recommendations:")
        for recommendation in result:
            print(recommendation)

    print("\nMODEL TESTING COMPLETED!")