[% if api %]
from flask import Blueprint, jsonify, request
[% if "sqlalchemy" in ext %]
from core.extensions import db

from .models import [[ class_name ]]
[% endif %]

bp = Blueprint("[[ app_name ]]", __name__, url_prefix="/api/[[ app_name ]]")
[% if "sqlalchemy" in ext %]


def _serialize(obj):
    return {"id": obj.id, "name": obj.name}


@bp.get("/")
def list_items():
    items = db.session.scalars(db.select([[ class_name ]]).order_by([[ class_name ]].id)).all()
    return jsonify([_serialize(i) for i in items])


@bp.post("/")
def create_item():
    payload = request.get_json(silent=True) or {}
    name = (payload.get("name") or "").strip()
    if not name:
        return jsonify(error="Bad Request", message="'name' is required"), 400
    obj = [[ class_name ]](name=name)
    db.session.add(obj)
    db.session.commit()
    return jsonify(_serialize(obj)), 201


@bp.get("/<int:item_id>")
def get_item(item_id):
    return jsonify(_serialize(db.get_or_404([[ class_name ]], item_id)))


@bp.delete("/<int:item_id>")
def delete_item(item_id):
    db.session.delete(db.get_or_404([[ class_name ]], item_id))
    db.session.commit()
    return "", 204
[% else %]


@bp.get("/")
def list_items():
    return jsonify([])
[% endif %]
[% else %]
from flask import Blueprint, render_template

bp = Blueprint("[[ app_name ]]", __name__, url_prefix="/[[ app_name ]]", template_folder="templates")


@bp.get("/")
def index():
    return render_template("[[ app_name ]]/index.html")
[% endif %]
