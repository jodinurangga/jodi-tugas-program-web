from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from datetime import datetime
import os
from bson import ObjectId

app = Flask(__name__)

# Koneksi MongoDB
client = MongoClient('mongodb+srv://yokoamba:jodi@cluster0.mitlw.mongodb.net/?appName=Cluster0')
db = client['jodii_tokobuku']
books_collection = db['books']
orders_collection = db['orders']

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
def order(book_title):
    book = books_collection.find_one({'title': book_title})
    if not book:
        return redirect(url_for('index'))
    return render_template('order.html', book=book)

@app.route('/submit_order', methods=['POST'])
def submit_order():
    order_data = {
        'name': request.form['name'],
        'book_title': request.form['book_title'],
        'quantity': int(request.form['quantity']),
        'address': request.form['address'],
        'phone': request.form['phone'],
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
        return render_template('order_success.html')
    else:
        return "Stok tidak mencukupi!", 400

@app.route('/admin')
def admin():
    orders = list(orders_collection.find())
    books = list(books_collection.find())  # Tambahkan data buku ke admin panel
    return render_template('admin.html', orders=orders, books=books)

@app.route('/update_status/<order_id>')
def update_status(order_id):
    orders_collection.update_one(
        {'_id': ObjectId(order_id)},
        {'$set': {'status': 'Completed'}}
    )
    return redirect(url_for('admin'))

@app.route('/delete_order/<order_id>')
def delete_order(order_id):
    orders_collection.delete_one({'_id': ObjectId(order_id)})
    return redirect(url_for('admin'))

@app.route('/add-book')
def add_book():
    return render_template('add_book.html')

@app.route('/submit_book', methods=['POST'])
def submit_book():
    book_data = {
        'title': request.form['title'],
        'author': request.form['author'],
        'price': int(request.form['price']),
        'stock': int(request.form['stock'])
    }
    books_collection.insert_one(book_data)
    return redirect(url_for('admin'))  # Redirect ke admin panel setelah tambah buku

@app.route('/delete_book/<book_id>')
def delete_book(book_id):
    books_collection.delete_one({'_id': ObjectId(book_id)})
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)