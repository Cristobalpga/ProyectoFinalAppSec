import pytest
from app import create_app
from app.extensions import db
from app.models import User, Product
from app.auth import ph

@pytest.fixture
def app(tmp_path):
    database = tmp_path / 'test.db'
    app = create_app({'TESTING': True, 'WTF_CSRF_ENABLED': False, 'SQLALCHEMY_DATABASE_URI': f'sqlite:///{database}', 'SECRET_KEY':'test-secret', 'SESSION_SECRET':'test-session', 'SESSION_TYPE':'filesystem', 'SESSION_FILE_DIR':str(tmp_path/'sessions'), 'RATELIMIT_ENABLED':False, 'SESSION_COOKIE_SECURE':False})
    with app.app_context():
        db.create_all()
        admin = User(username='admin-test', password_hash=ph.hash('AdminPassword!234'), role='admin')
        user1 = User(username='operator-one', password_hash=ph.hash('OperatorPassword!234'), role='operator')
        user2 = User(username='operator-two', password_hash=ph.hash('OperatorPassword!234'), role='operator')
        db.session.add_all([admin,user1,user2]); db.session.flush()
        db.session.add_all([Product(owner_id=user1.id, sku='OWN-1', name='Producto Uno', quantity=10, unit_price=10), Product(owner_id=user2.id, sku='OWN-2', name='Producto Dos', quantity=5, unit_price=20)])
        db.session.commit()
    yield app
    with app.app_context(): db.drop_all()

@pytest.fixture
def client(app): return app.test_client()

def login(client, username='operator-one', password='OperatorPassword!234'):
    return client.post('/login', data={'username':username,'password':password}, follow_redirects=True)
