import pandas as pd
from pathlib import Path

# Locate the main project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Load the prepared dataset
DATA_FILE = PROJECT_DIR / "data" /"data_preparation.csv"
movies = pd.read_csv(DATA_FILE)

# Check Avatar's prepared overview
movie = movies[movies["title"] == "Avatar"]

print("Avatar's Prepared Overview:")
print(repr(movie["overview_text"].iloc[0]))