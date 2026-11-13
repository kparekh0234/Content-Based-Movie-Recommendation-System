# 🎬 Content-Based Movie Recommendation System

A machine learning project that recommends movies based on content similarity using **Python, TF-IDF, Cosine Similarity, and Streamlit**.

An interactive web application that helps users discover similar movies through movie metadata.

## ✨ Features

- 🔍 Movie search with typo tolerance.
- 🎯 Content-based movie recommendations.
- 🎭 Similarity analysis using genres, keywords, cast, directors, and overviews.
- 🎬 Custom-designed movie cards.
- ⭐ Movie ratings, release years, genres, and descriptions.
- 🔄 Duplicate-title handling using unique movie IDs.
- 📊 Feature-weight experiments and model evaluation.

## 🛠️ Tech Stack

        Category       |         Technologies 

 Language              |            Python 
 Data Processing       |         Pandas, NumPy 
 Machine Learning      |      Scikit-learn, SciPy 
 NLP / Similarity      |   TF-IDF, Cosine Similarity 
 Search                |           RapidFuzz 
 Web Application       | Streamlit, Streamlit Searchbox 

## ⚙️ How It Works

1. **Data Preparation** – Extracts and cleans movie metadata.
2. **Feature Extraction** – Processes genres, keywords, cast, directors, and overviews.
3. **TF-IDF Vectorization** – Converts textual features into numerical representations.
4. **Feature Weighting** – Combines features using weighted sparse matrices.
5. **Similarity Calculation** – Uses cosine similarity to identify related movies.
6. **Recommendations** – Displays the most similar movies through Streamlit.

### Feature Weights

  Movie Feature   Weight 

    Genres        | 1 |
    Keywords      | 3 |
    Cast          | 1 |
    Director      | 1 |
    Overview      | 3 |

## 📊 Model Evaluation

Two feature-weight configurations were evaluated using Precision@5 on a manually labelled recommendation sample.

 Model                     Precision@5 

 Original Model             | 71.11% |
 Experimental Version 2     | 80.00% |

Improvement: 8.89 percentage points.

*Evaluation is preliminary and based on nine query movies.*

## 📁 Project Structure

Content-Based-Movie-Recommendation-System/
│
├── app.py
├── recommendation_model.py
├── data_preparation.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   └── Evaluation CSV files
│
├── evaluation/
│   ├── additional_evaluation.py
│   ├── compare_feature_weights.py
│   ├── compare_feature_weights_v3.py
│   ├── compare_model_performance.py
│   ├── compare_models.py
│   ├── model_evaluation.py
│   └── show_unlabeled_recommendations.py
│
├── testing/
│   ├── check_duplicate_titles.py
│   ├── check_evaluation_csv.py
│   ├── feature_availability_check.py
│   ├── feature_diagnostic.py
│   ├── inspect_prepared_keywords.py
│   ├── inspect_prepared_overview.py
│   ├── recommendation_quality_check.py
│   └── text_data_investigation.py
│
└── ui/
    ├── __init__.py
    ├── components.py
    └── styles.py

## 🚀 Installation & Usage

### 1. Clone the repository

git clone https://github.com/kparekh0234/Content-Based-Movie-Recommendation-System.git
cd Content-Based-Movie-Recommendation-System

### 2. Create and activate a virtual environment

py -m venv .venv
.\.venv\Scripts\Activate.ps1

### 3. Install dependencies

py -m pip install -r requirements.txt

### 4. Add the dataset

Obtain the *TMDB 5000 Movie Dataset* and place these files inside the `data/` directory:

- `tmdb_5000_movies.csv`
- `tmdb_5000_credits.csv`

The dataset contains 4,803 movie records.

### 5. Prepare the data

py data_preparation.py

### 6. Run the application

py -m streamlit run app.py

Open the local URL provided by Streamlit.

## ⚠️ Limitations

- Recommendation quality depends on movie metadata.
- Missing features can affect similarity scores.
- The model does not learn directly from user preferences or viewing behaviour.
- Evaluation is based on a small manually labelled sample.
- Custom decorative cards are used instead of official movie posters.

## 🔮 Future Improvements

- Collaborative Filtering
- Hybrid Recommendation System
- Larger evaluation dataset
- Improved recommendation ranking
- Additional model experiments

## 👨‍💻 Author
Kashish Parekh

Developed as a Machine Learning portfolio project.
