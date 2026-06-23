Architecture:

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
------------------------------------------------------------------------
TMDB is geo-restricted sometimes in India. Here is the alternative:
 RapidAPI (Streaming Availability API)
Has real OTT data (Netflix, Prime, Hotstar) with Indian regional support.

https://rapidapi.com/movie-of-the-night-movie-of-the-night-default/api/streaming-availability
Free tier: 100 requests/day
Returns: title, genre, OTT platform, country-specific availability
------------------------------------------------------------------------
Tech Stack Decisions (Engineering POV)
LayerChoiceWhyWeb frameworkFlaskLightweight, WSGI-native, no ORM overhead neededWSGI serverGunicornProduction-grade; Flask's dev server is single-threadedTemplatingJinja2Ships with Flask; logic-in-template for dynamic renderingData sourceTMDB APIFree, real-time, has streaming provider metadataML layerTF-IDF + Cosine SimilarityMaps mood/genre text → closest matching titlesDeploymentGitHub → Render/RailwayFree tier, supports Gunicorn

![alt text](image-1.png)
--------------------------------------------------------------------------------
The ML Layer — Why It's Not Just a Search
A pure API wrapper is a web dev project. Here's what makes it ML:
User types: "dark psychological thriller"
Without ML: You'd keyword-search RapidAPI — brittle, misses synonyms.
With ML :
1. Fetches titles from RapidAPI based on genre seeds.
2. Builds a TF-IDF matrix on title overviews + genre tags.
3. Encodes the user's mood query as a TF-IDF vector.
4. Computes cosine similarity between query vector and all title vectors.
5. Returns top-N ranked matches.

This is a content-based filtering system — legitimate ML, explainable, and maps directly to my OR + XAI background (I can talk about the vector space model as an optimization problem).