from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import login_required, current_user
from sqlalchemy.exc import IntegrityError
from .extensions import db
from .models import User, Product, Purchase, Sale, Invoice
from .security import roles_required, owned_query, get_owned_or_404
from .validation import text_field, positive_int, money, sku_value
from .auth import ph

bp = Blueprint('main', __name__)

def form_error(exc):
    db.session.rollback()
    flash(str(exc), 'danger')

@bp.get('/')
@login_required
def dashboard():
    products = db.session.scalars(owned_query(Product).order_by(Product.name)).all()
    sales = db.session.scalars(owned_query(Sale).order_by(Sale.created_at.desc()).limit(10)).all()
    purchases = db.session.scalars(owned_query(Purchase).order_by(Purchase.created_at.desc()).limit(10)).all()
    invoices = db.session.scalars(owned_query(Invoice).order_by(Invoice.created_at.desc()).limit(10)).all()
    return render_template('dashboard.html', products=products, sales=sales, purchases=purchases, invoices=invoices)

@bp.get('/products')
@login_required
def products():
    term = (request.args.get('q') or '').strip()[:100]
    query = owned_query(Product)
    if term:
        query = query.where(Product.name.ilike(f'%{term}%'))
    items = db.session.scalars(query.order_by(Product.name)).all()
    return render_template('products.html', products=items, search_term=term)

@bp.route('/products/new', methods=['GET', 'POST'])
@login_required
def product_new():
    if request.method == 'POST':
        try:
            item = Product(owner_id=current_user.id, sku=sku_value(request.form.get('sku')), name=text_field(request.form.get('name'), 'Nombre', 120), description=text_field(request.form.get('description'), 'Descripción', 500, False), quantity=positive_int(request.form.get('quantity'), allow_zero=True), unit_price=money(request.form.get('unit_price')))
            db.session.add(item); db.session.commit()
            flash('Producto creado.', 'success'); return redirect(url_for('main.products'))
        except (ValueError, IntegrityError) as exc:
            form_error(ValueError('No se pudo crear el producto. Verifique los datos y que el SKU no esté repetido.') if isinstance(exc, IntegrityError) else exc)
    return render_template('product_form.html', product=None)

@bp.route('/products/<int:object_id>/edit', methods=['GET', 'POST'])
@login_required
def product_edit(object_id):
    item = get_owned_or_404(Product, object_id)
    if request.method == 'POST':
        try:
            item.sku = sku_value(request.form.get('sku')); item.name = text_field(request.form.get('name'), 'Nombre', 120)
            item.description = text_field(request.form.get('description'), 'Descripción', 500, False)
            item.quantity = positive_int(request.form.get('quantity'), allow_zero=True); item.unit_price = money(request.form.get('unit_price'))
            db.session.commit(); flash('Producto actualizado.', 'success'); return redirect(url_for('main.products'))
        except (ValueError, IntegrityError) as exc:
            form_error(ValueError('No se pudo actualizar el producto. Verifique los datos.') if isinstance(exc, IntegrityError) else exc)
    return render_template('product_form.html', product=item)

@bp.post('/products/<int:object_id>/delete')
@login_required
def product_delete(object_id):
    item = get_owned_or_404(Product, object_id)
    try:
        if db.session.scalar(db.select(Sale.id).where(Sale.product_id == item.id)) or db.session.scalar(db.select(Purchase.id).where(Purchase.product_id == item.id)):
            flash('No se puede eliminar un producto con movimientos asociados.', 'warning')
        else:
            db.session.delete(item); db.session.commit(); flash('Producto eliminado.', 'success')
    except IntegrityError:
        db.session.rollback(); flash('No se pudo eliminar el producto.', 'danger')
    return redirect(url_for('main.products'))

@bp.route('/purchases/new', methods=['GET', 'POST'])
@login_required
def purchase_new():
    items = db.session.scalars(owned_query(Product).order_by(Product.name)).all()
    if request.method == 'POST':
        try:
            product_id = positive_int(request.form.get('product_id'), 'Producto')
            product = db.session.scalar(owned_query(Product).where(Product.id == product_id).with_for_update())
            if product is None: abort(404)
            quantity = positive_int(request.form.get('quantity')); cost = money(request.form.get('unit_cost'), 'Costo')
            product.quantity += quantity
            db.session.add(Purchase(owner_id=current_user.id, product_id=product.id, quantity=quantity, unit_cost=cost)); db.session.commit()
            flash('Compra registrada y existencias actualizadas.', 'success'); return redirect(url_for('main.dashboard'))
        except ValueError as exc: form_error(exc)
    return render_template('movement_form.html', title='Registrar compra', products=items, price_label='Costo unitario', action='purchase_new')

@bp.route('/sales/new', methods=['GET', 'POST'])
@login_required
def sale_new():
    items = db.session.scalars(owned_query(Product).order_by(Product.name)).all()
    if request.method == 'POST':
        try:
            product_id = positive_int(request.form.get('product_id'), 'Producto')
            product = db.session.scalar(owned_query(Product).where(Product.id == product_id).with_for_update())
            if product is None: abort(404)
            quantity = positive_int(request.form.get('quantity')); price = product.unit_price  # El precio se toma del catálogo en servidor; no se confía en el navegador.
            customer = text_field(request.form.get('customer'), 'Cliente ficticio', 120)
            if product.quantity < quantity: raise ValueError('Existencias insuficientes.')
            product.quantity -= quantity
            sale = Sale(owner_id=current_user.id, product_id=product.id, quantity=quantity, unit_price=price)
            db.session.add(sale); db.session.flush()
            invoice = Invoice(owner_id=current_user.id, sale_id=sale.id, invoice_number=f'FC-{current_user.id:03d}-{sale.id:07d}', fictional_customer=customer, total=(price * quantity))
            db.session.add(invoice); db.session.commit()
            flash('Venta registrada y factura ficticia generada.', 'success'); return redirect(url_for('main.invoices'))
        except ValueError as exc: form_error(exc)
    return render_template('movement_form.html', title='Registrar venta', products=items, price_label='Precio unitario', action='sale_new')

@bp.get('/invoices')
@login_required
def invoices():
    rows = db.session.scalars(owned_query(Invoice).order_by(Invoice.created_at.desc())).all()
    return render_template('invoices.html', invoices=rows)

@bp.get('/invoices/<int:object_id>')
@login_required
def invoice_detail(object_id):
    invoice = get_owned_or_404(Invoice, object_id)
    sale = db.session.get(Sale, invoice.sale_id)
    if sale is None or (current_user.role != 'admin' and sale.owner_id != current_user.id): abort(404)
    product = db.session.get(Product, sale.product_id)
    return render_template('invoice_detail.html', invoice=invoice, sale=sale, product=product)

@bp.get('/admin/users')
@login_required
@roles_required('admin')
def users():
    return render_template('users.html', users=db.session.scalars(db.select(User).order_by(User.username)).all())

@bp.route('/admin/users/new', methods=['GET', 'POST'])
@login_required
@roles_required('admin')
def user_new():
    if request.method == 'POST':
        try:
            username = text_field(request.form.get('username'), 'Usuario', 40)
            password = request.form.get('password') or ''
            role = request.form.get('role')
            if len(password) < 12 or len(password) > 128: raise ValueError('La contraseña debe tener entre 12 y 128 caracteres.')
            if role not in {'admin', 'operator'}: raise ValueError('Rol no válido.')
            db.session.add(User(username=username, password_hash=ph.hash(password), role=role)); db.session.commit()
            flash('Usuario creado.', 'success'); return redirect(url_for('main.users'))
        except (ValueError, IntegrityError) as exc:
            form_error(ValueError('No se pudo crear el usuario. Verifique los datos y que el nombre no esté ocupado.') if isinstance(exc, IntegrityError) else exc)
    return render_template('user_form.html')
