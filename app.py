from flask import Flask, render_template, request
from config import Config
from tmdb_client import fetch_multi_genre
from recommender import map_mood_to_genres, rank_shows

app = Flask(__name__)
app.config.from_object(Config)


@app.route("/", methods=["GET"])
def index():
    """
    Landing page. Just renders the search form.
    GET only — no data processing here.
    """
    return render_template("index.html")


@app.route("/recommend", methods=["POST"])
def recommend():
    """
    Core recommendation route.

    Request flow:
    1. Read user query from POST form data
    2. Map mood/genre query → API genre seeds
    3. Fetch live series from RapidAPI across all seeds
    4. Rank fetched series via TF-IDF cosine similarity
    5. Slice top N results
    6. Render results template with ranked shows

    Why POST and not GET?
    Query could be long + we don't want recommendation
    searches cached or bookmarked by browser.
    In a production system you'd reconsider this for
    shareability — but for v1, POST is clean.
    """
    user_query = request.form.get("query", "").strip()

    # Guard: empty query
    if not user_query:
        return render_template(
            "index.html",
            error="Please enter a mood or genre to search."
        )

    # Step 1: Mood → genre seeds
    genre_seeds = map_mood_to_genres(user_query)

    # Step 2: Fetch live data from RapidAPI
    shows = fetch_multi_genre(genre_seeds)

    # Guard: API returned nothing
    if not shows:
        return render_template(
            "results.html",
            query=user_query,
            shows=[],
            genre_seeds=genre_seeds,
            error="No results found. Try a different mood or genre."
        )

    # Step 3: ML ranking
    ranked_shows = rank_shows(user_query, shows)

    # Step 4: Slice top N
    top_shows = ranked_shows[:Config.TOP_N]

    return render_template(
        "results.html",
        query=user_query,
        shows=top_shows,
        genre_seeds=genre_seeds,
        error=None
    )


@app.route("/health", methods=["GET"])
def health():
    """
    Health check endpoint.
    Standard practice in any deployed Flask app.
    Render/Railway and other platforms ping this to
    confirm the app is alive before routing traffic.
    """
    return {"status": "ok"}, 200


if __name__ == "__main__":
    # This block only runs when you do: python app.py
    # In production, Gunicorn calls wsgi.py instead
    # debug=True enables auto-reload + error traceback in browser
    # NEVER set debug=True in production
    app.run(debug=True, port=5000)