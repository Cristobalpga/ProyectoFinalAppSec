from datetime import datetime, timezone
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError
from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from flask_login import login_user, logout_user, current_user
from .extensions import db
from .models import User
from . import limiter

bp = Blueprint('auth', __name__)
ph = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=2)
DUMMY_PASSWORD_HASH = ph.hash('not-a-valid-account-password')

@bp.route('/login', methods=['GET', 'POST'])
@limiter.limit('5 per minute; 20 per hour')
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()[:40]
        password = request.form.get('password') or ''
        if len(password) > 128:
            flash('Usuario o contraseña incorrectos.', 'danger')
            return render_template('login.html')
        user = db.session.scalar(db.select(User).where(User.username == username, User.active.is_(True)))
        valid = False
        if user:
            try:
                valid = ph.verify(user.password_hash, password)
            except (VerifyMismatchError, VerificationError):
                valid = False
        else:
            # Coste de hash para reducir diferencias temporales entre usuario existente e inexistente.
            try:
                ph.verify(DUMMY_PASSWORD_HASH, password)
            except Exception:
                pass
        if valid:
            if ph.check_needs_rehash(user.password_hash):
                user.password_hash = ph.hash(password)
                db.session.commit()
            session.clear()  # Elimina estado previo de la sesión.
            login_user(user, remember=False, fresh=True)
            current_app.session_interface.regenerate(session)  # Rota el identificador server-side tras autenticar.
            session.permanent = True
            session['last_activity'] = datetime.now(timezone.utc).isoformat()
            return redirect(url_for('main.dashboard'))
        flash('Usuario o contraseña incorrectos.', 'danger')
    return render_template('login.html')

@bp.post('/logout')
def logout():
    logout_user()
    session.clear()  # Invalida la sesión del lado servidor.
    flash('Sesión cerrada.', 'success')
    return redirect(url_for('auth.login'))
