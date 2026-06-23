# 🎬 MoodFlix — Mood-Based OTT Web Series Recommender

A full-stack ML web application that recommends web series based on the user's mood or genre input — pulling real-time data across Netflix, Prime Video, Hotstar, and other OTT platforms available in India.

**Live Demo → [moodflix-xo26.onrender.com](https://moodflix-xo26.onrender.com)**

---

## What It Does

User types a mood or genre — `dark psychological thriller`, `feel good comedy`, `mind bending sci fi` — and MoodFlix:

1. Maps the natural language input to genre seeds using a mood lexicon
2. Fetches live web series data from the Streaming Availability API (RapidAPI)
3. Ranks results using TF-IDF vectorization + cosine similarity against the user query
4. Returns top matches with OTT platform badges and direct watch links

No static dataset. Every search hits a live API and runs ML ranking at request time.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Web Framework | Flask 3.0 |
| WSGI Server | Gunicorn |
| Templating | Jinja2 |
| ML | Scikit-learn (TF-IDF + Cosine Similarity) |
| Data Source | Streaming Availability API via RapidAPI |
| Deployment | Render |

---

## ML Architecture

This is a **content-based filtering** system built on a retrieval → reranking pipeline:

```
User Query (natural language)

↓

Mood-to-Genre Mapping (lexicon lookup)

↓

Live API Fetch (multi-genre, deduplicated)

↓

Corpus Construction (title + overview + genres, genres weighted 2x)

↓

TF-IDF Vectorization (unigrams + bigrams, sublinear_tf)

↓

Cosine Similarity (query vector vs all show vectors)

↓

Top-N Ranked Results
```
### Key ML decisions

**Joint TF-IDF fitting** — The user query is appended to the show corpus before fitting the vectorizer. This ensures shared vocabulary and correct IDF weights. Fitting on corpus alone and transforming the query separately causes silent score collapse for rare terms.

**Sublinear TF scaling** — `sublinear_tf=True` replaces raw term frequency with `1 + log(tf)`, preventing verbose overviews from dominating rankings purely due to length.

**Bigram features** — `ngram_range=(1,2)` captures meaningful two-word phrases like `psychological thriller` or `dark comedy` as single features, improving semantic matching over unigrams alone.

**Genre double-weighting** — Genre tags are concatenated twice in the corpus document, boosting their TF score relative to overview noise without requiring a custom vectorizer.

**Multi-genre retrieval** — A single mood query maps to 2-3 genre seeds. Titles are fetched per seed and deduplicated before ranking, giving the ML layer a richer candidate pool.

---

## Project Structure
```
moodflix/

├── app.py              # Flask routes and request handling

├── recommender.py      # TF-IDF + cosine similarity ranking

├── tmdb_client.py      # RapidAPI wrapper and response parser

├── config.py           # Centralised configuration

├── wsgi.py             # WSGI entry point for Gunicorn

├── Procfile            # Render/Railway deployment config

├── requirements.txt

├── templates/

│   ├── base.html       # Jinja2 master layout

│   ├── index.html      # Landing page

│   └── results.html    # Recommendation results

└── static/

├── css/style.css

└── js/main.js
```
---

## System Design
```
Browser

↓  HTTP POST /recommend

Gunicorn (WSGI server, manages worker processes)

↓

Flask (route handler, orchestrates pipeline)

↓                        ↓

tmdb_client.py         recommender.py

(API fetch +           (mood mapping +

response parsing)      TF-IDF ranking)

↓                        ↓

Streaming Availability API (RapidAPI)

↓

Jinja2 renders results.html

↓

Browser displays ranked shows with platform badges
```
**Single Responsibility Principle** — each module has exactly one job. `tmdb_client.py` handles all API concerns. `recommender.py` handles all ML concerns. `app.py` only orchestrates. This makes each component independently testable and replaceable.

---

## WSGI Architecture Note

Flask's built-in development server is single-threaded and not production-safe. This app uses **Gunicorn** as the WSGI server — it spawns multiple worker processes, each running a full instance of the Flask app, enabling concurrent request handling.

```
nginx (Render's reverse proxy)

↓

Gunicorn (multi-worker WSGI server)

↓  ↓  ↓

w1  w2  w3   (independent Flask worker processes)

```
The `wsgi.py` file serves as the WSGI entry point — `gunicorn wsgi:app` tells Gunicorn to find the `app` object in `wsgi.py` and serve it.

---

## Local Setup

```bash
# Clone
git clone https://github.com/vsh0711/moodflix.git
cd moodflix

# Virtual environment
python3 -m venv venv
source venv/bin/activate

# Dependencies
pip install -r requirements.txt

# Environment variable
echo "RAPIDAPI_KEY=your_key_here" > .env

# Run
python app.py
# → http://127.0.0.1:5000
```

Get a free RapidAPI key from the [Streaming Availability API](https://rapidapi.com/movie-of-the-night-movie-of-the-night-default/api/streaming-availability).

---

## Example Queries

| Input | Genre Seeds | What You Get |
|---|---|---|
| `dark thriller` | thriller, crime, mystery | Breaking Bad, Mindhunter, Dark |
| `feel good comedy` | comedy, family | Ted Lasso, Schitt's Creek |
| `mind bending sci fi` | sci-fi, mystery, thriller | Black Mirror, Severance |
| `romantic drama` | romance, drama | Normal People, The Crown |
| `crime mystery` | crime, mystery | True Detective, Narcos |

---

## Portfolio Context

Built as part of a portfolio targeting **Data Science / ML Engineering** roles in BFSI and Fintech.

Demonstrates:
- End-to-end ML system design (retrieval → reranking pipeline)
- Production Flask deployment with WSGI
- Real-time API integration with robust error handling
- Separation of concerns across a multi-module Python codebase
- Content-based filtering with interpretable ML (TF-IDF weights are fully inspectable)

---

