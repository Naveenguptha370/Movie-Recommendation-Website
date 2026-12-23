from datetime import date

import requests
from flask import current_app

from database import db
from models import Movie


class TMDBError(Exception):
    pass


TMDB_GENRES = {
    12: "Adventure",
    14: "Fantasy",
    16: "Animation",
    18: "Drama",
    27: "Horror",
    28: "Action",
    35: "Comedy",
    36: "History",
    37: "Western",
    53: "Thriller",
    80: "Crime",
    99: "Documentary",
    878: "Science Fiction",
    9648: "Mystery",
    10402: "Music",
    10749: "Romance",
    10751: "Family",
    10752: "War",
    10770: "TV Movie",
}


class MovieService:
    def __init__(self):
        self.api_key = current_app.config.get("TMDB_API_KEY", "")
        self.base_url = current_app.config["TMDB_BASE_URL"]
        self.image_base_url = current_app.config["TMDB_IMAGE_BASE_URL"]

    @property
    def configured(self):
        return bool(self.api_key)

    def fetch(self, path, params=None):
        if not self.configured:
            return None
        query = dict(params or {})
        query["api_key"] = self.api_key
        try:
            response = requests.get(
                f"{self.base_url}{path}", params=query, timeout=8
            )
            response.raise_for_status()
        except requests.RequestException as error:
            raise TMDBError("Movie provider is temporarily unavailable.") from error
        try:
            data = response.json()
        except ValueError as error:
            raise TMDBError("Movie provider returned an invalid response.") from error
        if not isinstance(data, dict):
            raise TMDBError("Movie provider returned an invalid response.")
        return data

    def sync_collection(self, category):
        paths = {
            "trending": "/trending/movie/week",
            "popular": "/movie/popular",
            "top-rated": "/movie/top_rated",
        }
        response = self.fetch(paths[category])
        if not response:
            return []
        movies = []
        for record in response.get("results", []):
            movie = self.upsert_from_tmdb(record)
            if movie:
                movies.append(movie)
        db.session.commit()
        return movies

    def search(self, query):
        response = self.fetch("/search/movie", {"query": query})
        if not response:
            return []
        movies = [
            movie
            for record in response.get("results", [])
            if (movie := self.upsert_from_tmdb(record)) is not None
        ]
        db.session.commit()
        return movies

    def sync_details(self, movie):
        if not self.configured or not movie.tmdb_id:
            return movie
        details = self.fetch(
            f"/movie/{movie.tmdb_id}", {"append_to_response": "credits,videos"}
        )
        if not details:
            return movie
        mapped = self.upsert_from_tmdb(details)
        credits = details.get("credits", {})
        crew = credits.get("crew", [])
        director = next(
            (person.get("name") for person in crew if person.get("job") == "Director"),
            movie.director,
        )
        movie.director = director or ""
        movie.cast_members = [
            person.get("name")
            for person in credits.get("cast", [])[:10]
            if person.get("name")
        ]
        videos = details.get("videos", {}).get("results", [])
        trailer = next(
            (
                video
                for video in videos
                if video.get("site") == "YouTube"
                and video.get("type") == "Trailer"
                and video.get("key")
            ),
            None,
        )
        movie.trailer_url = (
            f"https://www.youtube.com/watch?v={trailer['key']}" if trailer else ""
        )
        db.session.commit()
        return mapped or movie

    def upsert_from_tmdb(self, record):
        tmdb_id = record.get("id")
        title = (record.get("title") or record.get("name") or "").strip()
        if not tmdb_id or not title:
            return None
        movie = Movie.query.filter_by(tmdb_id=tmdb_id).first()
        if movie is None:
            movie = Movie(tmdb_id=tmdb_id, title=title)
            db.session.add(movie)
        movie.title = title
        movie.overview = record.get("overview") or ""
        movie.poster_url = self._image_url(record.get("poster_path"), "w500")
        movie.backdrop_url = self._image_url(record.get("backdrop_path"), "w1280")
        release_date = record.get("release_date")
        try:
            movie.release_date = date.fromisoformat(release_date) if release_date else None
        except ValueError:
            movie.release_date = None
        movie.rating = float(record.get("vote_average") or 0)
        movie.popularity = float(record.get("popularity") or 0)
        movie.genre = self._genres(record)
        runtime = record.get("runtime")
        if runtime:
            movie.runtime = int(runtime)
        return movie

    def _genres(self, record):
        names = record.get("genres")
        if names and isinstance(names[0], dict):
            return [genre["name"] for genre in names if genre.get("name")]
        return [
            TMDB_GENRES[genre_id]
            for genre_id in record.get("genre_ids", [])
            if genre_id in TMDB_GENRES
        ]

    def _image_url(self, path, size):
        if not path:
            return ""
        return f"{self.image_base_url}/{size}{path}"
