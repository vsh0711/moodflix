import requests
from config import Config


def get_headers():
    return {
        "X-RapidAPI-Key": Config.RAPIDAPI_KEY,
        "X-RapidAPI-Host": Config.RAPIDAPI_HOST
    }


def fetch_series_by_genre(genre: str) -> list[dict]:
    url = f"{Config.BASE_URL}/shows/search/filters"

    params = {
        "country": Config.COUNTRY,
        "show_type": "series",          # fixed: was "type"
        "genre": genre,
        "order_by": "rating",
        "limit": Config.RESULTS_LIMIT
    }

    try:
        response = requests.get(url, headers=get_headers(), params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return parse_shows(data)

    except requests.exceptions.Timeout:
        print(f"[tmdb_client] Timeout fetching genre: {genre}")
        return []
    except requests.exceptions.HTTPError as e:
        print(f"[tmdb_client] HTTP error: {e}")
        return []
    except Exception as e:
        print(f"[tmdb_client] Unexpected error: {e}")
        return []


def parse_shows(data: dict) -> list[dict]:
    """
    Parses the updated API schema.

    streamingOptions structure (new):
    {
      "in": [
        {
          "service": {"id": "netflix", "name": "Netflix"},
          "link": "https://...",
          "type": "subscription"
        },
        ...
      ]
    }

    We extract service id as platform name and
    the direct watch link for each platform.
    """
    shows = []
    results = data.get("shows", [])

    for item in results:
        # New key: streamingOptions (was streamingInfo)
        streaming_options = item.get("streamingOptions", {})
        india_options = streaming_options.get("in", [])

        if not india_options:
            continue

        # Build platform → link mapping from list structure
        platforms = []
        platform_links = {}

        for option in india_options:
            service = option.get("service", {})
            service_id = service.get("id", "")      # "netflix", "prime" etc
            link = option.get("link", "#")

            if service_id and service_id not in platform_links:
                platforms.append(service_id)
                platform_links[service_id] = link

        if not platforms:
            continue

        shows.append({
            "title": item.get("title", "Unknown"),
            "overview": item.get("overview", ""),
            "genres": [g.get("name", "") for g in item.get("genres", [])],
            "platforms": platforms,
            "platform_links": platform_links,
            "rating": item.get("rating", 0),
            "year": item.get("firstAirYear", ""),
            "image_url": item.get("imageSet", {})
                             .get("verticalPoster", {})
                             .get("w240", "")
        })

    return shows


def fetch_multi_genre(genres: list[str]) -> list[dict]:
    """
    Fetches across multiple genre seeds and deduplicates by title.
    """
    seen_titles = set()
    all_shows = []

    for genre in genres:
        shows = fetch_series_by_genre(genre)
        for show in shows:
            if show["title"] not in seen_titles:
                seen_titles.add(show["title"])
                all_shows.append(show)

    return all_shows