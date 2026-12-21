from tests.conftest import login

def test_product_input_validation(client):
    login(client)
    response = client.post('/products/new', data={'sku':'BAD SKU','name':'x','quantity':'-1','unit_price':'1.00'}, follow_redirects=True)
    assert response.status_code == 200
    assert b'SKU' in response.data

def test_sale_updates_stock_and_creates_invoice(client, app):
    login(client)
    response = client.post('/sales/new', data={'product_id':'1','quantity':'2','unit_price':'9.50','customer':'Cliente Ficticio 01'}, follow_redirects=True)
    assert response.status_code == 200
    with app.app_context():
        from app.extensions import db
        from app.models import Product, Invoice
        product = db.session.scalar(db.select(Product).where(Product.sku=='OWN-1'))
        invoice = db.session.scalar(db.select(Invoice))
        assert product.quantity == 8
        assert invoice.total == 20

def test_sql_injection_payload_is_treated_as_data(client):
    login(client)
    response = client.get('/products?name=%27%20OR%201%3D1--')
    assert response.status_code == 200
    assert b'Producto Dos' not in response.data
