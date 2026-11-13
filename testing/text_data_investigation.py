from pathlib import Path

import pandas as pd
import json

# Load original dataset
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
DATA_FILE = DATA_DIR / "tmdb_5000_movies.csv"

movies = pd.read_csv(DATA_FILE)

# Movies to investigate
movie_titles = [
    "Avatar",
    "Pirates of the Caribbean: At World's End"
]

for title in movie_titles:

    movie = movies[movies["title"] == title].iloc[0]

    print("\n" + "=" * 70)
    print("MOVIE:", title)
    print("=" * 70)

    # Display original overview
    print("\nORIGINAL OVERVIEW:")
    print(repr(movie["overview"]))

    # Display original keywords
    print("\nORIGINAL KEYWORDS:")

    keywords = json.loads(movie["keywords"])

    for keyword in keywords:
        print(repr(keyword["name"]))