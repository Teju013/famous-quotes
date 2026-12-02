# Famous Quotes Explorer

A lightweight web application built with **Python Flask**, **HTML5**, **CSS3**, and **plain Vanilla JavaScript** to browse and search a curated collection of 100 well-known quotes.

## Features
- **Random Quote Display**: Picks a random quote from the 100-quote dataset (or from your active search results), avoiding immediate repeats.
- **Author Search**: Case-insensitive partial search with autocomplete suggestions.
- **Category Filtering**: Toggle one or multiple categories to filter quotes dynamically.
- **Matching Quotes List**: View all matching quotes and click any entry to feature it.
- **Copy to Clipboard**: One-click button to copy the formatted quote and attribution.

## Project Structure
```text
famous-quotes/
├── app.py                  # Flask application factory & API routes
├── quotes_service.py       # Quote loading, validation, filtering & random selection
├── requirements.txt        # Python dependencies
├── data/
│   └── quotes.json         # 100 curated quotes
├── static/
│   ├── css/styles.css      # Editorial styling
│   └── js/app.js           # Vanilla JS frontend logic
├── templates/
│   └── index.html          # Main HTML page
└── tests/
    └── test_app.py         # Unit & API tests
```

## Setup & Run
1. Install dependencies (if Flask is not already installed):
   ```powershell
   pip install -r requirements.txt
   ```
2. Start the Flask development server:
   ```powershell
   python app.py
   ```
3. Open `http://127.0.0.1:5000` in your browser.

## Run Tests
```powershell
python -m unittest discover -s tests -v
```
