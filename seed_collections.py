"""Curated editorial collections and demo community ratings/reviews seeder."""

from database import db
from models import Movie
from models.collections import Collection, CollectionMovie


DEFAULT_COLLECTIONS = [
    {
        "slug": "mind-bending-sci-fi",
        "title": "Mind-Bending Sci-Fi",
        "description": "High-concept science fiction exploring time, memory, consciousness, and cosmic scale.",
        "accent_color": "#38bdf8",
        "is_featured": True,
        "titles": [
            "Inception",
            "Interstellar",
            "Arrival",
            "Blade Runner 2049",
            "Ex Machina",
            "The Matrix",
            "Everything Everywhere All at Once",
            "Eternal Sunshine of the Spotless Mind",
        ],
    },
    {
        "slug": "masterclass-thrillers",
        "title": "Masterclass Thrillers",
        "description": "Razor-sharp suspense, investigative mysteries, and neo-noir classics.",
        "accent_color": "#e50914",
        "is_featured": True,
        "titles": [
            "Parasite",
            "Se7en",
            "Prisoners",
            "The Silence of the Lambs",
            "Gone Girl",
            "Shutter Island",
            "No Country for Old Men",
            "Knives Out",
        ],
    },
    {
        "slug": "animation-without-limits",
        "title": "Animation Without Limits",
        "description": "Acclaimed animated storytelling from Pixar, Studio Ghibli, and Sony Animation.",
        "accent_color": "#f59e0b",
        "is_featured": True,
        "titles": [
            "Spider-Man: Into the Spider-Verse",
            "WALL-E",
            "Coco",
            "Up",
            "Inside Out",
            "Your Name.",
            "Princess Mononoke",
            "Howl's Moving Castle",
        ],
    },
    {
        "slug": "world-cinema-essentials",
        "title": "World Cinema Essentials",
        "description": "Unforgettable international films from Korea, France, Japan, Brazil, India, and Germany.",
        "accent_color": "#10b981",
        "is_featured": True,
        "titles": [
            "Parasite",
            "Oldboy",
            "Memories of Murder",
            "City of God",
            "Portrait of a Lady on Fire",
            "Amelie",
            "The Lives of Others",
            "RRR",
            "3 Idiots",
        ],
    },
    {
        "slug": "adrenaline-and-spectacle",
        "title": "Adrenaline & Spectacle",
        "description": "Relentless action, practical stunts, and grand theatrical adventures.",
        "accent_color": "#f97316",
        "is_featured": False,
        "titles": [
            "Mad Max: Fury Road",
            "The Dark Knight",
            "Top Gun: Maverick",
            "Gladiator",
            "John Wick",
            "Mission: Impossible - Fallout",
            "Dune",
            "The Lord of the Rings: The Fellowship of the Ring",
        ],
    },
    {
        "slug": "acclaimed-documentaries",
        "title": "Acclaimed Documentaries",
        "description": "Compelling non-fiction cinema capturing human achievement, history, and craft.",
        "accent_color": "#a855f7",
        "is_featured": False,
        "titles": [
            "Free Solo",
            "Apollo 11",
            "Jiro Dreams of Sushi",
            "Won't You Be My Neighbor?",
            "13th",
            "The Act of Killing",
        ],
    },
]


def seed_collections() -> int:
    """Populate curated editorial collections idempotently."""
    created_count = 0
    movies_by_title = {movie.title: movie for movie in Movie.query.all()}
    for spec in DEFAULT_COLLECTIONS:
        collection = Collection.query.filter_by(slug=spec["slug"]).first()
        if collection is None:
            collection = Collection(
                slug=spec["slug"],
                title=spec["title"],
                description=spec["description"],
                accent_color=spec["accent_color"],
                is_featured=spec["is_featured"],
            )
            db.session.add(collection)
            db.session.flush()
            created_count += 1

        existing_movie_ids = {entry.movie_id for entry in collection.movies}
        for idx, title in enumerate(spec["titles"], start=1):
            movie = movies_by_title.get(title)
            if movie and movie.id not in existing_movie_ids:
                db.session.add(
                    CollectionMovie(
                        collection_id=collection.id,
                        movie_id=movie.id,
                        display_order=idx,
                    )
                )
                existing_movie_ids.add(movie.id)
    db.session.commit()
    return created_count
