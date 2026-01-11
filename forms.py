from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, IntegerField, TextAreaField, SubmitField, HiddenField
from wtforms.validators import DataRequired, Length, EqualTo, NumberRange, Email, ValidationError
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

# Database connection for validation
client = MongoClient(os.getenv('MONGODB_URI'))
db = client[os.getenv('DATABASE_NAME', 'jodii_tokobuku')]
users_collection = db['users']

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=50)])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(),
        Length(min=3, max=50, message='Username harus 3-50 karakter')
    ])
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=6, message='Password minimal 6 karakter')
    ])
    confirm_password = PasswordField('Konfirmasi Password', validators=[
        DataRequired(),
        EqualTo('password', message='Password tidak cocok')
    ])
    submit = SubmitField('Daftar')

    def validate_username(self, username):
        user = users_collection.find_one({'username': username.data})
        if user:
            raise ValidationError('Username sudah digunakan')

class AddBookForm(FlaskForm):
    title = StringField('Judul Buku', validators=[
        DataRequired(),
        Length(min=1, max=200, message='Judul maksimal 200 karakter')
    ])
    author = StringField('Penulis', validators=[
        DataRequired(),
        Length(min=1, max=100, message='Nama penulis maksimal 100 karakter')
    ])
    price = IntegerField('Harga (Rp)', validators=[
        DataRequired(),
        NumberRange(min=1000, message='Harga minimal Rp 1.000')
    ])
    stock = IntegerField('Stok', validators=[
        DataRequired(),
        NumberRange(min=0, message='Stok tidak boleh negatif')
    ])
    submit = SubmitField('Tambah Buku')

class OrderForm(FlaskForm):
    name = StringField('Nama Lengkap', validators=[
        DataRequired(),
        Length(min=2, max=100, message='Nama 2-100 karakter')
    ])
    book_title = HiddenField(validators=[DataRequired()])
    quantity = IntegerField('Jumlah', validators=[
        DataRequired(),
        NumberRange(min=1, message='Minimal pesan 1 buku')
    ])
    address = TextAreaField('Alamat Lengkap', validators=[
        DataRequired(),
        Length(min=10, max=500, message='Alamat 10-500 karakter')
    ])
    phone = StringField('Nomor Telepon', validators=[
        DataRequired(),
        Length(min=10, max=15, message='Nomor telepon 10-15 digit')
    ])
    submit = SubmitField('Kirim Pesanan')
