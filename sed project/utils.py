from functools import wraps
from flask import session, redirect, url_for, flash, g
from models import db, User

def login_required(f):
    """Decorator to require login on protected endpoints."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Retrieve current logged in user from session, cached in flask.g."""
    if 'user_id' not in session:
        return None
    if not hasattr(g, 'current_user'):
        g.current_user = db.session.get(User, session['user_id'])
    return g.current_user
