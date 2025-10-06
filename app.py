from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime
from forms import ProductForm, LocationForm, MovementForm
from models import db, Product, Location, ProductMovement

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SECRET_KEY'] = 'secret-key-for-session'
db.init_app(app)
migrate = Migrate(app, db)

# -------------------------------
# Home
# -------------------------------
@app.route('/')
def home():
    return render_template('base.html')

# -------------------------------
# Product CRUD
# -------------------------------
@app.route('/products')
def view_products():
    products = Product.query.all()
    return render_template('products.html', products=products)

@app.route('/product/add', methods=['GET', 'POST'])
def add_product():
    form = ProductForm()
    if form.validate_on_submit():
        new_product = Product(
            product_id=form.product_id.data,
            name=form.name.data,
            description=form.description.data,
            price=form.price.data
        )
        db.session.add(new_product)
        db.session.commit()
        flash('Product added successfully!', 'success')
        return redirect(url_for('view_products'))
    return render_template('add_edit_product.html', form=form, title="Add Product")

@app.route('/product/edit/<string:product_id>', methods=['GET', 'POST'])
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    form = ProductForm(obj=product)
    if form.validate_on_submit():
        product.name = form.name.data
        product.description = form.description.data
        product.price = form.price.data
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('view_products'))
    return render_template('add_edit_product.html', form=form, title="Edit Product")

# -------------------------------
# Location CRUD
# -------------------------------
@app.route('/locations')
def view_locations():
    locations = Location.query.all()
    return render_template('locations.html', locations=locations)

@app.route('/location/add', methods=['GET', 'POST'])
def add_location():
    form = LocationForm()
    if form.validate_on_submit():
        loc = Location(
            location_id=form.location_id.data,
            name=form.name.data,
            address=form.address.data
        )
        db.session.add(loc)
        db.session.commit()
        flash('Location added successfully!', 'success')
        return redirect(url_for('view_locations'))
    return render_template('add_edit_location.html', form=form, title="Add Location")

@app.route('/location/edit/<string:location_id>', methods=['GET', 'POST'])
def edit_location(location_id):
    location = Location.query.get_or_404(location_id)
    form = LocationForm(obj=location)
    if form.validate_on_submit():
        location.name = form.name.data
        location.address = form.address.data
        db.session.commit()
        flash('Location updated successfully!', 'success')
        return redirect(url_for('view_locations'))
    return render_template('add_edit_location.html', form=form, title="Edit Location")

# -------------------------------
# Product Movement CRUD
# -------------------------------
@app.route('/movements')
def view_movements():
    movements = ProductMovement.query.all()
    return render_template('movements.html', movements=movements)

@app.route('/movement/add', methods=['GET', 'POST'])
def add_movement():
    form = MovementForm()
    form.product_id.choices = [(p.product_id, p.name) for p in Product.query.all()]
    form.from_location.choices = [(None, '---')] + [(l.location_id, l.name) for l in Location.query.all()]
    form.to_location.choices = [(None, '---')] + [(l.location_id, l.name) for l in Location.query.all()]

    if form.validate_on_submit():
        movement = ProductMovement(
            movement_id=form.movement_id.data,
            timestamp=datetime.now(),
            from_location=form.from_location.data if form.from_location.data != 'None' else None,
            to_location=form.to_location.data if form.to_location.data != 'None' else None,
            product_id=form.product_id.data,
            qty=form.qty.data
        )
        db.session.add(movement)
        db.session.commit()
        flash('Movement recorded successfully!', 'success')
        return redirect(url_for('view_movements'))
    return render_template('add_edit_movement.html', form=form, title="Add Movement")

# -------------------------------
# Report
# -------------------------------
@app.route('/report')
def report():
    data = db.session.execute("""
        SELECT p.name as product, l.name as location, 
        COALESCE(SUM(CASE WHEN pm.to_location = l.location_id THEN pm.qty ELSE 0 END), 0)
        - COALESCE(SUM(CASE WHEN pm.from_location = l.location_id THEN pm.qty ELSE 0 END), 0)
        as balance
        FROM Product p
        CROSS JOIN Location l
        LEFT JOIN ProductMovement pm ON pm.product_id = p.product_id
        GROUP BY p.name, l.name;
    """)
    return render_template('report.html', data=data)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
