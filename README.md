Architecture:
```
User types "dark psychological thriller" #mood or genre
        ↓
Flask receives POST request
        ↓
recommender.py encodes query → TF-IDF vector
        ↓
tmdb_client.py  →  RapidAPI Streaming Availability
(fetches titles by genre, gets OTT platform info)
        ↓
Cosine similarity ranks fetched titles vs user query
        ↓
Jinja2 renders top-N results with platform badges
        ↓
User sees: Title | OTT Platform | Match Score | Link
```

------------------------------------------------------------------------
TMDB is geo-restricted sometimes in India. Here is the alternative:
 RapidAPI (Streaming Availability API)
Has real OTT data (Netflix, Prime, Hotstar) with Indian regional support.
```
https://rapidapi.com/movie-of-the-night-movie-of-the-night-default/api/streaming-availability
```
Free tier: 100 requests/day
Returns: title, genre, OTT platform, country-specific availability
------------------------------------------------------------------------
Tech Stack Decisions (Engineering POV)

<img width="722" height="279" alt="Screenshot 2026-06-23 at 09 17 52" src="https://github.com/user-attachments/assets/2011739b-3326-42ee-9e3f-29e5eac6c035" />

--------------------------------------------------------------------------------
## 🧠 The ML Layer — Why It's Not Just a Search

A pure API wrapper is a web development project.

What makes this an **ML-powered recommendation system** is the semantic matching layer built using **TF-IDF vectorization** and **Cosine Similarity**.

**Example Query:** `"dark psychological thriller"`

### Without ML
❌ Direct keyword search on the API

- Relies on exact keyword matches
- Misses synonyms and related concepts
- Returns less relevant recommendations

### With ML

1. Fetch titles and metadata from RapidAPI Streaming Availability API.
2. Extract title overviews, descriptions, and genre tags.
3. Build a TF-IDF feature matrix from the fetched content.
4. Encode the user's mood query into a TF-IDF vector.
5. Compute cosine similarity between the query vector and all title vectors.
6. Rank titles based on similarity scores.
7. Return the Top-N most relevant recommendations.

**Result:** The system understands semantic similarity rather than relying solely on keyword matching.

#### This is a content-based filtering system — legitimate ML, explainable, and maps directly to my OR + XAI background (I can talk about the vector space model as an optimization problem).
