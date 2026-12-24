"""Flask CLI management commands for CineMatch operations."""

import click

from cache.query_cache import invalidate_catalog_caches
from models import Movie
from security.session_service import UserSession
from seed_data import seed_movies
from services.analytics_service import run_recommendation_quality_audit
from services.export_service import export_movies_as_json


def register_cli_commands(app) -> None:
    """Attach operational CLI commands to the Flask application."""

    @app.cli.command("seed-catalog")
    def cli_seed_catalog():
        """Idempotently seed the local movie catalog and curated collections."""
        seed_movies()
        invalidate_catalog_caches()
        click.echo(f"Catalog ready: {Movie.query.count()} movies available.")

    @app.cli.command("quality-audit")
    @click.option("--users", default=10, help="Number of users to sample.")
    @click.option("--k", default=10, help="Recommendation list depth.")
    def cli_quality_audit(users: int, k: int):
        """Run offline recommendation coverage and diversity audit."""
        report = run_recommendation_quality_audit(sample_users_limit=users, k=k)
        click.echo(
            f"Evaluated {report['users_evaluated']} users | "
            f"Coverage={report['coverage']} | Diversity={report['avg_diversity']}"
        )

    @app.cli.command("export-catalog")
    @click.option("--output", default="catalog_export.json", help="Destination JSON file.")
    def cli_export_catalog(output: str):
        """Export the local movie catalog to a JSON file."""
        movies = Movie.query.order_by(Movie.id.asc()).all()
        payload = export_movies_as_json("CineMatch Catalog", movies)
        with open(output, "w", encoding="utf-8") as handle:
            handle.write(payload)
        click.echo(f"Exported {len(movies)} movies to {output}.")

    @app.cli.command("cleanup-sessions")
    def cli_cleanup_sessions():
        """Delete revoked user session rows from the database."""
        from database import db

        removed = UserSession.query.filter_by(is_revoked=True).delete()
        db.session.commit()
        click.echo(f"Removed {removed} revoked sessions.")
