from tests.conftest import login

def test_login_and_logout(client):
    response = login(client)
    assert response.status_code == 200
    assert b'Resumen comercial' in response.data
    response = client.post('/logout', follow_redirects=True)
    assert b'Iniciar sesi' in response.data
    assert client.get('/products').status_code in (302, 401)

def test_generic_login_error(client):
    a = client.post('/login', data={'username':'unknown-user','password':'bad'})
    b = client.post('/login', data={'username':'operator-one','password':'bad'})
    assert b'Usuario o contrase' in a.data and b'Usuario o contrase' in b.data
    assert b'no existe' not in a.data.lower()

def test_password_hash_is_not_plaintext(app):
    from app.models import User
    from app.extensions import db
    with app.app_context():
        user = db.session.scalar(db.select(User).where(User.username=='operator-one'))
        assert user.password_hash != 'OperatorPassword!234'
        assert user.password_hash.startswith('$argon2')
