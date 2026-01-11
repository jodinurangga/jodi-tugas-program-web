import os
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from datetime import datetime
from bson import ObjectId
from dotenv import load_dotenv
from forms import LoginForm, RegisterForm, AddBookForm, OrderForm

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'fallback_secret_key')
app.config['WTF_CSRF_ENABLED'] = True

# CSRF Protection
csrf = CSRFProtect(app)

# Koneksi MongoDB dengan error handling
try:
    client = MongoClient(os.getenv('MONGODB_URI'))
    db = client[os.getenv('DATABASE_NAME', 'jodii_tokobuku')]
    books_collection = db['books']
    orders_collection = db['orders']
    users_collection = db['users']
    # Test connection
    client.admin.command('ping')
    print("MongoDB connection successful")
except PyMongoError as e:
    print(f"MongoDB connection failed: {e}")
    exit(1)

# Flask-Login setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.username = user_data['username']
        self.is_admin = user_data.get('is_admin', False)

@login_manager.user_loader
def load_user(user_id):
    # Special case for admin user
    if user_id == 'admin':
        return User({
            '_id': 'admin',
            'username': 'admin',
            'is_admin': True
        })

    try:
        user_data = users_collection.find_one({'_id': ObjectId(user_id)})
        if user_data:
            return User(user_data)
    except:
        pass
    return None

# Data sample buku
sample_books = [
    {
        'title': 'Dune: Chronicles of the Desert Planet',
        'author': 'Frank Herbert',
        'price': 299000,
        'stock': 15
    },
    {
        'title': 'Neuromancer: Cyberspace Odyssey',
        'author': 'William Gibson',
        'price': 275000,
        'stock': 8
    },
    {
        'title': 'Foundation: Galactic Empire',
        'author': 'Isaac Asimov',
        'price': 245000,
        'stock': 12
    },
    {
        'title': 'The Left Hand of Darkness',
        'author': 'Ursula K. Le Guin',
        'price': 225000,
        'stock': 10
    },
    {
        'title': 'Snow Crash: Metaverse',
        'author': 'Neal Stephenson',
        'price': 285000,
        'stock': 6
    }
]

# Insert sample data jika koleksi kosong
if books_collection.count_documents({}) == 0:
    books_collection.insert_many(sample_books)

@app.route('/')
def index():
    books = list(books_collection.find())
    return render_template('index.html', books=books)

@app.route('/order/<book_title>')
@login_required
def order(book_title):
    book = books_collection.find_one({'title': book_title})
    if not book:
        return redirect(url_for('index'))
    form = OrderForm()
    form.book_title.data = book.title
    return render_template('order.html', book=book, form=form)

@app.route('/submit_order', methods=['POST'])
@login_required
def submit_order():
    form = OrderForm()
    if form.validate_on_submit():
        try:
            order_data = {
                'name': form.name.data,
                'username': current_user.username,
                'user_id': current_user.id,
                'book_title': form.book_title.data,
                'quantity': form.quantity.data,
                'address': form.address.data,
                'phone': form.phone.data,
                'status': 'Pending',
                'order_date': datetime.now()
            }

            # Update stok buku
            book = books_collection.find_one({'title': order_data['book_title']})
            if book and book['stock'] >= order_data['quantity']:
                books_collection.update_one(
                    {'title': order_data['book_title']},
                    {'$inc': {'stock': -order_data['quantity']}}
                )
                orders_collection.insert_one(order_data)
                flash('Pesanan berhasil dikirim! Terima kasih telah berbelanja.', 'success')
                return render_template('order_success.html')
            else:
                flash('Stok buku tidak mencukupi untuk jumlah yang diminta.', 'error')
                return redirect(url_for('order', book_title=order_data['book_title']))
        except Exception as e:
            flash('Terjadi kesalahan saat memproses pesanan. Silakan coba lagi.', 'error')
            print(f"Error submitting order: {e}")
            return redirect(url_for('index'))
    else:
        # If form validation fails, redirect back with errors
        book = books_collection.find_one({'title': form.book_title.data})
        return render_template('order.html', book=book, form=form)

@app.route('/admin')
@login_required
def admin():
    if not current_user.is_admin:
        abort(403)

    try:
        # Optimized total sales calculation using aggregation pipeline
        pipeline = [
            {'$match': {'status': 'Completed'}},
            {'$lookup': {
                'from': 'books',
                'localField': 'book_title',
                'foreignField': 'title',
                'as': 'book_info'
            }},
            {'$unwind': '$book_info'},
            {'$group': {
                '_id': None,
                'total_sales': {'$sum': {'$multiply': ['$quantity', '$book_info.price']}}
            }}
        ]

        sales_result = list(orders_collection.aggregate(pipeline))
        total_sales = sales_result[0]['total_sales'] if sales_result else 0

        # Get paginated data (limit to recent 1000 for performance)
        orders = list(orders_collection.find().sort('_id', -1).limit(1000))
        books = list(books_collection.find().limit(100))
        users = list(users_collection.find().limit(100))

        return render_template('admin.html', orders=orders, books=books, users=users, total_sales=total_sales)

    except PyMongoError as e:
        flash('Terjadi kesalahan saat memuat data admin.', 'error')
        print(f"Database error in admin panel: {e}")
        return redirect(url_for('index'))

@app.route('/update_status/<order_id>')
@login_required
def update_status(order_id):
    if not current_user.is_admin:
        return redirect(url_for('index'))
    orders_collection.update_one(
        {'_id': ObjectId(order_id)},
        {'$set': {'status': 'Completed'}}
    )
    return redirect(url_for('admin'))

@app.route('/delete_order/<order_id>')
@login_required
def delete_order(order_id):
    if not current_user.is_admin:
        return redirect(url_for('index'))
    orders_collection.delete_one({'_id': ObjectId(order_id)})
    return redirect(url_for('admin'))

@app.route('/add-book')
@login_required
def add_book():
    if not current_user.is_admin:
        return redirect(url_for('index'))
    return render_template('add_book.html')

@app.route('/submit_book', methods=['POST'])
@login_required
def submit_book():
    if not current_user.is_admin:
        abort(403)
    try:
        book_data = {
            'title': request.form['title'],
            'author': request.form['author'],
            'price': int(request.form['price']),
            'stock': int(request.form['stock'])
        }
        books_collection.insert_one(book_data)
        flash('Buku berhasil ditambahkan!', 'success')
        return redirect(url_for('admin'))
    except Exception as e:
        flash('Terjadi kesalahan saat menambah buku.', 'error')
        print(f"Error adding book: {e}")
        return redirect(url_for('admin'))

@app.route('/delete_book/<book_id>')
@login_required
def delete_book(book_id):
    if not current_user.is_admin:
        return redirect(url_for('index'))
    books_collection.delete_one({'_id': ObjectId(book_id)})
    return redirect(url_for('admin'))

@app.route('/delete_user/<user_id>')
@login_required
def delete_user(user_id):
    if not current_user.is_admin:
        return redirect(url_for('index'))
    users_collection.delete_one({'_id': ObjectId(user_id)})
    return redirect(url_for('admin'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data

        try:
            # Check for admin login
            if username == 'admin' and password == 'admin123':
                user_data = {
                    '_id': 'admin',
                    'username': 'admin',
                    'is_admin': True
                }
                user = User(user_data)
                login_user(user)
                flash('Login berhasil sebagai admin!', 'success')
                return redirect(url_for('admin'))

            # Check for regular user
            user_data = users_collection.find_one({'username': username})
            if user_data and check_password_hash(user_data['password'], password):
                user = User(user_data)
                login_user(user)
                flash(f'Selamat datang, {username}!', 'success')
                return redirect(url_for('index'))

            flash('Username atau password salah', 'error')
        except PyMongoError as e:
            flash('Terjadi kesalahan database. Silakan coba lagi.', 'error')
            print(f"Database error during login: {e}")

    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        try:
            hashed_password = generate_password_hash(form.password.data)
            user_data = {
                'username': form.username.data,
                'password': hashed_password,
                'is_admin': False,
                'created_at': datetime.now()
            }
            users_collection.insert_one(user_data)
            flash('Registrasi berhasil! Silakan login.', 'success')
            return redirect(url_for('login'))
        except PyMongoError as e:
            flash('Terjadi kesalahan saat registrasi. Silakan coba lagi.', 'error')
            print(f"Database error during registration: {e}")
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/about')
def about():
    return render_template('about.html')

# Error handlers
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500

@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
