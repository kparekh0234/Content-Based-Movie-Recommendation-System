import pandas as pd
from pathlib import Path

# Locate the main project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# 1. LOAD COMPARISON RESULTS
RESULTS_FILE = PROJECT_DIR / "data" /"model_comparison_results.csv"
results = pd.read_csv(RESULTS_FILE)

print("Comparison dataset loaded successfully!")

# Check for missing relevance labels
missing_labels = results["relevant"].isna().sum()

print("Total Recommendations:", len(results))
print("Missing Labels:", missing_labels)

if missing_labels > 0:
    raise ValueError("Some recommendations still need labels!")

# 2. CALCULATE PRECISION@5 FOR EACH MOVIE
evaluation_results = []

for (model, movie), group in results.groupby(
    ["model", "query_movie"]
):

    precision = group["relevant"].sum() / 5

    evaluation_results.append({
        "model": model,
        "movie": movie,
        "relevant_recommendations": int(group["relevant"].sum()),
        "total_recommendations": len(group),
        "precision_at_5": round(precision, 2)
    })

evaluation_df = pd.DataFrame(evaluation_results)

# 3. DISPLAY INDIVIDUAL MOVIE RESULTS
print("\n" + "=" * 65)
print("INDIVIDUAL MODEL PERFORMANCE")
print("=" * 65)

print(evaluation_df.to_string(index=False))

# 4. CALCULATE OVERALL MODEL PERFORMANCE
summary = evaluation_df.groupby("model").agg(
    total_relevant=("relevant_recommendations", "sum"),
    total_recommendations=("total_recommendations", "sum"),
    average_precision=("precision_at_5", "mean")
).reset_index()

summary["precision_percentage"] = (
    summary["average_precision"] * 100
).round(2)

# 5. DISPLAY FINAL COMPARISON
print("\n" + "=" * 65)
print("FINAL MODEL COMPARISON")
print("=" * 65)

print(summary.to_string(index=False))

# 6. IDENTIFY BETTER MODEL
if len(summary) == 2:

    original = summary[
        summary["model"] == "Original"
    ]["average_precision"].iloc[0]

    experimental = summary[
        summary["model"] == "Experimental_V2"
    ]["average_precision"].iloc[0]

    print("\n" + "=" * 65)

    if experimental > original:
        print("EXPERIMENTAL VERSION 2 PERFORMS BETTER!")

    elif original > experimental:
        print("ORIGINAL MODEL PERFORMS BETTER!")

    else:
        print("BOTH MODELS HAVE EQUAL PERFORMANCE!")

    print("=" * 65)

# 7. SAVE RESULTS
evaluation_df.to_csv(
    PROJECT_DIR / "data" /"individual_model_performance.csv",
    index=False
)

summary.to_csv(
    PROJECT_DIR / "data" /"model_performance_summary.csv",
    index=False
)

print("\nPerformance reports saved successfully!")
print("MODEL COMPARISON FINISHED!")