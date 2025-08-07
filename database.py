#!/usr/bin/env python3
"""
Database models and operations for the Fiction Writing Pipeline
"""

import os
import json
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime
from contextlib import contextmanager

DATABASE_URL = os.environ.get('DATABASE_URL')

class DatabaseManager:
    def __init__(self):
        self.db_url = DATABASE_URL
        self.init_tables()
    
    @contextmanager
    def get_connection(self):
        """Get database connection with automatic cleanup"""
        conn = psycopg2.connect(self.db_url)
        try:
            yield conn
        finally:
            conn.close()
    
    def init_tables(self):
        """Initialize database tables"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Projects table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS projects (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    concept TEXT NOT NULL,
                    primary_genre VARCHAR(100) NOT NULL,
                    sub_genres TEXT[], -- Array of sub-genres
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Stages table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS stages (
                    id SERIAL PRIMARY KEY,
                    project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
                    stage_number INTEGER NOT NULL,
                    stage_name VARCHAR(100) NOT NULL,
                    result_data JSONB NOT NULL,
                    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    processing_time_seconds INTEGER
                )
            """)
            
            # Create indexes for better performance
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_projects_genre 
                ON projects(primary_genre)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_stages_project 
                ON stages(project_id, stage_number)
            """)
            
            conn.commit()
    
    def create_project(self, name, concept, primary_genre, sub_genres=None):
        """Create a new project"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO projects (name, concept, primary_genre, sub_genres)
                VALUES (%s, %s, %s, %s)
                RETURNING id
            """, (name, concept, primary_genre, sub_genres or []))
            
            project_id = cursor.fetchone()[0]
            conn.commit()
            return project_id
    
    def save_stage_result(self, project_id, stage_number, stage_name, result_data, processing_time=None):
        """Save stage results"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO stages (project_id, stage_number, stage_name, result_data, processing_time_seconds)
                VALUES (%s, %s, %s, %s, %s)
            """, (project_id, stage_number, stage_name, json.dumps(result_data), processing_time))
            
            # Update project's updated_at timestamp
            cursor.execute("""
                UPDATE projects SET updated_at = CURRENT_TIMESTAMP WHERE id = %s
            """, (project_id,))
            
            conn.commit()
    
    def get_all_projects(self):
        """Get all projects with basic info"""
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    p.id, p.name, p.concept, p.primary_genre, p.sub_genres,
                    p.created_at, p.updated_at,
                    COUNT(s.id) as completed_stages,
                    MAX(s.stage_number) as latest_stage
                FROM projects p
                LEFT JOIN stages s ON p.id = s.project_id
                GROUP BY p.id, p.name, p.concept, p.primary_genre, p.sub_genres, p.created_at, p.updated_at
                ORDER BY p.updated_at DESC
            """)
            
            return cursor.fetchall()
    
    def get_project_with_stages(self, project_id):
        """Get project with all its stages"""
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            # Get project info
            cursor.execute("""
                SELECT * FROM projects WHERE id = %s
            """, (project_id,))
            
            project = cursor.fetchone()
            if not project:
                return None
            
            # Get all stages for this project
            cursor.execute("""
                SELECT * FROM stages 
                WHERE project_id = %s 
                ORDER BY stage_number
            """, (project_id,))
            
            stages = cursor.fetchall()
            
            return {
                'project': dict(project),
                'stages': [dict(stage) for stage in stages]
            }
    
    def find_project_by_concept(self, concept):
        """Find project by concept text"""
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT id FROM projects 
                WHERE concept ILIKE %s
                ORDER BY created_at DESC
                LIMIT 1
            """, (f'%{concept}%',))
            
            result = cursor.fetchone()
            return result['id'] if result else None
    
    def get_projects_by_genre(self, genre):
        """Get projects filtered by genre"""
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    p.id, p.name, p.concept, p.primary_genre, p.sub_genres,
                    p.created_at, p.updated_at,
                    COUNT(s.id) as completed_stages
                FROM projects p
                LEFT JOIN stages s ON p.id = s.project_id
                WHERE p.primary_genre = %s OR %s = ANY(p.sub_genres)
                GROUP BY p.id, p.name, p.concept, p.primary_genre, p.sub_genres, p.created_at, p.updated_at
                ORDER BY p.updated_at DESC
            """, (genre, genre))
            
            return cursor.fetchall()