import sqlite3
import json
import os

class SiteDB:
    def __init__(self):
        # Crear el directorio data si no existe
        self.data_dir = os.path.join(os.path.dirname(__file__), 'data')
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Ruta completa a la base de datos
        self.db_path = os.path.join(self.data_dir, 'site_content.db')
        self.conn = sqlite3.connect(self.db_path)
        self.setup_db()
    
    def setup_db(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS content (
                section TEXT PRIMARY KEY,
                data JSON
            )
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS images (
                id INTEGER PRIMARY KEY,
                filename TEXT,
                path TEXT,
                section TEXT
            )
        """)
        self.conn.commit()
    
    def save_content(self, section, data):
        self.conn.execute(
            "INSERT OR REPLACE INTO content (section, data) VALUES (?, ?)",
            (section, json.dumps(data))
        )
        self.conn.commit()
    
    def get_content(self, section):
        cursor = self.conn.execute(
            "SELECT data FROM content WHERE section = ?",
            (section,)
        )
        result = cursor.fetchone()
        return json.loads(result[0]) if result else None
