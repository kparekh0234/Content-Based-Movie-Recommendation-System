"""
CSV inspection script for the Movie Recommendation System.

This script reads the first six lines of evaluation_labels.csv
as plain text to inspect its contents and formatting.
"""

# import pandas as pd

# Load evaluation labels
#labels = pd.read_csv("evaluation_labels.csv")

# Display actual column names
#print("CSV Columns:")
#print(labels.columns.tolist())

# Display first five rows
#print("\nFirst Five Rows:")
#print(labels.head())

# Display file shape
#print("\nDataset Shape:")
#print(labels.shape)
from pathlib import Path

# Locate the main project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Set the path to the evaluation labels CSV file
DATA_FILE = PROJECT_DIR / "data" /"evaluation_labels.csv"

# Read the original CSV file as plain text
with open(DATA_FILE, "r", encoding="utf-8-sig") as file:

    # Display the first six lines with line numbers
    for line_number, line in enumerate(file, start=1):
        print(line_number, repr(line))

        if line_number == 6:
            break