import sqlite3
import json
from datetime import datetime

class DatabaseManager:
    def __init__(self):
        self.db_path = 'ficuniverse.db'
        self.init_tables()
    
    def init_tables(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                concept TEXT NOT NULL,
                primary_genre TEXT NOT NULL,
                sub_genres TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'created'
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                stage_number INTEGER,
                stage_name TEXT,
                result_data TEXT,
                completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects (id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def create_project(self, name, concept, primary_genre, sub_genres=None):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO projects (name, concept, primary_genre, sub_genres)
            VALUES (?, ?, ?, ?)
        """, (name, concept, primary_genre, json.dumps(sub_genres or [])))
        
        project_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return project_id
    
    def get_all_projects(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, name, concept, primary_genre, sub_genres, created_at, status
            FROM projects ORDER BY created_at DESC
        """)
        
        projects = []
        for row in cursor.fetchall():
            projects.append({
                'id': row[0],
                'name': row[1],
                'concept': row[2],
                'primary_genre': row[3],
                'sub_genres': json.loads(row[4]) if row[4] else [],
                'created_at': row[5],
                'status': row[6]
            })
        
        conn.close()
        return projects
    
    def get_project(self, project_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, name, concept, primary_genre, sub_genres, created_at, status
            FROM projects WHERE id = ?
        """, (project_id,))
        
        row = cursor.fetchone()
        if row:
            project = {
                'id': row[0],
                'name': row[1],
                'concept': row[2],
                'primary_genre': row[3],
                'sub_genres': json.loads(row[4]) if row[4] else [],
                'created_at': row[5],
                'status': row[6]
            }
        else:
            project = None
            
        conn.close()
        return project
    
    def update_project_status(self, project_id, status):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("UPDATE projects SET status = ? WHERE id = ?", (status, project_id))
        conn.commit()
        conn.close()