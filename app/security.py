from functools import wraps
from flask import abort
from flask_login import current_user
from .extensions import db
from .models import Product, Purchase, Sale, Invoice

def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator

def owned_query(model):
    query = db.select(model)
    if current_user.role != 'admin':
        query = query.where(model.owner_id == current_user.id)
    return query

def get_owned_or_404(model, object_id):
    obj = db.session.scalar(owned_query(model).where(model.id == object_id))
    if obj is None:
        abort(404)
    return obj
