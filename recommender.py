from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Mood → Genre seed mapping
# Engineering reason: Users don't type API genre names.
# They type feelings. This bridge maps natural language
# mood expressions to valid API genre parameters.
MOOD_GENRE_MAP = {
    "dark": ["thriller", "crime", "mystery"],
    "feel good": ["comedy", "family", "romance"],
    "romantic": ["romance", "drama"],
    "funny": ["comedy"],
    "scary": ["horror", "thriller"],
    "action": ["action", "adventure"],
    "mind bending": ["sci-fi", "mystery", "thriller"],
    "emotional": ["drama", "romance"],
    "fantasy": ["fantasy", "adventure"],
    "crime": ["crime", "thriller"],
    "historical": ["history", "drama"],
    "sci fi": ["sci-fi"],
    "mystery": ["mystery", "crime"],
    "animated": ["animation", "family"],
    "documentary": ["documentary"],
}


def map_mood_to_genres(user_query: str) -> list[str]:
    """
    Maps free-text user input to API genre seeds.

    Strategy: check if any known mood keyword appears
    anywhere in the user's query string. Collect all
    matching genre lists and deduplicate.

    Example:
        "dark psychological thriller" 
        → matches "dark" and "thriller"
        → ["thriller", "crime", "mystery"]
    """
    query_lower = user_query.lower()
    genres = []

    for mood_keyword, genre_list in MOOD_GENRE_MAP.items():
        if mood_keyword in query_lower:
            genres.extend(genre_list)

    # Deduplicate while preserving order
    seen = set()
    unique_genres = []
    for g in genres:
        if g not in seen:
            seen.add(g)
            unique_genres.append(g)

    # Fallback: if no mood matched, treat the raw
    # query as a genre name directly
    if not unique_genres:
        unique_genres = [user_query.lower().strip()]

    return unique_genres


def build_corpus(shows: list[dict]) -> list[str]:
    """
    Constructs a text document for each show by
    concatenating its title, overview, and genres.

    Why concatenate all fields?
    TF-IDF treats each show as a single document.
    Genre tags have high signal, overview has rich
    vocabulary, title anchors identity.
    Weighting by repetition: genres repeated twice
    to boost their TF score relative to overview noise.
    """
    corpus = []
    for show in shows:
        genre_text = " ".join(show.get("genres", []))
        doc = (
            f"{show['title']} "
            f"{show['overview']} "
            f"{genre_text} {genre_text}"  # genres weighted 2x
        )
        corpus.append(doc.lower().strip())
    return corpus


def rank_shows(user_query: str, shows: list[dict]) -> list[dict]:
    """
    Core ML function. Ranks fetched shows against
    the user's query using TF-IDF + cosine similarity.

    Pipeline:
    1. Build corpus from show metadata
    2. Append user query as the last document
    3. Fit TF-IDF on entire corpus (shows + query)
    4. Extract query vector (last row)
    5. Compute cosine similarity: query vs all shows
    6. Sort shows by descending similarity score
    7. Attach score to each show dict and return

    Why fit on corpus + query together?
    TF-IDF vocabulary and IDF weights must be computed
    on the same space. If you fit on corpus alone and
    transform the query separately, rare terms in the
    query get zero IDF weight → silent score collapse.
    Fitting jointly ensures shared vocabulary.
    """
    if not shows:
        return []

    corpus = build_corpus(shows)
    query_doc = user_query.lower().strip()

    # Combine: all show documents + query as last entry
    all_docs = corpus + [query_doc]

    # TF-IDF Vectorizer
    # ngram_range=(1,2): captures unigrams and bigrams
    # e.g. "psychological thriller" as one feature,
    # not just "psychological" and "thriller" separately
    # min_df=1: keep all terms (small corpus)
    # stop_words: removes "the", "a", "is" etc.
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        min_df=1,
        stop_words="english",
        sublinear_tf=True   # replaces tf with 1+log(tf)
                            # dampens effect of very frequent
                            # terms within one document
    )

    tfidf_matrix = vectorizer.fit_transform(all_docs)

    # Query vector is the last row
    query_vector = tfidf_matrix[-1]

    # Show vectors are all rows except the last
    show_vectors = tfidf_matrix[:-1]

    # Cosine similarity: query vs each show
    # Output shape: (1, num_shows)
    scores = cosine_similarity(query_vector, show_vectors).flatten()

    # Attach similarity score to each show
    for i, show in enumerate(shows):
        show["similarity_score"] = round(float(scores[i]), 4)

    # Sort by descending similarity score
    ranked = sorted(shows, key=lambda x: x["similarity_score"], reverse=True)

    return ranked