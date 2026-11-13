# CONTENT-BASED MOVIE RECOMMENDATION SYSTEM
# MODULAR STREAMLIT APPLICATION

import streamlit as st
from streamlit_searchbox import st_searchbox

from recommendation_model import movies, recommend_movies, search_movies

from ui.styles import apply_theme, get_appearance_settings

from ui.components import (
    format_rating,
    get_genres,
    get_movie_row_by_id,
    get_movie_year,
    get_overview,
    render_movie_poster,
)

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Content-Based Movie Recommendation System",
    page_icon="🎬",
    layout="wide",
)

# APPEARANCE SETTINGS
# UI ONLY — DOES NOT CHANGE THE RECOMMENDATION ALGORITHM
display_mode, palette_name, selected_palette = get_appearance_settings()

apply_theme(display_mode, selected_palette)

# MOVIE SEARCH SUGGESTIONS
def search_movie_suggestions(searchterm):
    """
    Reuse the existing model search function.
    Only format its results for display.
    """

    query = str(searchterm).strip()

    if len(query) < 2:
        return []

    results = search_movies(query, limit=10)

    results = [
        item for item in results
        if item.get("match_score", 0) >= 65
    ]

    return [
        (
            f"{item['label']}  ·  Match {item['match_score']:.0f}%",
            item
        )
        for item in results
    ]

# SIDEBAR INFORMATION
st.sidebar.divider()

st.sidebar.title("🎬 About This App")

st.sidebar.write(
    "Discover movies similar to the ones you enjoy using "
    "content-based recommendations."
)

st.sidebar.subheader("🧠 How It Works")

st.sidebar.markdown(
    """
    1. Search using live suggestions.
    2. Typo-tolerant matching helps with misspelled titles.
    3. Select the exact movie, including its release year.
    4. TF-IDF and cosine similarity find similar movies.
    """
)

st.sidebar.divider()

st.sidebar.metric(
    "Movie records",
    f"{len(movies):,}"
)

st.sidebar.metric(
    "Unique movie titles",
    f"{movies['title'].nunique():,}"
)

st.sidebar.caption("Dataset: TMDB 5000 Movies Dataset")

st.sidebar.caption(
    "Decorative cards are generated locally, not official posters."
)

st.sidebar.caption(
    f"Active style: {display_mode} · {palette_name}"
)

# MAIN PAGE
st.title("🎬 Content-Based Movie Recommendation System")

st.markdown(
    "Find your next movie to watch. Search by title, choose the correct "
    "release year, and explore recommendations based on movie content."
)

st.divider()

# MOVIE SEARCH
st.subheader("🔍 Find a Movie")

# Existing autocomplete functionality is preserved.
selected_movie = st_searchbox(
    search_movie_suggestions,
    placeholder="Start typing a movie title...",
    label="Search for a movie",
    key="movie_autocomplete",
    debounce=200,
    clear_on_submit=False,
    edit_after_submit="option",
    default=None,
)

# SELECTED MOVIE DETAILS
if isinstance(selected_movie, dict):

    selected_row = get_movie_row_by_id(
        movies,
        selected_movie["id"]
    )

    if selected_row is not None:

        st.markdown("### Selected movie")

        detail_col, poster_col = st.columns([1.35, 1])

        with detail_col:

            st.subheader(selected_movie["label"])

            st.write(get_overview(selected_row))

            info1, info2 = st.columns(2)

            with info1:

                st.metric(
                    "TMDB rating",
                    format_rating(selected_row)
                )

            with info2:

                st.metric(
                    "Release year",
                    get_movie_year(selected_row)
                )

            st.caption(
                f"Genres: {get_genres(selected_row)}"
            )

            st.caption(
                f"TMDB ID: {selected_movie['id']}"
            )

        with poster_col:

            render_movie_poster(
                selected_movie["title"],
                get_movie_year(selected_row),
                get_genres(selected_row),
                kicker="YOUR SELECTED MOVIE",
            )

else:

    st.caption(
        "Suggestions appear as you type. Search supports partial titles "
        "and common spelling mistakes."
    )

# RECOMMENDATION SETTINGS
st.divider()

num_recommendations = st.slider(
    "Number of recommendations",
    min_value=1,
    max_value=10,
    value=5
)


recommend_button = st.button(
    "✨ Recommend Movies",
    type="primary",
    use_container_width=True,
    disabled=not isinstance(selected_movie, dict),
)

# MOVIE RECOMMENDATION ENGINE
# EXISTING MODEL FUNCTION AND ARGUMENTS PRESERVED
if recommend_button and isinstance(selected_movie, dict):

    recommendations = recommend_movies(
        selected_movie["title"],
        num_recommendations=num_recommendations,
        movie_id=selected_movie["id"],
    )

    if recommendations:

        st.subheader("🍿 Recommended Movies")

        st.write(
            f"Because you selected **{selected_movie['label']}**, "
            "you might also enjoy these movies:"
        )

        # Display recommendations in two columns.

        for start_index in range(0, len(recommendations), 2):

            columns = st.columns(2)

            for offset, column in enumerate(columns):

                item_index = start_index + offset

                if item_index >= len(recommendations):
                    continue

                recommendation = recommendations[item_index]

                recommended_row = get_movie_row_by_id(
                    movies,
                    recommendation["id"]
                )

                if recommended_row is None:
                    continue

                with column:

                    with st.container(border=True):

                        st.markdown(
                            f"#### #{item_index + 1}"
                        )

                        render_movie_poster(
                            recommendation["title"],
                            recommendation.get(
                                "year",
                                get_movie_year(recommended_row)
                            ),
                            get_genres(recommended_row),
                            score=recommendation["similarity"],
                            kicker="RECOMMENDED FOR YOU",
                        )

                        metric1, metric2 = st.columns(2)

                        with metric1:

                            st.metric(
                                "TMDB rating",
                                format_rating(recommended_row)
                            )

                        with metric2:

                            st.metric(
                                "Release year",
                                get_movie_year(recommended_row)
                            )

                        with st.expander("📖 Read movie synopsis"):

                            st.write(
                                get_overview(recommended_row)
                            )

                            st.caption(
                                f"Genres: {get_genres(recommended_row)}"
                            )

        st.caption(
            "Similarity scores measure content similarity; they are not "
            "probabilities that you will enjoy a movie."
        )

    else:

        st.info(
            "No recommendations were found for this movie. "
            "Try another title."
        )

# FOOTER
st.divider()

st.caption(
    "Built with Python, Streamlit, streamlit-searchbox, RapidFuzz, "
    "TF-IDF and cosine similarity. Movie data: TMDB 5000 Movies Dataset."
)

st.caption(
    "Custom decorative artwork is generated from movie metadata. "
    "No official movie poster images are included."
)
