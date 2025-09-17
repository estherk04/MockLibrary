#!/usr/bin/env python3
"""
Personal Project - Digital Library System
A Flask web application for book lookup and hold management.
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import json
import os
import requests
from datetime import datetime, timedelta
import uuid

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production

# File paths for data storage
BOOKS_FILE = 'data/books.json'
HOLDS_FILE = 'data/holds.json'
USERS_FILE = 'data/users.json'

# Ensure data directory exists
os.makedirs('data', exist_ok=True)

def load_books():
    """Load books from JSON file."""
    if os.path.exists(BOOKS_FILE):
        with open(BOOKS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_books(books):
    """Save books to JSON file."""
    with open(BOOKS_FILE, 'w') as f:
        json.dump(books, f, indent=2)

def load_holds():
    """Load holds from JSON file."""
    if os.path.exists(HOLDS_FILE):
        with open(HOLDS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_holds(holds):
    """Save holds to JSON file."""
    with open(HOLDS_FILE, 'w') as f:
        json.dump(holds, f, indent=2)

def load_users():
    """Load users from JSON file."""
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_users(users):
    """Save users to JSON file."""
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)

def fetch_book_from_openlibrary(isbn):
    """Fetch book data from Open Library API."""
    try:
        url = f"https://openlibrary.org/api/books?bibkeys=ISBN:{isbn}&format=json"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        book_key = f"ISBN:{isbn}"
        
        if book_key in data and data[book_key]:
            book_data = data[book_key]
            
            # Extract book information
            title = book_data.get('title', 'Unknown Title')
            authors = book_data.get('authors', [])
            author_name = authors[0].get('name', 'Unknown Author') if authors else 'Unknown Author'
            
            # Get additional details
            publish_date = book_data.get('publish_date', 'Unknown')
            publishers = book_data.get('publishers', [])
            publisher = publishers[0] if publishers else 'Unknown Publisher'
            
            # Get cover image
            cover_url = None
            if 'cover' in book_data:
                cover_data = book_data['cover']
                if 'medium' in cover_data:
                    cover_url = cover_data['medium']
                elif 'large' in cover_data:
                    cover_url = cover_data['large']
                elif 'small' in cover_data:
                    cover_url = cover_data['small']
            
            return {
                'title': title,
                'author': author_name,
                'isbn': isbn,
                'publish_date': publish_date,
                'publisher': publisher,
                'cover_url': cover_url,
                'description': f"Published by {publisher} in {publish_date}",
                'available': True,
                'genre': 'Unknown',
                'year': int(publish_date.split('-')[0]) if publish_date and publish_date != 'Unknown' else 2000
            }
        else:
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Error fetching book data: {e}")
        return None
    except Exception as e:
        print(f"Error processing book data: {e}")
        return None

def search_openlibrary_by_title(query):
    """Search Open Library by title/author."""
    try:
        # Search by title
        url = f"https://openlibrary.org/search.json?title={query}&limit=5"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        books = []
        
        if 'docs' in data:
            for doc in data['docs']:
                # Extract book information
                title = doc.get('title', 'Unknown Title')
                authors = doc.get('author_name', [])
                author_name = authors[0] if authors else 'Unknown Author'
                
                # Get ISBN if available - try multiple fields
                isbn = None
                if 'isbn' in doc and doc['isbn']:
                    isbn_list = doc['isbn'] if isinstance(doc['isbn'], list) else [doc['isbn']]
                    # Find the first valid ISBN (10 or 13 digits)
                    for isbn_candidate in isbn_list:
                        if isbn_candidate and str(isbn_candidate).replace('-', '').isdigit():
                            clean_isbn = str(isbn_candidate).replace('-', '')
                            if len(clean_isbn) == 10 or len(clean_isbn) == 13:
                                isbn = clean_isbn
                                break
                
                # If no ISBN found, try other fields
                if not isbn:
                    for field in ['isbn_10', 'isbn_13', 'oclc']:
                        if field in doc and doc[field]:
                            isbn_candidate = doc[field]
                            if isinstance(isbn_candidate, list):
                                isbn_candidate = isbn_candidate[0]
                            if isbn_candidate and str(isbn_candidate).replace('-', '').isdigit():
                                clean_isbn = str(isbn_candidate).replace('-', '')
                                if len(clean_isbn) == 10 or len(clean_isbn) == 13:
                                    isbn = clean_isbn
                                    break
                
                # Get publish year
                publish_year = doc.get('first_publish_year', 2000)
                
                # Get cover image
                cover_url = None
                if 'cover_i' in doc:
                    cover_id = doc['cover_i']
                    cover_url = f"https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"
                
                book = {
                    'title': title,
                    'author': author_name,
                    'isbn': isbn or f"TEMP_{str(uuid.uuid4())[:8]}",  # Generate temp ID if no ISBN
                    'publish_date': str(publish_year),
                    'publisher': 'Unknown',
                    'cover_url': cover_url,
                    'description': f"Published in {publish_year}",
                    'available': True,
                    'genre': 'Unknown',
                    'year': publish_year,
                    'from_openlibrary': True,  # Flag to indicate this is from Open Library
                    'has_isbn': bool(isbn)  # Flag to indicate if real ISBN is available
                }
                books.append(book)
        
        return books
        
    except requests.exceptions.RequestException as e:
        print(f"Error searching Open Library: {e}")
        return []
    except Exception as e:
        print(f"Error processing search results: {e}")
        return []

def initialize_sample_data():
    """Initialize the library with an empty collection."""
    books = load_books()
    if not books:
        # Start with an empty library - books will be added as users search
        save_books([])
        return []
    return books

@app.route('/')
def index():
    """Main library page."""
    books = load_books()
    return render_template('index.html', books=books)

@app.route('/search')
def search():
    """Search for books."""
    query = request.args.get('q', '').lower()
    books = load_books()
    
    if query:
        # First search local books
        filtered_books = [
            book for book in books
            if query in book['title'].lower() or 
               query in book['author'].lower() or 
               query in book['genre'].lower() or
               query in book['isbn'].lower()
        ]
        
        # If no local results, search Open Library
        if not filtered_books:
            if query.isdigit() and (len(query) == 10 or len(query) == 13):
                # Search by ISBN
                openlibrary_book = fetch_book_from_openlibrary(query)
                if openlibrary_book:
                    filtered_books = [openlibrary_book]
            else:
                # Search by title/author
                openlibrary_books = search_openlibrary_by_title(query)
                filtered_books = openlibrary_books
    else:
        filtered_books = books
    
    return render_template('search.html', books=filtered_books, query=query)

@app.route('/book/<book_id>')
def book_detail(book_id):
    """Book detail page."""
    books = load_books()
    book = next((b for b in books if b['id'] == book_id), None)
    
    if not book:
        flash('Book not found!', 'error')
        return redirect(url_for('index'))
    
    holds = load_holds()
    book_holds = [h for h in holds if h['book_id'] == book_id]
    
    return render_template('book_detail.html', book=book, holds=book_holds)

@app.route('/api/books')
def api_books():
    """API endpoint to get all books."""
    books = load_books()
    return jsonify(books)

@app.route('/api/books/search')
def api_search():
    """API endpoint to search books."""
    query = request.args.get('q', '').lower()
    books = load_books()
    
    if query:
        # First search local books
        filtered_books = [
            book for book in books
            if query in book['title'].lower() or 
               query in book['author'].lower() or 
               query in book['genre'].lower() or
               query in book['isbn'].lower()
        ]
        
        # If no local results, search Open Library
        if not filtered_books:
            if query.isdigit() and (len(query) == 10 or len(query) == 13):
                # Search by ISBN
                openlibrary_book = fetch_book_from_openlibrary(query)
                if openlibrary_book:
                    filtered_books = [openlibrary_book]
            else:
                # Search by title/author
                openlibrary_books = search_openlibrary_by_title(query)
                filtered_books = openlibrary_books
    else:
        filtered_books = books
    
    return jsonify(filtered_books)

@app.route('/api/books/<book_id>')
def api_book_detail(book_id):
    """API endpoint to get a specific book."""
    books = load_books()
    book = next((b for b in books if b['id'] == book_id), None)
    
    if not book:
        return jsonify({'error': 'Book not found'}), 404
    
    return jsonify(book)

@app.route('/api/hold', methods=['POST'])
def api_hold_book():
    """API endpoint to place a hold on a book."""
    data = request.get_json()
    book_id = data.get('book_id')
    user_name = data.get('user_name')
    user_email = data.get('user_email')
    
    if not all([book_id, user_name, user_email]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    books = load_books()
    book = next((b for b in books if b['id'] == book_id), None)
    
    if not book:
        return jsonify({'error': 'Book not found'}), 404
    
    holds = load_holds()
    
    # Check if user already has a hold on this book
    existing_hold = next((h for h in holds if h['book_id'] == book_id and h['user_email'] == user_email), None)
    if existing_hold:
        return jsonify({'error': 'You already have a hold on this book'}), 400
    
    # Create new hold
    hold = {
        'id': str(uuid.uuid4()),
        'book_id': book_id,
        'book_title': book['title'],
        'book_author': book['author'],
        'user_name': user_name,
        'user_email': user_email,
        'hold_date': datetime.now().isoformat(),
        'expiry_date': (datetime.now() + timedelta(days=7)).isoformat(),
        'status': 'active'
    }
    
    holds.append(hold)
    save_holds(holds)
    
    return jsonify({'message': 'Hold placed successfully', 'hold': hold})

@app.route('/api/holds')
def api_holds():
    """API endpoint to get all holds."""
    holds = load_holds()
    return jsonify(holds)

@app.route('/api/holds/<hold_id>', methods=['DELETE'])
def api_cancel_hold(hold_id):
    """API endpoint to cancel a hold."""
    holds = load_holds()
    hold = next((h for h in holds if h['id'] == hold_id), None)
    
    if not hold:
        return jsonify({'error': 'Hold not found'}), 404
    
    holds.remove(hold)
    save_holds(holds)
    
    return jsonify({'message': 'Hold cancelled successfully'})

@app.route('/api/search-isbn', methods=['POST'])
def api_search_isbn():
    """API endpoint to search for a book by ISBN using Open Library."""
    data = request.get_json()
    isbn = data.get('isbn', '').strip()
    
    if not isbn:
        return jsonify({'error': 'ISBN is required'}), 400
    
    # Fetch book data from Open Library
    book_data = fetch_book_from_openlibrary(isbn)
    
    if book_data:
        return jsonify({
            'success': True,
            'book': book_data,
            'message': 'Book found successfully'
        })
    else:
        return jsonify({
            'success': False,
            'error': 'Book not found in Open Library database'
        }), 404

@app.route('/api/add-book', methods=['POST'])
def api_add_book():
    """API endpoint to add a book to the library."""
    data = request.get_json()
    isbn = data.get('isbn', '').strip()
    book_data = data.get('book_data')  # Allow passing book data directly
    
    # If book_data is provided, add it directly (for books without ISBN)
    if book_data:
        books = load_books()
        
        # Check if book already exists by title and author
        existing_book = next((b for b in books if 
                            b['title'].lower() == book_data['title'].lower() and 
                            b['author'].lower() == book_data['author'].lower()), None)
        if existing_book:
            return jsonify({'error': 'Book already exists in library'}), 400
        
        # Add book data directly
        book_data['id'] = str(uuid.uuid4())
        book_data['available'] = True
        books.append(book_data)
        save_books(books)
        
        return jsonify({
            'success': True,
            'book': book_data,
            'message': 'Book added to library successfully'
        })
    
    # Original ISBN-based logic
    if not isbn:
        return jsonify({'error': 'ISBN or book data is required'}), 400
    
    # Check if book already exists
    books = load_books()
    existing_book = next((b for b in books if b['isbn'] == isbn), None)
    if existing_book:
        return jsonify({'error': 'Book already exists in library'}), 400
    
    # Fetch book data from Open Library
    book_data = fetch_book_from_openlibrary(isbn)
    
    if not book_data:
        return jsonify({'error': 'Book not found in Open Library database'}), 404
    
    # Add to library
    book_data['id'] = str(uuid.uuid4())
    books.append(book_data)
    save_books(books)
    
    return jsonify({
        'success': True,
        'book': book_data,
        'message': 'Book added to library successfully'
    })

@app.route('/add-book')
def add_book_page():
    """Page to add books by ISBN."""
    return render_template('add_book.html')

@app.route('/holds')
def holds_page():
    """Page to view all holds."""
    holds = load_holds()
    return render_template('holds.html', holds=holds)

if __name__ == '__main__':
    # Initialize sample data
    initialize_sample_data()
    
    print("Starting Digital Library System...")
    print("Visit http://localhost:5000 to access the library!")
    app.run(debug=True, host='0.0.0.0', port=5000)
