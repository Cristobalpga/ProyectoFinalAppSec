import os
from datetime import timedelta
from pathlib import Path
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_login import LoginManager
from flask_session import Session
from flask_wtf.csrf import CSRFError, CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from .extensions import db
from .models import User

login_manager = LoginManager()
csrf = CSRFProtect()
session_ext = Session()
limiter = Limiter(key_func=get_remote_address, default_limits=[])

@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        return None

def create_app(test_config=None):
    load_dotenv()
    app = Flask(__name__, instance_relative_config=True)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    app.config.update(
        SECRET_KEY=os.getenv('SECRET_KEY'),
        SESSION_SECRET=os.getenv('SESSION_SECRET'),
        WTF_CSRF_SECRET_KEY=os.getenv('SESSION_SECRET'),
        SQLALCHEMY_DATABASE_URI=os.getenv('DATABASE_URL', 'sqlite:///comercial.db'),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SESSION_TYPE=os.getenv('SESSION_TYPE', 'filesystem'),
        SESSION_FILE_DIR=os.path.join(app.instance_path, 'sessions'),
        SESSION_PERMANENT=True,
        PERMANENT_SESSION_LIFETIME=timedelta(seconds=int(os.getenv('PERMANENT_SESSION_LIFETIME', '1800'))),
        SESSION_USE_SIGNER=True,
        SESSION_COOKIE_NAME='gc_session',
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SECURE=os.getenv('SESSION_COOKIE_SECURE', 'false').lower() == 'true',
        SESSION_COOKIE_SAMESITE='Lax',
        WTF_CSRF_TIME_LIMIT=3600,
        MAX_CONTENT_LENGTH=1024 * 1024,
        RATELIMIT_STORAGE_URI=os.getenv('RATELIMIT_STORAGE_URI', 'memory://'),
        JSON_SORT_KEYS=False,
    )
    if test_config:
        app.config.update(test_config)
    if not app.config.get('SECRET_KEY') or not app.config.get('SESSION_SECRET'):
        if not app.testing:
            raise RuntimeError('SECRET_KEY y SESSION_SECRET deben configurarse mediante variables de entorno.')
        app.config['SECRET_KEY'] = app.config.get('SECRET_KEY') or 'test-only-secret-key-not-for-production'
        app.config['SESSION_SECRET'] = app.config.get('SESSION_SECRET') or 'test-only-session-secret'
    if app.config.get('SESSION_TYPE') == 'redis' and not app.config.get('SESSION_REDIS'):
        try:
            import redis
            app.config['SESSION_REDIS'] = redis.from_url(os.getenv('SESSION_REDIS_URL', 'redis://localhost:6379/2'))
        except Exception as exc:
            raise RuntimeError('No se pudo configurar Redis para sesiones.') from exc
    db.init_app(app)
    session_ext.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Debe iniciar sesión para continuar.'
    login_manager.login_message_category = 'warning'
    csrf.init_app(app)
    limiter.init_app(app)

    from .auth import bp as auth_bp
    from .routes import bp as main_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)

    @app.before_request
    def enforce_idle_timeout():
        if request.endpoint and request.endpoint not in {'static', 'healthz'} and request.path != '/login':
            from flask import session
            if session.get('last_activity'):
                from datetime import datetime, timezone
                try:
                    last = datetime.fromisoformat(session['last_activity'])
                    if (datetime.now(timezone.utc) - last).total_seconds() > app.config['PERMANENT_SESSION_LIFETIME'].total_seconds():
                        session.clear()
                        from flask import redirect, url_for, flash
                        flash('La sesión expiró. Inicie sesión nuevamente.', 'warning')
                        return redirect(url_for('auth.login'))
                except (ValueError, TypeError):
                    session.clear()
            if session.get('_user_id'):
                from datetime import datetime, timezone
                session['last_activity'] = datetime.now(timezone.utc).isoformat()
                session.permanent = True

    @app.after_request
    def security_headers(response):
        response.headers.setdefault('X-Content-Type-Options', 'nosniff')
        response.headers.setdefault('X-Frame-Options', 'DENY')
        response.headers.setdefault('Referrer-Policy', 'no-referrer')
        response.headers.setdefault('Permissions-Policy', 'camera=(), microphone=(), geolocation=()')
        response.headers.setdefault('Content-Security-Policy', "default-src 'self'; style-src 'self'; img-src 'self' data:; form-action 'self'; frame-ancestors 'none'; base-uri 'self'; object-src 'none'")
        response.headers.setdefault('Cache-Control', 'no-store')
        if request.is_secure:
            response.headers.setdefault('Strict-Transport-Security', 'max-age=31536000; includeSubDomains')
        return response

    @app.errorhandler(CSRFError)
    def csrf_error(error):
        return render_template('error.html', message='La solicitud expiró o no es válida. Recargue la página e inténtelo nuevamente.'), 400

    @app.errorhandler(404)
    def not_found(error):
        return render_template('error.html', message='El recurso solicitado no está disponible.'), 404

    @app.errorhandler(403)
    def forbidden(error):
        return render_template('error.html', message='No tiene permisos para realizar esta operación.'), 403

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        app.logger.exception('Error interno no controlado')
        return render_template('error.html', message='Ocurrió un error interno. Intente más tarde.'), 500

    @app.get('/healthz')
    def healthz():
        return jsonify(status='ok'), 200

    return app
