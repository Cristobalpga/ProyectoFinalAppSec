import argparse
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app
from app.extensions import db
from app.models import User, Product, Purchase, Sale, Invoice
from app.auth import ph
from decimal import Decimal

def main():
    parser = argparse.ArgumentParser(description='Inicializa la base de datos; --demo agrega datos completamente ficticios.')
    parser.add_argument('--demo', action='store_true')
    args = parser.parse_args()
    app = create_app()
    with app.app_context():
        db.create_all()
        if args.demo:
            admin_pw = os.getenv('SEED_ADMIN_PASSWORD', '')
            operator_pw = os.getenv('SEED_OPERATOR_PASSWORD', '')
            if len(admin_pw) < 12 or len(operator_pw) < 12:
                raise SystemExit('Configure SEED_ADMIN_PASSWORD y SEED_OPERATOR_PASSWORD con al menos 12 caracteres.')
            admin = db.session.scalar(db.select(User).where(User.username == 'admin-demo'))
            if not admin:
                admin = User(username='admin-demo', password_hash=ph.hash(admin_pw), role='admin')
                db.session.add(admin); db.session.flush()
            operator = db.session.scalar(db.select(User).where(User.username == 'operador-demo'))
            if not operator:
                operator = User(username='operador-demo', password_hash=ph.hash(operator_pw), role='operator')
                db.session.add(operator); db.session.flush()
            if not db.session.scalar(db.select(Product.id).where(Product.owner_id == operator.id)):
                p1 = Product(owner_id=operator.id, sku='DEMO-001', name='Teclado ficticio', description='Producto de demostración', quantity=25, unit_price=Decimal('18.50'))
                p2 = Product(owner_id=operator.id, sku='DEMO-002', name='Mouse ficticio', description='Producto de demostración', quantity=40, unit_price=Decimal('12.00'))
                db.session.add_all([p1,p2])
            db.session.commit()
        print('Base de datos inicializada correctamente.')
if __name__ == '__main__': main()
