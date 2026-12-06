# Ink & Ideas — Simple FastAPI Blog

A beginner-friendly blog built with FastAPI, SQLite, Jinja2 templates, HTML, CSS, and vanilla JavaScript.

## Features
- List blog posts and search by title/content
- Create, read, edit, and delete posts (CRUD)
- SQLite database created automatically
- Responsive layout
- Character counter in the post editor

## Run on Windows

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

5. Start the development server:

   ```powershell
   uvicorn app.main:app --reload
   ```

6. Open http://127.0.0.1:8000 in your browser.

The database file is created at `app/blog.db` the first time the app starts.

## Project structure

```text
simple_fastapi_blog/
├── app/
│   ├── main.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── detail.html
│   │   └── post_form.html
│   └── static/
│       ├── style.css
│       └── app.js
├── requirements.txt
└── README.md
```

## Important before public deployment

This is a learning starter project. Before making it public, add authentication and authorization, CSRF protection, input validation/rate limiting, and persistent production database storage. Do not expose the create/edit/delete pages to the public without access control.
