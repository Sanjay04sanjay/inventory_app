from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, SubmitField, SelectField, IntegerField
from wtforms.validators import DataRequired

class ProductForm(FlaskForm):
    product_id = StringField('Product ID', validators=[DataRequired()])
    name = StringField('Name', validators=[DataRequired()])
    description = StringField('Description')
    price = FloatField('Price')
    submit = SubmitField('Save')

class LocationForm(FlaskForm):
    location_id = StringField('Location ID', validators=[DataRequired()])
    name = StringField('Name', validators=[DataRequired()])
    address = StringField('Address')
    submit = SubmitField('Save')

class MovementForm(FlaskForm):
    movement_id = StringField('Movement ID', validators=[DataRequired()])
    from_location = SelectField('From Location', coerce=str)
    to_location = SelectField('To Location', coerce=str)
    product_id = SelectField('Product', coerce=str)
    qty = IntegerField('Quantity', validators=[DataRequired()])
    submit = SubmitField('Save')
