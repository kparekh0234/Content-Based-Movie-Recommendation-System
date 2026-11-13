
import hashlib
import html
import pandas as pd
import streamlit as st


def get_movie_row_by_id(movies, movie_id):
    rows = movies[movies["id"].astype(str) == str(movie_id)]
    return None if rows.empty else rows.iloc[0]


def get_text_value(row, columns, default="Not available"):
    for column in columns:
        if column in row.index:
            value = row[column]
            if pd.notna(value) and str(value).strip():
                return str(value).strip()
    return default


def get_movie_year(row):
    year = row.get("release_year", pd.NA)

    if pd.notna(year):
        try:
            return str(int(year))
        except (TypeError, ValueError):
            return str(year)

    release_date = row.get("release_date", "")

    if pd.notna(release_date) and str(release_date).strip():
        try:
            return str(pd.to_datetime(release_date).year)
        except (TypeError, ValueError):
            pass

    return "Year unavailable"


def format_rating(row):
    rating = row.get("vote_average", pd.NA)

    return (
        "Not available"
        if pd.isna(rating)
        else f"{float(rating):.1f}/10"
    )


def get_genres(row):
    return get_text_value(
        row,
        ["genres_text", "genres"],
        "Genre unavailable"
    )


def get_genre_tags(genre_text, max_tags=3):
    raw = str(genre_text).strip()

    if not raw or raw == "Genre unavailable":
        return ["Cinema"]

    for separator in ("|", ",", ";"):
        if separator in raw:
            return [
                part.strip()
                for part in raw.split(separator)
                if part.strip()
            ][:max_tags]

    words = raw.split()

    return [raw] if len(words) <= 4 else [" ".join(words[:2])]


def get_overview(row):
    return get_text_value(
        row,
        ["overview", "overview_text"],
        "No synopsis is available for this movie."
    )


def get_poster_palette(title, genre_text):

    genre = str(genre_text).lower()

    palettes = {
        "action": ("#172554", "#b91c1c"),
        "adventure": ("#064e3b", "#b45309"),
        "animation": ("#312e81", "#db2777"),
        "comedy": ("#78350f", "#ea580c"),
        "crime": ("#111827", "#7f1d1d"),
        "documentary": ("#164e63", "#475569"),
        "drama": ("#1e1b4b", "#9f1239"),
        "family": ("#155e75", "#0f766e"),
        "fantasy": ("#4c1d95", "#7e22ce"),
        "history": ("#713f12", "#9a3412"),
        "horror": ("#09090b", "#7f1d1d"),
        "music": ("#581c87", "#be185d"),
        "mystery": ("#1e293b", "#4338ca"),
        "romance": ("#881337", "#be123c"),
        "science fiction": ("#082f49", "#1d4ed8"),
        "thriller": ("#111827", "#374151"),
        "war": ("#292524", "#854d0e"),
        "western": ("#7c2d12", "#a16207"),
    }

    for name, pair in palettes.items():
        if name in genre:
            return pair

    digest = hashlib.md5(
        str(title).encode("utf-8")
    ).hexdigest()

    fallback = [
        ("#172554", "#6d28d9"),
        ("#134e4a", "#0e7490"),
        ("#581c87", "#9d174d"),
        ("#292524", "#9a3412"),
        ("#1e293b", "#0369a1"),
    ]

    return fallback[int(digest[:2], 16) % len(fallback)]


def render_movie_poster(
    title,
    year,
    genre_text,
    score=None,
    kicker="MOVIE RECOMMENDATION"
):

    safe_title = html.escape(str(title))
    safe_year = html.escape(str(year))

    tags = "".join(
        f'<span class="poster-tag">{html.escape(tag)}</span>'
        for tag in get_genre_tags(genre_text)
    )

    color_a, color_b = get_poster_palette(
        title,
        genre_text
    )

    score_html = (
        ""
        if score is None
        else (
            f'<div class="poster-score">'
            f'SIMILARITY MATCH · {float(score):.2f}%'
            f'</div>'
        )
    )

    st.html(f"""
    <div class="movie-poster"
         style="--poster-a:{color_a};--poster-b:{color_b};">

        <div class="poster-kicker">
            {html.escape(kicker)}
        </div>

        <div>
            <div class="poster-title">
                {safe_title}
            </div>

            <div class="poster-year">
                {safe_year}
            </div>

            <div class="poster-bottom">
                {tags}
            </div>

            {score_html}
        </div>

        <div class="poster-kicker">
            CONTENT-BASED CINEMA PICKS
        </div>

    </div>
    """)