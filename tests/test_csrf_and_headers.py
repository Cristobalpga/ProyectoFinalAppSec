def test_security_headers(client):
    response = client.get('/login')
    assert response.headers['X-Content-Type-Options'] == 'nosniff'
    assert response.headers['X-Frame-Options'] == 'DENY'
    assert 'Content-Security-Policy' in response.headers

def test_csrf_rejects_post_when_enabled(tmp_path):
    from app import create_app
    app = create_app({'TESTING':True,'WTF_CSRF_ENABLED':True,'SECRET_KEY':'test-secret','SESSION_SECRET':'test-session','SQLALCHEMY_DATABASE_URI':f"sqlite:///{tmp_path/'csrf.db'}",'SESSION_TYPE':'filesystem','SESSION_FILE_DIR':str(tmp_path/'sess'),'RATELIMIT_ENABLED':False})
    client = app.test_client()
    response = client.post('/login', data={'username':'x','password':'y'})
    assert response.status_code == 400

def test_login_rate_limit_decorator_is_present():
    from app.auth import login
    assert hasattr(login, '__wrapped__')

def test_session_cookie_flags_on_https(app):
    from app import create_app
    from app.extensions import db
    from app.models import User
    from app.auth import ph
    from pathlib import Path
    import tempfile
    with tempfile.TemporaryDirectory() as directory:
        secure_app = create_app({'TESTING':True,'WTF_CSRF_ENABLED':False,'SECRET_KEY':'secure-test-key','SESSION_SECRET':'secure-csrf-key','SQLALCHEMY_DATABASE_URI':f"sqlite:///{Path(directory)/'secure.db'}",'SESSION_TYPE':'filesystem','SESSION_FILE_DIR':str(Path(directory)/'sessions'),'SESSION_COOKIE_SECURE':True,'RATELIMIT_ENABLED':False})
        with secure_app.app_context():
            db.create_all()
            db.session.add(User(username='secure-user',password_hash=ph.hash('SecurePassword!234'),role='operator'))
            db.session.commit()
        response = secure_app.test_client().post('/login',data={'username':'secure-user','password':'SecurePassword!234'})
        cookie = response.headers.get('Set-Cookie','')
        assert 'HttpOnly' in cookie and 'Secure' in cookie and 'SameSite=Lax' in cookie
        with secure_app.app_context(): db.drop_all()


def test_login_rate_limit_enforced(monkeypatch, tmp_path):
    import app.auth as auth_module
    class CheapPasswordVerifier:
        def hash(self, value): return 'dummy-hash'
        def verify(self, hashed, value): raise Exception('mismatch')
        def check_needs_rehash(self, hashed): return False
    monkeypatch.setattr(auth_module, 'ph', CheapPasswordVerifier())
    from app import create_app
    app = create_app({'TESTING':True,'WTF_CSRF_ENABLED':False,'SECRET_KEY':'limit-test-key','SESSION_SECRET':'limit-csrf-key','SQLALCHEMY_DATABASE_URI':f"sqlite:///{tmp_path/'limit.db'}",'SESSION_TYPE':'filesystem','SESSION_FILE_DIR':str(tmp_path/'sessions'),'RATELIMIT_ENABLED':True,'RATELIMIT_STORAGE_URI':'memory://','RATELIMIT_HEADERS_ENABLED':True})
    client = app.test_client()
    statuses = [client.post('/login',data={'username':'nobody','password':'bad'}).status_code for _ in range(6)]
    assert statuses[-1] == 429
