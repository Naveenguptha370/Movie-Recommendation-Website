"""Favorites, Custom Movie Lists, and Watchlist Export API blueprint."""

from flask import Blueprint, Response, jsonify, request
from flask_login import current_user, login_required

from models import UserList
from services.error_service import NotFoundError, ValidationError
from services.watchlist_service import (
    add_movie_to_list,
    add_to_favorites,
    create_user_list,
    delete_user_list,
    export_watchlist_csv,
    list_favorites,
    remove_from_favorites,
    remove_movie_from_list,
)


watchlist_bp = Blueprint("watchlist_api", __name__, url_prefix="/api")


def _json_body() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be a JSON object.")
    return data


@watchlist_bp.get("/favorites")
@login_required
def api_list_favorites():
    return jsonify({"items": list_favorites(current_user.id)})


@watchlist_bp.post("/favorites")
@login_required
def api_add_favorite():
    data = _json_body()
    movie_id = data.get("movie_id")
    if not isinstance(movie_id, int):
        raise ValidationError("movie_id must be an integer.")
    fav = add_to_favorites(current_user.id, movie_id)
    return jsonify({"favorite": fav.to_dict()}), 201


@watchlist_bp.delete("/favorites/<int:movie_id>")
@login_required
def api_remove_favorite(movie_id: int):
    remove_from_favorites(current_user.id, movie_id)
    return jsonify({"message": "Removed from favorites."})


@watchlist_bp.get("/lists")
@login_required
def api_get_lists():
    lists = (
        UserList.query.filter_by(user_id=current_user.id)
        .order_by(UserList.updated_at.desc())
        .all()
    )
    return jsonify({"items": [entry.to_dict(include_items=False) for entry in lists]})


@watchlist_bp.post("/lists")
@login_required
def api_create_list():
    data = _json_body()
    created = create_user_list(
        current_user.id,
        name=data.get("name", ""),
        description=data.get("description", ""),
        is_public=bool(data.get("is_public", False)),
    )
    return jsonify({"list": created.to_dict()}), 201


@watchlist_bp.get("/lists/<int:list_id>")
@login_required
def api_get_list_detail(list_id: int):
    user_list = UserList.query.filter_by(id=list_id, user_id=current_user.id).first()
    if not user_list:
        raise NotFoundError("List not found.")
    data = user_list.to_dict(include_items=True)
    for item_dict, item_obj in zip(data["items"], user_list.items):
        if item_obj.movie:
            item_dict["movie"] = item_obj.movie.to_dict()
    return jsonify({"list": data})


@watchlist_bp.post("/lists/<int:list_id>/items")
@login_required
def api_add_list_item(list_id: int):
    data = _json_body()
    movie_id = data.get("movie_id")
    if not isinstance(movie_id, int):
        raise ValidationError("movie_id must be an integer.")
    item = add_movie_to_list(
        current_user.id, list_id, movie_id, note=data.get("note", "")
    )
    return jsonify({"item": item.to_dict()}), 201


@watchlist_bp.delete("/lists/<int:list_id>/items/<int:movie_id>")
@login_required
def api_remove_list_item(list_id: int, movie_id: int):
    remove_movie_from_list(current_user.id, list_id, movie_id)
    return jsonify({"message": "Removed from list."})


@watchlist_bp.delete("/lists/<int:list_id>")
@login_required
def api_delete_list(list_id: int):
    delete_user_list(current_user.id, list_id)
    return jsonify({"message": "List deleted."})


@watchlist_bp.get("/watchlist/export.csv")
@login_required
def api_export_watchlist_csv():
    csv_data = export_watchlist_csv(current_user.id)
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=cinematch_watchlist.csv"},
    )
