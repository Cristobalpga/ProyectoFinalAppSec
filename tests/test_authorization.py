from tests.conftest import login

def test_operator_cannot_access_other_users_product(client, app):
    with app.app_context():
        from app.models import Product
        from app.extensions import db
        foreign = db.session.scalar(db.select(Product).where(Product.sku=='OWN-2'))
        foreign_id = foreign.id
    login(client)
    assert client.get(f'/products/{foreign_id}/edit').status_code == 404
    assert client.post(f'/products/{foreign_id}/delete').status_code == 404

def test_operator_cannot_access_admin_users(client):
    login(client)
    assert client.get('/admin/users').status_code == 403

def test_admin_can_access_users(client):
    login(client, 'admin-test', 'AdminPassword!234')
    response = client.get('/admin/users')
    assert response.status_code == 200 and b'operator-one' in response.data
