import sqlite3
from datetime import datetime
import json
import os

class SiteDatabase:
    def __init__(self):
        self.db_path = os.path.join(os.path.dirname(__file__), 'site_content.db')
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.setup_database()

    def setup_database(self):
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS pages (
                id INTEGER PRIMARY KEY,
                name TEXT UNIQUE,
                content TEXT,
                last_modified DATETIME
            );

            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY,
                title TEXT,
                description TEXT,
                cover_image TEXT,
                price REAL,
                publish_date DATE,
                last_modified DATETIME
            );

            CREATE TABLE IF NOT EXISTS images (
                id INTEGER PRIMARY KEY,
                filename TEXT,
                path TEXT,
                section TEXT,
                upload_date DATETIME
            );

            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            );
        """)
        self.conn.commit()

    def save_page_content(self, page_name, content):
        self.conn.execute("""
            INSERT OR REPLACE INTO pages (name, content, last_modified)
            VALUES (?, ?, ?)
        """, (page_name, json.dumps(content), datetime.now().isoformat()))
        self.conn.commit()

    def get_page_content(self, page_name):
        cursor = self.conn.execute("SELECT content FROM pages WHERE name = ?", (page_name,))
        result = cursor.fetchone()
        return json.loads(result['content']) if result else None

    def save_book(self, book_data):
        self.conn.execute("""
            INSERT INTO books (title, description, cover_image, price, publish_date, last_modified)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            book_data['title'],
            book_data['description'],
            book_data['cover_image'],
            book_data.get('price', 0),
            book_data.get('publish_date'),
            datetime.now().isoformat()
        ))
        self.conn.commit()

    def get_all_books(self):
        cursor = self.conn.execute("SELECT * FROM books ORDER BY publish_date DESC")
        return [dict(row) for row in cursor.fetchall()]

    def save_image(self, filename, path, section):
        self.conn.execute("""
            INSERT INTO images (filename, path, section, upload_date)
            VALUES (?, ?, ?, ?)
        """, (filename, path, section, datetime.now().isoformat()))
        self.conn.commit()

    def get_images_by_section(self, section):
        cursor = self.conn.execute("SELECT * FROM images WHERE section = ?", (section,))
        return [dict(row) for row in cursor.fetchall()]
