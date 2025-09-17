# Digital Library - Personal Project

A comprehensive digital library system built with Flask that allows users to search for books and place holds on them.

## Features

### 🔍 **Book Search & Discovery**
- Search books by title, author, genre, or ISBN
- Browse all available books
- Detailed book information pages
- Beautiful, responsive design

### 📚 **Book Management**
- Sample library with 8 classic books
- Book availability tracking
- Detailed book metadata (title, author, genre, year, ISBN, description)
- Visual book covers

### 📋 **Hold System**
- Place holds on available books
- View all your current holds
- Cancel holds when needed
- Hold expiration tracking (7 days)

### 🌐 **Web Interface**
- Modern, responsive design
- Mobile-friendly interface
- Real-time search functionality
- Interactive modals for hold placement

### 🔌 **REST API**
- `/api/books` - Get all books
- `/api/books/search?q=query` - Search books
- `/api/books/<id>` - Get specific book
- `/api/hold` - Place a hold (POST)
- `/api/holds` - Get all holds
- `/api/holds/<id>` - Cancel hold (DELETE)

## Sample Books Included

1. **To Kill a Mockingbird** by Harper Lee
2. **1984** by George Orwell
3. **The Great Gatsby** by F. Scott Fitzgerald
4. **Pride and Prejudice** by Jane Austen
5. **The Catcher in the Rye** by J.D. Salinger
6. **Lord of the Flies** by William Golding
7. **The Hobbit** by J.R.R. Tolkien
8. **Fahrenheit 451** by Ray Bradbury

## Installation & Setup

### Prerequisites
- Python 3.6 or higher
- pip (Python package installer)

### Installation Steps

1. **Clone or download the project**
   ```bash
   cd "personal project"
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   - Windows:
     ```bash
     .\venv\Scripts\Activate.ps1
     ```
   - macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Open your browser**
   Visit: http://localhost:5000

## Usage

### For Users
1. **Browse Books**: Visit the home page to see all available books
2. **Search**: Use the search bar to find specific books
3. **View Details**: Click "View Details" to see full book information
4. **Place Holds**: Click "Place Hold" on available books
5. **Manage Holds**: Visit "My Holds" to see and cancel your holds

### For Developers
- The app uses JSON files for data storage (`data/books.json`, `data/holds.json`)
- All API endpoints return JSON responses
- The frontend uses jQuery for AJAX requests
- Templates use Jinja2 templating engine

## Project Structure

```
personal project/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
├── data/                 # Data storage directory
│   ├── books.json        # Book database
│   ├── holds.json        # Holds database
│   └── users.json        # Users database (future use)
└── templates/            # HTML templates
    ├── index.html        # Home page
    ├── search.html       # Search results page
    ├── book_detail.html  # Book detail page
    └── holds.html        # My holds page
```

## API Documentation

### GET /api/books
Returns all books in the library.

**Response:**
```json
[
  {
    "id": "1",
    "title": "To Kill a Mockingbird",
    "author": "Harper Lee",
    "isbn": "978-0-06-112008-4",
    "genre": "Fiction",
    "year": 1960,
    "available": true,
    "description": "A gripping tale of racial injustice..."
  }
]
```

### POST /api/hold
Place a hold on a book.

**Request Body:**
```json
{
  "book_id": "1",
  "user_name": "John Doe",
  "user_email": "john@example.com"
}
```

**Response:**
```json
{
  "message": "Hold placed successfully",
  "hold": {
    "id": "uuid",
    "book_id": "1",
    "user_name": "John Doe",
    "user_email": "john@example.com",
    "hold_date": "2025-01-14T20:00:00",
    "expiry_date": "2025-01-21T20:00:00",
    "status": "active"
  }
}
```

## Technologies Used

- **Backend**: Flask (Python web framework)
- **Frontend**: HTML5, CSS3, JavaScript, jQuery
- **Styling**: Custom CSS with modern design principles
- **Data Storage**: JSON files
- **Icons**: Font Awesome
- **Responsive Design**: CSS Grid and Flexbox

## Future Enhancements

- User authentication and accounts
- Book categories and advanced filtering
- Email notifications for hold availability
- Book ratings and reviews
- Admin panel for library management
- Database integration (PostgreSQL/MySQL)
- Book cover images
- Advanced search with filters

## License

This project is open source and available under the MIT License.

## Author

Created as a personal project to demonstrate web development skills with Flask and modern frontend technologies.
