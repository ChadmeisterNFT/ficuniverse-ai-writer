#!/usr/bin/env python3
"""
🌐 Enhanced FicUniverse Web Interface
Complete storytelling platform with natural language, dashboard, and advanced features
"""

import json
import os
import sys
import threading
import time
import subprocess
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlparse
import http.server
import socketserver
from typing import Dict, List, Optional

# Add the project root to the Python path
sys.path.insert(0, str(Path(__file__).parent))

from database import DatabaseManager
from utils import sanitize_filename, validate_api_key

# Import enhanced modules
try:
    from natural_language import NaturalLanguageInterface
    NATURAL_LANGUAGE_AVAILABLE = True
except ImportError:
    NATURAL_LANGUAGE_AVAILABLE = False

try:
    from session_manager import SessionManager
    from character_evolution import CharacterEvolutionTracker
    SESSION_MANAGEMENT_AVAILABLE = True
except ImportError:
    SESSION_MANAGEMENT_AVAILABLE = False

try:
    from multimedia_generator import MultimediaGenerator
    from creative_journey import CreativeJourneyGuide
    MULTIMEDIA_AVAILABLE = True
except ImportError:
    MULTIMEDIA_AVAILABLE = False

class EnhancedStoryHandler(http.server.SimpleHTTPRequestHandler):
    """Enhanced HTTP handler with new features"""
    
    def __init__(self, *args, **kwargs):
        self.db = DatabaseManager()
        self.nl_interface = NaturalLanguageInterface() if NATURAL_LANGUAGE_AVAILABLE else None
        super().__init__(*args, **kwargs)
    
    def send_json_response(self, data):
        """Send JSON response with CORS headers"""
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def send_html_response(self, html_content):
        """Send HTML response"""
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(html_content.encode())
    
    def do_OPTIONS(self):
        """Handle preflight requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path == '/':
            self.serve_main_interface()
        elif path == '/dashboard':
            self.serve_dashboard_redirect()
        elif path == '/api/projects':
            self.handle_projects_api()
        elif path == '/api/universes':
            self.handle_universes_api()
        elif path == '/api/test':
            self.handle_test_api()
        elif path == '/api/sessions':
            query_params = parse_qs(parsed_path.query)
            universe_name = query_params.get('universe', [''])[0]
            self.handle_sessions_api(universe_name)
        elif path.startswith('/api/project/'):
            project_id = path.split('/')[-1]
            self.handle_project_details(project_id)
        elif path.startswith('/api/session/'):
            session_id = path.split('/')[-1]
            query_params = parse_qs(parsed_path.query)
            universe_name = query_params.get('universe', [''])[0]
            self.handle_session_details(universe_name, session_id)
        else:
            self.send_error(404, "Not Found")
    
    def do_POST(self):
        """Handle POST requests"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path == '/api/natural-language':
            self.handle_natural_language_api()
        elif path == '/api/create-project':
            self.handle_create_project_api()
        elif path == '/api/run-stage':
            self.handle_run_stage_api()
        elif path == '/api/create-session':
            self.handle_create_session_api()
        elif path == '/api/load-session':
            self.handle_load_session_api()
        elif path == '/api/save-chapter':
            self.handle_save_chapter_api()
        elif path == '/api/character-voices':
            self.handle_character_voices_api()
        elif path == '/api/generate-multimedia':
            self.handle_multimedia_generation_api()
        elif path == '/api/creative-journey':
            self.handle_creative_journey_api()
        elif path == '/api/journey-templates':
            self.handle_journey_templates_api()
        elif path == '/api/story-structure':
            self.handle_story_structure_api()
        else:
            self.send_error(404, "Not Found")
    
    def serve_main_interface(self):
        """Serve the enhanced main interface"""
        html_content = self.get_enhanced_html()
        self.send_html_response(html_content)
    
    def serve_dashboard_redirect(self):
        """Redirect to Streamlit dashboard"""
        redirect_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Redirecting to Dashboard...</title>
            <meta http-equiv="refresh" content="2;url=http://localhost:8501">
        </head>
        <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
            <h2>🚀 Launching FicUniverse Dashboard...</h2>
            <p>You will be redirected to the Streamlit dashboard automatically.</p>
            <p>If you're not redirected, <a href="http://localhost:8501">click here</a>.</p>
            <script>
                // Try to launch Streamlit dashboard
                fetch('/api/launch-dashboard', {method: 'POST'})
                    .then(() => console.log('Dashboard launch requested'))
                    .catch(err => console.log('Dashboard may already be running'));
            </script>
        </body>
        </html>
        """
        self.send_html_response(redirect_html)
    
    def handle_natural_language_api(self):
        """Handle natural language processing"""
        if not NATURAL_LANGUAGE_AVAILABLE:
            self.send_json_response({'error': 'Natural language processing not available'})
            return
        
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            prompt = data.get('prompt', '')
            if not prompt:
                self.send_json_response({'error': 'No prompt provided'})
                return
            
            # Process with natural language interface
            config = self.nl_interface.process_user_prompt(prompt)
            
            self.send_json_response({
                'success': True,
                'config': config,
                'message': 'Natural language prompt processed successfully'
            })
            
        except Exception as e:
            self.send_json_response({'error': f'Error processing prompt: {str(e)}'})
    
    def handle_create_project_api(self):
        """Handle project creation"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            # Validate required fields
            required_fields = ['universe_name', 'genre', 'concept']
            for field in required_fields:
                if not data.get(field):
                    self.send_json_response({'error': f'Missing required field: {field}'})
                    return
            
            # Create project in database
            project_id = self.db.create_project(
                universe_name=data['universe_name'],
                book_title=data.get('book_title', ''),
                genre=data['genre'],
                subgenres=data.get('subgenres', []),
                concept=data['concept'],
                word_count_goal=data.get('word_count_goal', 50000),
                themes=data.get('themes', []),
                tone=data.get('tone', 'balanced')
            )
            
            self.send_json_response({
                'success': True,
                'project_id': project_id,
                'message': 'Project created successfully'
            })
            
        except Exception as e:
            self.send_json_response({'error': f'Error creating project: {str(e)}'})
    
    def handle_run_stage_api(self):
        """Handle stage execution"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            project_id = data.get('project_id')
            stage = data.get('stage')
            
            if not project_id or not stage:
                self.send_json_response({'error': 'Missing project_id or stage'})
                return
            
            # Start stage execution in background
            threading.Thread(
                target=self.execute_stage_background,
                args=(project_id, stage)
            ).start()
            
            self.send_json_response({
                'success': True,
                'message': f'Stage {stage} execution started'
            })
            
        except Exception as e:
            self.send_json_response({'error': f'Error starting stage: {str(e)}'})
    
    def handle_projects_api(self):
        """Handle projects listing"""
        try:
            projects = self.db.get_all_projects()
            self.send_json_response({
                'success': True,
                'projects': projects
            })
        except Exception as e:
            self.send_json_response({'error': f'Error fetching projects: {str(e)}'})
    
    def handle_universes_api(self):
        """Handle available universes for dashboard"""
        try:
            projects_dir = Path("projects")
            universes = []
            
            if projects_dir.exists():
                for item in projects_dir.iterdir():
                    if item.is_dir():
                        universes.append({
                            'name': item.name,
                            'has_memory': (item / "memory.json").exists(),
                            'has_themes': (item / "theme_scores.json").exists(),
                            'has_relationships': (item / "character_relationships.json").exists(),
                            'has_timeline': (item / "timeline.txt").exists()
                        })
            
            self.send_json_response({
                'success': True,
                'universes': universes
            })
            
        except Exception as e:
            self.send_json_response({'error': f'Error fetching universes: {str(e)}'})
    
    def handle_test_api(self):
        """Handle regression testing"""
        try:
            # Run tests
            result = subprocess.run([
                sys.executable, '-c', 
                'from test_braintrust import run_consistency_tests; exit(0 if run_consistency_tests() else 1)'
            ], capture_output=True, text=True, timeout=60)
            
            self.send_json_response({
                'success': result.returncode == 0,
                'output': result.stdout,
                'error': result.stderr if result.stderr else None,
                'message': 'Tests passed' if result.returncode == 0 else 'Tests failed'
            })
            
        except subprocess.TimeoutExpired:
            self.send_json_response({'error': 'Tests timed out'})
        except Exception as e:
            self.send_json_response({'error': f'Error running tests: {str(e)}'})
    
    def handle_sessions_api(self, universe_name: str):
        """Handle sessions listing for a universe"""
        if not SESSION_MANAGEMENT_AVAILABLE:
            self.send_json_response({'error': 'Session management not available'})
            return
        
        try:
            if not universe_name:
                self.send_json_response({'error': 'Universe name required'})
                return
            
            session_manager = SessionManager(universe_name)
            sessions = session_manager.get_available_sessions()
            
            self.send_json_response({
                'success': True,
                'universe_name': universe_name,
                'sessions': sessions
            })
            
        except Exception as e:
            self.send_json_response({'error': f'Error fetching sessions: {str(e)}'})
    
    def handle_session_details(self, universe_name: str, session_id: str):
        """Handle session details"""
        if not SESSION_MANAGEMENT_AVAILABLE:
            self.send_json_response({'error': 'Session management not available'})
            return
        
        try:
            session_manager = SessionManager(universe_name)
            session_summary = session_manager.export_session_summary(session_id)
            
            if session_summary:
                self.send_json_response({
                    'success': True,
                    'session': session_summary
                })
            else:
                self.send_json_response({'error': 'Session not found'})
                
        except Exception as e:
            self.send_json_response({'error': f'Error fetching session: {str(e)}'})
    
    def handle_create_session_api(self):
        """Handle session creation"""
        if not SESSION_MANAGEMENT_AVAILABLE:
            self.send_json_response({'error': 'Session management not available'})
            return
        
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            universe_name = data.get('universe_name')
            if not universe_name:
                self.send_json_response({'error': 'Universe name required'})
                return
            
            session_manager = SessionManager(universe_name)
            session_id = session_manager.create_new_session(data)
            
            self.send_json_response({
                'success': True,
                'session_id': session_id,
                'message': 'Session created successfully'
            })
            
        except Exception as e:
            self.send_json_response({'error': f'Error creating session: {str(e)}'})
    
    def handle_load_session_api(self):
        """Handle session loading"""
        if not SESSION_MANAGEMENT_AVAILABLE:
            self.send_json_response({'error': 'Session management not available'})
            return
        
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            universe_name = data.get('universe_name')
            session_id = data.get('session_id')
            
            if not universe_name or not session_id:
                self.send_json_response({'error': 'Universe name and session ID required'})
                return
            
            session_manager = SessionManager(universe_name)
            session = session_manager.load_session(session_id)
            
            if session:
                session_summary = session_manager.export_session_summary(session_id)
                self.send_json_response({
                    'success': True,
                    'session': session_summary,
                    'message': 'Session loaded successfully'
                })
            else:
                self.send_json_response({'error': 'Session not found'})
                
        except Exception as e:
            self.send_json_response({'error': f'Error loading session: {str(e)}'})
    
    def handle_save_chapter_api(self):
        """Handle chapter saving to session"""
        if not SESSION_MANAGEMENT_AVAILABLE:
            self.send_json_response({'error': 'Session management not available'})
            return
        
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            universe_name = data.get('universe_name')
            session_id = data.get('session_id')
            chapter_data = data.get('chapter_data', {})
            
            if not universe_name or not session_id:
                self.send_json_response({'error': 'Universe name and session ID required'})
                return
            
            session_manager = SessionManager(universe_name)
            success = session_manager.add_chapter_to_session(session_id, chapter_data)
            
            if success:
                self.send_json_response({
                    'success': True,
                    'message': 'Chapter saved to session'
                })
            else:
                self.send_json_response({'error': 'Failed to save chapter'})
                
        except Exception as e:
            self.send_json_response({'error': f'Error saving chapter: {str(e)}'})
    
    def handle_character_voices_api(self):
        """Handle character voice profiles"""
        if not SESSION_MANAGEMENT_AVAILABLE:
            self.send_json_response({'error': 'Character management not available'})
            return
        
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            universe_name = data.get('universe_name')
            action = data.get('action', 'get')  # get, set, validate
            
            if not universe_name:
                self.send_json_response({'error': 'Universe name required'})
                return
            
            char_tracker = CharacterEvolutionTracker(universe_name)
            
            if action == 'get':
                character_data = char_tracker.export_character_data()
                self.send_json_response({
                    'success': True,
                    'character_data': character_data
                })
            
            elif action == 'set':
                character_name = data.get('character_name')
                voice_profile = data.get('voice_profile', {})
                
                if not character_name:
                    self.send_json_response({'error': 'Character name required'})
                    return
                
                success = char_tracker.add_character_voice_profile(character_name, voice_profile)
                self.send_json_response({
                    'success': success,
                    'message': 'Character voice profile updated' if success else 'Failed to update profile'
                })
            
            elif action == 'validate':
                character_name = data.get('character_name')
                dialogue_text = data.get('dialogue_text', '')
                
                if not character_name:
                    self.send_json_response({'error': 'Character name required'})
                    return
                
                inconsistencies = char_tracker.detect_voice_inconsistencies(character_name, dialogue_text)
                self.send_json_response({
                    'success': True,
                    'character_name': character_name,
                    'inconsistencies': inconsistencies,
                    'is_consistent': len(inconsistencies) == 0
                })
            
            else:
                self.send_json_response({'error': 'Invalid action'})
                
        except Exception as e:
            self.send_json_response({'error': f'Error handling character voices: {str(e)}'})
    
    def handle_multimedia_generation_api(self):
        """Handle multimedia generation requests"""
        if not MULTIMEDIA_AVAILABLE:
            self.send_json_response({'error': 'Multimedia generation not available'})
            return
        
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            universe_name = data.get('universe_name')
            content_type = data.get('type')  # 'chapter_art', 'character_portrait', 'narration'
            
            if not universe_name or not content_type:
                self.send_json_response({'error': 'Universe name and content type required'})
                return
            
            generator = MultimediaGenerator(universe_name)
            
            if content_type == 'chapter_art':
                result = generator.generate_chapter_art(
                    chapter_number=data.get('chapter_number', 1),
                    scene_description=data.get('scene_description', ''),
                    style=data.get('style', 'cinematic'),
                    engine=data.get('engine', 'auto')
                )
            
            elif content_type == 'character_portrait':
                result = generator.generate_character_portrait(
                    character_name=data.get('character_name', ''),
                    character_description=data.get('character_description', ''),
                    style=data.get('style', 'portrait'),
                    engine=data.get('engine', 'auto')
                )
            
            elif content_type == 'narration':
                result = generator.generate_narration_script(
                    chapter_number=data.get('chapter_number', 1),
                    chapter_text=data.get('chapter_text', ''),
                    voice_style=data.get('voice_style', 'neutral')
                )
            
            else:
                self.send_json_response({'error': 'Invalid content type'})
                return
            
            self.send_json_response({
                'success': result.get('success', False),
                'result': result,
                'message': 'Multimedia content generated' if result.get('success') else 'Generation failed'
            })
            
        except Exception as e:
            self.send_json_response({'error': f'Error generating multimedia: {str(e)}'})
    
    def handle_creative_journey_api(self):
        """Handle creative journey requests"""
        if not MULTIMEDIA_AVAILABLE:
            self.send_json_response({'error': 'Creative journey not available'})
            return
        
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            action = data.get('action', 'create')
            universe_name = data.get('universe_name')
            
            guide = CreativeJourneyGuide()
            
            if action == 'create':
                # For web interface, we'll create a simplified journey
                journey_data = {
                    "universe_name": data.get('universe_name', 'My_Universe'),
                    "book_title": data.get('book_title', 'Untitled Story'),
                    "genre": data.get('genre', 'fantasy'),
                    "themes": data.get('themes', []),
                    "tone": data.get('tone', 'balanced'),
                    "style_instruction": data.get('style_instruction', 'engaging'),
                    "word_count_goal": data.get('word_count_goal', 50000),
                    "template_used": data.get('template_used'),
                    "created_at": datetime.now().isoformat(),
                    "journey_version": "1.0"
                }
                
                # Save journey data
                project_dir = Path("projects") / journey_data["universe_name"]
                project_dir.mkdir(parents=True, exist_ok=True)
                
                journey_file = project_dir / "creative_journey.json"
                with open(journey_file, 'w', encoding='utf-8') as f:
                    json.dump(journey_data, f, indent=2, ensure_ascii=False)
                
                self.send_json_response({
                    'success': True,
                    'journey_data': journey_data,
                    'message': 'Creative journey created successfully'
                })
            
            elif action == 'load':
                if not universe_name:
                    self.send_json_response({'error': 'Universe name required'})
                    return
                
                journey_data = guide.load_creative_journey(universe_name)
                if journey_data:
                    self.send_json_response({
                        'success': True,
                        'journey_data': journey_data
                    })
                else:
                    self.send_json_response({'error': 'No creative journey found'})
            
            else:
                self.send_json_response({'error': 'Invalid action'})
                
        except Exception as e:
            self.send_json_response({'error': f'Error handling creative journey: {str(e)}'})
    
    def handle_story_structure_api(self):
        """Handle story structure tracking"""
        try:
            if self.command == 'GET':
                # Get structure for a universe
                query_components = self.path.split('/')
                if len(query_components) > 3:
                    universe_name = query_components[-1]
                else:
                    universe_name = self.headers.get('Universe-Name', '')
                
                if not universe_name:
                    self.send_json_response({'error': 'Universe name required'})
                    return
                
                from story_templates import StoryStructureTracker
                tracker = StoryStructureTracker(universe_name)
                structure_data = tracker.get_progress_summary()
                
                self.send_json_response({
                    'success': True,
                    'structure': structure_data
                })
            
            elif self.command == 'POST':
                # Create or update structure
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data.decode('utf-8'))
                
                universe_name = data.get('universe_name')
                template_id = data.get('template_id')
                action = data.get('action', 'initialize')
                
                if not universe_name:
                    self.send_json_response({'error': 'Universe name required'})
                    return
                
                from story_templates import StoryTemplates, StoryStructureTracker
                template_manager = StoryTemplates()
                tracker = StoryStructureTracker(universe_name)
                
                if action == 'initialize' and template_id:
                    template_data = template_manager.get_template(template_id)
                    if template_data:
                        success = tracker.initialize_structure(template_id, template_data)
                        self.send_json_response({
                            'success': success,
                            'message': 'Story structure initialized' if success else 'Failed to initialize'
                        })
                    else:
                        self.send_json_response({'error': 'Template not found'})
                
                elif action == 'update_beat':
                    beat_name = data.get('beat_name')
                    completed = data.get('completed', True)
                    chapter_ref = data.get('chapter_ref', '')
                    notes = data.get('notes', '')
                    
                    if beat_name:
                        success = tracker.update_beat_progress(beat_name, completed, chapter_ref, notes)
                        self.send_json_response({
                            'success': success,
                            'message': 'Beat progress updated' if success else 'Failed to update'
                        })
                    else:
                        self.send_json_response({'error': 'Beat name required'})
                
                else:
                    self.send_json_response({'error': f'Unknown action: {action}'})
            
        except Exception as e:
            self.send_json_response({'error': f'Error handling story structure: {str(e)}'})
    
    def handle_journey_templates_api(self):
        """Handle journey templates requests"""
        try:
            from story_templates import StoryTemplates
            template_manager = StoryTemplates()
            
            # Get comprehensive template list with beats
            templates_data = template_manager.get_all_templates()
            template_list = []
            
            for template_id, template_data in templates_data.items():
                template_list.append({
                    'id': template_id,
                    'name': template_data['name'],
                    'description': template_data['description'],
                    'genre': template_data['genre'],
                    'themes': template_data['themes'],
                    'tone': template_data['tone'],
                    'suggested_length': template_data['suggested_length'],
                    'beat_count': len(template_data['beats']),
                    'beats': template_data['beats']
                })
            
            self.send_json_response({
                'success': True,
                'templates': template_list,
                'total_templates': len(template_list)
            })
            
        except Exception as e:
            print(f"Template API Error: {e}")  # Debug logging
            self.send_json_response({'error': f'Error fetching templates: {str(e)}'})
    
    def handle_project_details(self, project_id):
        """Handle project details"""
        try:
            project = self.db.get_project(project_id)
            if project:
                self.send_json_response({
                    'success': True,
                    'project': project
                })
            else:
                self.send_json_response({'error': 'Project not found'})
        except Exception as e:
            self.send_json_response({'error': f'Error fetching project: {str(e)}'})
    
    def execute_stage_background(self, project_id, stage):
        """Execute stage in background thread"""
        try:
            # Get project details
            project = self.db.get_project(project_id)
            if not project:
                return
            
            # Update status
            self.db.update_project_status(project_id, f'running_stage_{stage}')
            
            # Run stage using CLI
            result = subprocess.run([
                sys.executable, 'main.py', '--stage', str(stage)
            ], capture_output=True, text=True, timeout=1800)  # 30 minute timeout
            
            # Update project with results
            if result.returncode == 0:
                self.db.update_project_status(project_id, f'stage_{stage}_complete')
                # Save outputs if available
                # This would need to be expanded to save actual results
            else:
                self.db.update_project_status(project_id, f'stage_{stage}_failed')
                
        except Exception as e:
            self.db.update_project_status(project_id, f'stage_{stage}_error')
            print(f"Stage execution error: {e}")
    
    def get_enhanced_html(self):
        """Get the enhanced HTML interface"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🌐 FicUniverse - Enhanced Storytelling Platform</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }
        
        .header h1 {
            font-size: 3em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .header p {
            font-size: 1.2em;
            opacity: 0.9;
        }
        
        .main-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .panel {
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 15px 35px rgba(0,0,0,0.1);
            transition: transform 0.3s ease;
        }
        
        .panel:hover {
            transform: translateY(-5px);
        }
        
        .panel h2 {
            color: #2d3748;
            margin-bottom: 20px;
            font-size: 1.5em;
            border-bottom: 3px solid #4299e1;
            padding-bottom: 10px;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: #4a5568;
        }
        
        .form-group input,
        .form-group textarea,
        .form-group select {
            width: 100%;
            padding: 12px;
            border: 2px solid #e2e8f0;
            border-radius: 8px;
            font-size: 16px;
            transition: all 0.3s ease;
        }
        
        .form-group input:focus,
        .form-group textarea:focus,
        .form-group select:focus {
            outline: none;
            border-color: #4299e1;
            box-shadow: 0 0 0 3px rgba(66, 153, 225, 0.1);
        }
        
        .btn {
            background: linear-gradient(135deg, #4299e1, #3182ce);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            margin: 5px;
        }
        
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(66, 153, 225, 0.3);
        }
        
        .btn-secondary {
            background: linear-gradient(135deg, #48bb78, #38a169);
        }
        
        .btn-danger {
            background: linear-gradient(135deg, #f56565, #e53e3e);
        }
        
        .btn-warning {
            background: linear-gradient(135deg, #ed8936, #dd6b20);
        }
        
        .natural-language-section {
            background: linear-gradient(135deg, #f7fafc, #edf2f7);
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
            border-left: 5px solid #48bb78;
        }
        
        .feature-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-top: 30px;
        }
        
        .feature-card {
            background: white;
            border-radius: 12px;
            padding: 25px;
            text-align: center;
            box-shadow: 0 10px 25px rgba(0,0,0,0.1);
            transition: all 0.3s ease;
        }
        
        .feature-card:hover {
            transform: translateY(-8px);
            box-shadow: 0 20px 40px rgba(0,0,0,0.15);
        }
        
        .feature-icon {
            font-size: 3em;
            margin-bottom: 15px;
        }
        
        .status-indicator {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
        }
        
        .status-success { background: #c6f6d5; color: #22543d; }
        .status-warning { background: #feebc8; color: #744210; }
        .status-error { background: #fed7d7; color: #742a2a; }
        
        .results-section {
            background: #f8f9fa;
            border-radius: 12px;
            padding: 20px;
            margin-top: 20px;
            max-height: 400px;
            overflow-y: auto;
        }
        
        .projects-list {
            max-height: 300px;
            overflow-y: auto;
        }
        
        .project-item {
            background: #f7fafc;
            padding: 15px;
            margin: 10px 0;
            border-radius: 8px;
            border-left: 4px solid #4299e1;
        }
        
        .tabs {
            display: flex;
            margin-bottom: 20px;
            background: #f1f5f9;
            border-radius: 8px;
            padding: 4px;
        }
        
        .tab {
            flex: 1;
            text-align: center;
            padding: 12px;
            background: none;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-weight: 600;
            transition: all 0.3s ease;
        }
        
        .tab.active {
            background: white;
            color: #4299e1;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .tab-content {
            display: none;
        }
        
        .tab-content.active {
            display: block;
        }
        
        @media (max-width: 768px) {
            .main-grid {
                grid-template-columns: 1fr;
            }
            
            .feature-grid {
                grid-template-columns: 1fr;
            }
        }
        
        .tab-descriptions {
            background: #f8f9fa;
            padding: 20px;
            margin: 20px 0;
            border-radius: 10px;
            border: 1px solid #e9ecef;
        }
        
        .description-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }
        
        .description-card {
            background: white;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #007bff;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .template-info {
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 8px;
            padding: 20px;
            margin: 15px 0;
        }
        
        .template-stats {
            display: flex;
            gap: 15px;
            margin: 10px 0;
            flex-wrap: wrap;
        }
        
        .template-stats .stat {
            background: white;
            padding: 8px 12px;
            border-radius: 5px;
            border: 1px solid #ddd;
            font-size: 0.9em;
        }
        
        .template-themes {
            margin: 15px 0;
            padding: 10px;
            background: white;
            border-radius: 5px;
            border-left: 4px solid #007bff;
        }
        
        .beat-tracker {
            margin: 20px 0;
            padding: 15px;
            background: #fff;
            border-radius: 8px;
            border: 1px solid #ddd;
        }
        
        .beat-item {
            background: #f8f9fa;
            margin: 8px 0;
            padding: 12px;
            border-radius: 6px;
            border-left: 4px solid #28a745;
        }
        
        .beat-header {
            display: flex;
            justify-content: space-between;
            font-weight: bold;
            margin-bottom: 5px;
        }
        
        .beat-number {
            color: #007bff;
            font-size: 0.9em;
        }
        
        .beat-description {
            font-size: 0.9em;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🌐 FicUniverse</h1>
            <p>Enhanced AI-Powered Storytelling Platform with 4D Structure</p>
        </div>
        
        <div class="main-grid">
            <!-- Left Panel: Project Creation -->
            <div class="panel">
                <h2>🚀 Create New Story</h2>
                
                <div class="tab-descriptions">
                    <h3>🌐 FicUniverse Platform Guide</h3>
                    <div class="description-grid">
                        <div class="description-card">
                            <strong>📝 Manual Setup:</strong> Traditional story creation form with detailed configuration options for universe, characters, and story elements.
                        </div>
                        <div class="description-card">
                            <strong>🗣️ Natural Language:</strong> AI-powered story interpretation - describe your story idea in plain English and let AI configure the parameters.
                        </div>
                        <div class="description-card">
                            <strong>💾 Sessions:</strong> Project management hub to browse, load, and manage your writing sessions and story projects.
                        </div>
                        <div class="description-card">
                            <strong>💡 Creative Journey:</strong> Guided storytelling with professional templates (Noir, Sci-Fi, Fantasy, etc.) and step-by-step story building.
                        </div>
                        <div class="description-card">
                            <strong>🎨 Multimedia:</strong> Generate chapter artwork, character portraits, and narration scripts to enhance your stories with visual and audio content.
                        </div>
                    </div>
                </div>
                
                <div class="tabs">
                    <button class="tab active" onclick="switchTab('manual')">📝 Manual Setup</button>
                    <button class="tab" onclick="switchTab('natural')">🗣️ Natural Language</button>
                    <button class="tab" onclick="switchTab('sessions')">💾 Sessions</button>
                    <button class="tab" onclick="switchTab('creative-journey')">💡 Creative Journey</button>
                    <button class="tab" onclick="switchTab('multimedia')">🎨 Multimedia</button>
                </div>
                
                <!-- Manual Setup Tab -->
                <div id="manual" class="tab-content active">
                    <form id="manualForm">
                        <div class="form-group">
                            <label for="universe_name">Universe Name</label>
                            <input type="text" id="universe_name" name="universe_name" placeholder="e.g., Eclipse War, Mystic Realms" required>
                        </div>
                        
                        <div class="form-group">
                            <label for="book_title">Book Title (Optional)</label>
                            <input type="text" id="book_title" name="book_title" placeholder="Leave blank for auto-generation">
                        </div>
                        
                        <div class="form-group">
                            <label for="genre">Primary Genre</label>
                            <select id="genre" name="genre" required>
                                <option value="">Select Genre</option>
                                <option value="fantasy">Fantasy</option>
                                <option value="sci-fi">Science Fiction</option>
                                <option value="mystery">Mystery</option>
                                <option value="romance">Romance</option>
                                <option value="thriller">Thriller</option>
                                <option value="horror">Horror</option>
                                <option value="historical">Historical Fiction</option>
                                <option value="contemporary">Contemporary</option>
                                <option value="literary">Literary Fiction</option>
                            </select>
                        </div>
                        
                        <div class="form-group">
                            <label for="concept">Story Concept</label>
                            <textarea id="concept" name="concept" rows="3" placeholder="Describe your story concept..." required></textarea>
                        </div>
                        
                        <div class="form-group">
                            <label for="themes">Themes (comma-separated)</label>
                            <input type="text" id="themes" name="themes" placeholder="e.g., redemption, survival, identity">
                        </div>
                        
                        <div class="form-group">
                            <label for="tone">Book Tone</label>
                            <select id="tone" name="tone">
                                <option value="balanced">Balanced</option>
                                <option value="dark">Dark</option>
                                <option value="hopeful">Hopeful</option>
                                <option value="mysterious">Mysterious</option>
                                <option value="humorous">Humorous</option>
                            </select>
                        </div>
                        
                        <div class="form-group">
                            <label for="word_count">Target Word Count</label>
                            <input type="number" id="word_count" name="word_count" value="50000" min="1000">
                        </div>
                        
                        <button type="submit" class="btn">Create Project</button>
                    </form>
                </div>
                
                <!-- Natural Language Tab -->
                <div id="natural" class="tab-content">
                    <div class="natural-language-section">
                        <h3>🗣️ Describe Your Story</h3>
                        <p>Tell us about your story in natural language and we'll extract the parameters automatically.</p>
                        
                        <div class="form-group">
                            <label for="nl_prompt">Story Description</label>
                            <textarea id="nl_prompt" rows="4" placeholder="e.g., I want a slow-burn sci-fi romance about political betrayal on a terraformed moon"></textarea>
                        </div>
                        
                        <button type="button" class="btn btn-secondary" onclick="processNaturalLanguage()">Process Description</button>
                        
                        <div id="nl_results" class="results-section" style="display: none;">
                            <h4>Extracted Parameters:</h4>
                            <div id="nl_params"></div>
                            <button type="button" class="btn" onclick="useNLParams()">Use These Parameters</button>
                        </div>
                    </div>
                </div>
                
                <!-- Session Management Tab -->
                <div id="sessions" class="tab-content">
                    <div class="natural-language-section">
                        <h3>🔄 Session Management</h3>
                        <p>Resume existing writing sessions or manage your story projects.</p>
                        
                        <div class="form-group">
                            <label for="session_universe">Universe Name</label>
                            <input type="text" id="session_universe" placeholder="Enter universe name to find sessions">
                            <button type="button" class="btn btn-secondary" onclick="loadSessions()">Load Sessions</button>
                        </div>
                        
                        <div id="sessions_list" class="results-section" style="display: none;">
                            <h4>Available Sessions:</h4>
                            <div id="sessions_content"></div>
                        </div>
                        
                        <div class="form-group">
                            <h4>🎭 Character Voice Profiles</h4>
                            <div class="form-group">
                                <label for="char_name">Character Name</label>
                                <input type="text" id="char_name" placeholder="e.g., Aria, Rex">
                            </div>
                            <div class="form-group">
                                <label for="char_style">Speaking Style</label>
                                <input type="text" id="char_style" placeholder="e.g., thoughtful, sarcastic, formal">
                            </div>
                            <div class="form-group">
                                <label for="char_patterns">Speech Patterns</label>
                                <input type="text" id="char_patterns" placeholder="e.g., uses metaphors, asks questions">
                            </div>
                            <div class="form-group">
                                <label for="char_notes">Voice Notes</label>
                                <textarea id="char_notes" rows="2" placeholder="Additional voice characteristics..."></textarea>
                            </div>
                            <button type="button" class="btn" onclick="saveCharacterVoice()">Save Character Voice</button>
                            
                            <h4 style="margin-top: 20px;">📝 Dialogue Validation</h4>
                            <div class="form-group">
                                <label for="dialogue_text">Test Dialogue</label>
                                <textarea id="dialogue_text" rows="3" placeholder="Enter dialogue to validate..."></textarea>
                            </div>
                            <button type="button" class="btn btn-warning" onclick="validateDialogue()">Validate Voice Consistency</button>
                            <div id="dialogue_results" class="results-section" style="display: none;"></div>
                        </div>
                    </div>
                </div>
                
                <!-- Creative Journey Tab -->
                <div id="creative-journey" class="tab-content">
                    <div class="natural-language-section">
                        <h3>💡 Creative Journey Mode</h3>
                        <p>Guided storytelling assistant to build your story step by step.</p>
                        
                        <div class="form-group">
                            <h4>📚 Choose Your Story Path</h4>
                            <select id="journey_mode" onchange="updateJourneyMode()">
                                <option value="">Select your approach...</option>
                                <option value="template">Professional Story Structure Templates</option>
                                <option value="custom">Custom Story Builder</option>
                                <option value="quick">Quick Start Mode</option>
                            </select>
                        </div>
                        
                        <div id="template_selection" style="display: block;">
                            <h4>🎯 Professional Story Structures</h4>
                            <p>Choose from 6 proven storytelling frameworks used by professional writers worldwide.</p>
                            
                            <div class="form-group">
                                <select id="story_template" onchange="updateTemplateInfo()">
                                    <option value="">Choose your story structure...</option>
                                    <option value="heros_journey">The Hero Journey - Epic transformation (12 beats)</option>
                                    <option value="three_act">Three-Act Structure - Classic screenplay format (9 beats)</option>
                                    <option value="pixar_formula">Pixar Story Formula - Emotional storytelling (7 beats)</option>
                                    <option value="story_circle">Dan Harmon Story Circle - Character-driven change (8 beats)</option>
                                    <option value="before_after">Before/After Arc - Transformation focused (8 beats)</option>
                                    <option value="what_if">What If Scenario - Speculative exploration (7 beats)</option>
                                </select>
                            </div>
                            
                            <div id="template_description" class="template-info" style="display: none;">
                                <div class="template-details">
                                    <h4 id="template_name"></h4>
                                    <p id="template_desc"></p>
                                    <div class="template-stats">
                                        <span class="stat"><strong>Genre:</strong> <span id="template_genre"></span></span>
                                        <span class="stat"><strong>Length:</strong> <span id="template_length"></span> words</span>
                                        <span class="stat"><strong>Story Beats:</strong> <span id="template_beats"></span></span>
                                    </div>
                                    <div class="template-themes">
                                        <strong>Key Themes:</strong> <span id="template_themes"></span>
                                    </div>
                                </div>
                            </div>
                            
                            <div id="beat_progress" class="beat-tracker" style="display: none;">
                                <h5>📖 Story Structure Beats</h5>
                                <div id="beat_list"></div>
                                <button type="button" class="btn btn-success" onclick="initializeStoryStructure()">Initialize Structure Tracking</button>
                            </div>
                        </div>
                        
                        <div class="form-group">
                            <h4>✨ Story Foundation</h4>
                            <div class="form-group">
                                <label for="journey_universe">Universe Name</label>
                                <input type="text" id="journey_universe" placeholder="My Amazing Universe">
                            </div>
                            <div class="form-group">
                                <label for="journey_title">Book/Story Title</label>
                                <input type="text" id="journey_title" placeholder="The Chronicles of...">
                            </div>
                            <div class="form-group">
                                <label for="journey_genre">Genre</label>
                                <select id="journey_genre">
                                    <option value="fantasy">Fantasy</option>
                                    <option value="science fiction">Science Fiction</option>
                                    <option value="mystery">Mystery</option>
                                    <option value="romance">Romance</option>
                                    <option value="thriller">Thriller</option>
                                    <option value="historical">Historical</option>
                                    <option value="contemporary">Contemporary</option>
                                    <option value="steampunk">Steampunk</option>
                                </select>
                            </div>
                            <div class="form-group">
                                <label for="journey_themes">Themes (comma-separated)</label>
                                <input type="text" id="journey_themes" placeholder="heroism, sacrifice, love, redemption">
                            </div>
                            <div class="form-group">
                                <label for="journey_tone">Tone</label>
                                <input type="text" id="journey_tone" placeholder="epic, mysterious, romantic, dark">
                            </div>
                            <div class="form-group">
                                <label for="journey_word_count">Target Word Count</label>
                                <input type="number" id="journey_word_count" value="50000" min="5000" max="500000">
                            </div>
                            
                            <button type="button" class="btn" onclick="createCreativeJourney()">Create Story Foundation</button>
                        </div>
                        
                        <div id="journey_results" class="results-section" style="display: none;">
                            <h4>🚀 Your Creative Journey</h4>
                            <div id="journey_content"></div>
                            <button type="button" class="btn btn-secondary" onclick="proceedToStoryGeneration()">Proceed to Story Generation</button>
                        </div>
                    </div>
                </div>
                
                <!-- Multimedia Tab -->
                <div id="multimedia" class="tab-content">
                    <div class="natural-language-section">
                        <h3>🎨 Multimedia Generation</h3>
                        <p>Generate visuals and audio content for your story chapters and characters.</p>
                        
                        <div class="form-group">
                            <label for="mm_universe">Universe Name</label>
                            <input type="text" id="mm_universe" placeholder="Enter universe name">
                        </div>
                        
                        <div class="tabs" style="margin: 20px 0;">
                            <button class="tab active" onclick="switchMultimediaTab('chapter-art')">Chapter Art</button>
                            <button class="tab" onclick="switchMultimediaTab('character-portraits')">Character Portraits</button>
                            <button class="tab" onclick="switchMultimediaTab('narration')">Narration</button>
                        </div>
                        
                        <!-- Chapter Art Generation -->
                        <div id="chapter-art" class="multimedia-content" style="display: block;">
                            <h4>🖼️ Chapter Artwork</h4>
                            <div class="form-group">
                                <label for="art_chapter">Chapter Number</label>
                                <input type="number" id="art_chapter" value="1" min="1">
                            </div>
                            <div class="form-group">
                                <label for="art_description">Scene Description</label>
                                <textarea id="art_description" rows="4" placeholder="Describe the key scene, setting, or moment you want illustrated..."></textarea>
                            </div>
                            <div class="form-group">
                                <label for="art_style">Art Style</label>
                                <select id="art_style">
                                    <option value="cinematic">Cinematic</option>
                                    <option value="illustration">Book Illustration</option>
                                    <option value="concept_art">Concept Art</option>
                                    <option value="watercolor">Watercolor</option>
                                    <option value="digital_art">Digital Art</option>
                                </select>
                            </div>
                            <div class="form-group">
                                <label for="art_engine">Generation Engine</label>
                                <select id="art_engine">
                                    <option value="auto">Auto (Best Available)</option>
                                    <option value="dalle">DALL-E 3</option>
                                    <option value="stability">Stability AI</option>
                                    <option value="chatgpt_description">Text Description</option>
                                </select>
                            </div>
                            <button type="button" class="btn" onclick="generateChapterArt()">Generate Chapter Art</button>
                        </div>
                        
                        <!-- Character Portraits -->
                        <div id="character-portraits" class="multimedia-content" style="display: none;">
                            <h4>👤 Character Portraits</h4>
                            <div class="form-group">
                                <label for="char_portrait_name">Character Name</label>
                                <input type="text" id="char_portrait_name" placeholder="Character name">
                            </div>
                            <div class="form-group">
                                <label for="char_portrait_desc">Character Description</label>
                                <textarea id="char_portrait_desc" rows="4" placeholder="Describe the character's appearance, clothing, personality traits..."></textarea>
                            </div>
                            <div class="form-group">
                                <label for="portrait_style">Portrait Style</label>
                                <select id="portrait_style">
                                    <option value="portrait">Classic Portrait</option>
                                    <option value="character_sheet">Character Sheet</option>
                                    <option value="cinematic">Cinematic</option>
                                    <option value="illustration">Book Illustration</option>
                                </select>
                            </div>
                            <button type="button" class="btn" onclick="generateCharacterPortrait()">Generate Character Portrait</button>
                        </div>
                        
                        <!-- Narration -->
                        <div id="narration" class="multimedia-content" style="display: none;">
                            <h4>🎙️ Narration Scripts</h4>
                            <div class="form-group">
                                <label for="narr_chapter">Chapter Number</label>
                                <input type="number" id="narr_chapter" value="1" min="1">
                            </div>
                            <div class="form-group">
                                <label for="narr_text">Chapter Text</label>
                                <textarea id="narr_text" rows="6" placeholder="Paste your chapter text here..."></textarea>
                            </div>
                            <div class="form-group">
                                <label for="voice_style">Voice Style</label>
                                <select id="voice_style">
                                    <option value="neutral">Neutral</option>
                                    <option value="dramatic">Dramatic</option>
                                    <option value="mystical">Mystical</option>
                                    <option value="heroic">Heroic</option>
                                    <option value="intimate">Intimate</option>
                                </select>
                            </div>
                            <button type="button" class="btn" onclick="generateNarration()">Generate Narration Script</button>
                        </div>
                        
                        <div id="multimedia_results" class="results-section" style="display: none;">
                            <h4>🎨 Generated Content</h4>
                            <div id="multimedia_content"></div>
                        </div>
                    </div>
                </div>
                
                <!-- Stage Execution -->
                <div class="form-group" style="margin-top: 30px;">
                    <h3>📚 Execute Stages</h3>
                    <button type="button" class="btn" onclick="runStage(1)">Stage 1: Universe Bible</button>
                    <button type="button" class="btn btn-secondary" onclick="runStage(2)">Stage 2: Story Writing</button>
                    <button type="button" class="btn btn-warning" onclick="runStage(3)">Stage 3: Publishing</button>
                </div>
            </div>
            
            <!-- Right Panel: Results & Management -->
            <div class="panel">
                <h2>📊 Projects & Results</h2>
                
                <div class="projects-list" id="projectsList">
                    <p>Loading projects...</p>
                </div>
                
                <div class="results-section" id="resultsSection" style="display: none;">
                    <h3>Execution Results</h3>
                    <div id="resultsContent"></div>
                </div>
            </div>
        </div>
        
        <!-- Feature Cards -->
        <div class="feature-grid">
            <div class="feature-card">
                <div class="feature-icon">📊</div>
                <h3>Story Dashboard</h3>
                <p>Interactive analytics with theme drift, character relationships, and timeline visualization</p>
                <button class="btn" onclick="openDashboard()">Launch Dashboard</button>
            </div>
            
            <div class="feature-card">
                <div class="feature-icon">🧪</div>
                <h3>Regression Testing</h3>
                <p>Automated consistency testing for braintrust functionality and memory integrity</p>
                <button class="btn btn-warning" onclick="runTests()">Run Tests</button>
            </div>
            
            <div class="feature-card">
                <div class="feature-icon">🗣️</div>
                <h3>Natural Language</h3>
                <p>Convert story descriptions into structured project parameters automatically</p>
                <span class="status-indicator status-success">Available</span>
            </div>
            
            <div class="feature-card">
                <div class="feature-icon">🧬</div>
                <h3>4D Storytelling</h3>
                <p>Advanced memory, theme drift, relationships, and timeline tracking</p>
                <span class="status-indicator status-success">Active</span>
            </div>
            
            <div class="feature-card">
                <div class="feature-icon">🔄</div>
                <h3>Session Management</h3>
                <p>Auto-save/reload sessions with full project state preservation</p>
                <span class="status-indicator status-success">Available</span>
            </div>
            
            <div class="feature-card">
                <div class="feature-icon">🧠</div>
                <h3>Character Evolution</h3>
                <p>Track character development and maintain voice consistency</p>
                <span class="status-indicator status-success">Available</span>
            </div>
            
            <div class="feature-card">
                <div class="feature-icon">🎨</div>
                <h3>Multimedia Generation</h3>
                <p>Generate chapter artwork, character portraits, and narration scripts</p>
                <span class="status-indicator status-success">Available</span>
            </div>
            
            <div class="feature-card">
                <div class="feature-icon">💡</div>
                <h3>Creative Journey Mode</h3>
                <p>Guided storytelling assistant with story templates and custom building</p>
                <span class="status-indicator status-success">Available</span>
            </div>
        </div>
    </div>
    
    <script>
        let currentProjectId = null;
        let nlConfig = null;
        
        // Initialize
        document.addEventListener('DOMContentLoaded', function() {
            loadProjects();
        });
        
        // Tab switching
        function switchTab(tabName) {
            document.querySelectorAll('.tab').forEach(tab => tab.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
            
            document.querySelector(`[onclick="switchTab('${tabName}')"]`).classList.add('active');
            document.getElementById(tabName).classList.add('active');
        }
        
        // Load projects
        function loadProjects() {
            fetch('/api/projects')
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        displayProjects(data.projects);
                    } else {
                        document.getElementById('projectsList').innerHTML = '<p>Error loading projects</p>';
                    }
                })
                .catch(error => {
                    document.getElementById('projectsList').innerHTML = '<p>Error connecting to server</p>';
                });
        }
        
        // Display projects
        function displayProjects(projects) {
            const container = document.getElementById('projectsList');
            
            if (projects.length === 0) {
                container.innerHTML = '<p>No projects found. Create your first story!</p>';
                return;
            }
            
            const html = projects.map(project => `
                <div class="project-item">
                    <h4>${project.universe_name}</h4>
                    <p><strong>Genre:</strong> ${project.genre}</p>
                    <p><strong>Status:</strong> <span class="status-indicator status-${getStatusClass(project.status)}">${project.status}</span></p>
                    <p><strong>Created:</strong> ${new Date(project.created_at).toLocaleDateString()}</p>
                    <button class="btn" style="font-size: 12px; padding: 6px 12px;" onclick="viewProject('${project.id}')">View Details</button>
                </div>
            `).join('');
            
            container.innerHTML = html;
        }
        
        // Get status class for styling
        function getStatusClass(status) {
            if (status.includes('complete')) return 'success';
            if (status.includes('failed') || status.includes('error')) return 'error';
            if (status.includes('running')) return 'warning';
            return 'success';
        }
        
        // Manual form submission
        document.getElementById('manualForm').addEventListener('submit', function(e) {
            e.preventDefault();
            
            const formData = new FormData(e.target);
            const data = {
                universe_name: formData.get('universe_name'),
                book_title: formData.get('book_title'),
                genre: formData.get('genre'),
                concept: formData.get('concept'),
                themes: formData.get('themes').split(',').map(t => t.trim()).filter(t => t),
                tone: formData.get('tone'),
                word_count_goal: parseInt(formData.get('word_count'))
            };
            
            createProject(data);
        });
        
        // Create project
        function createProject(data) {
            fetch('/api/create-project', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            })
            .then(response => response.json())
            .then(result => {
                if (result.success) {
                    currentProjectId = result.project_id;
                    showResults(`Project created successfully! ID: ${result.project_id}`);
                    loadProjects();
                } else {
                    showResults(`Error: ${result.error}`, 'error');
                }
            })
            .catch(error => {
                showResults(`Error: ${error.message}`, 'error');
            });
        }
        
        // Process natural language
        function processNaturalLanguage() {
            const prompt = document.getElementById('nl_prompt').value.trim();
            if (!prompt) {
                alert('Please enter a story description');
                return;
            }
            
            fetch('/api/natural-language', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({prompt})
            })
            .then(response => response.json())
            .then(result => {
                if (result.success) {
                    nlConfig = result.config;
                    displayNLResults(result.config);
                } else {
                    alert(`Error: ${result.error}`);
                }
            })
            .catch(error => {
                alert(`Error: ${error.message}`);
            });
        }
        
        // Display natural language results
        function displayNLResults(config) {
            const html = `
                <p><strong>Universe:</strong> ${config.universe_name}</p>
                <p><strong>Title:</strong> ${config.book_title}</p>
                <p><strong>Genre:</strong> ${config.genre}</p>
                <p><strong>Tone:</strong> ${config.book_tone}</p>
                <p><strong>Themes:</strong> ${config.themes.join(', ')}</p>
                <p><strong>Word Count:</strong> ${config.word_count_goal.toLocaleString()}</p>
                <p><strong>Confidence:</strong> ${(config.confidence_score * 100).toFixed(0)}%</p>
            `;
            
            document.getElementById('nl_params').innerHTML = html;
            document.getElementById('nl_results').style.display = 'block';
        }
        
        // Hardcoded templates for reliable display (fallback if API fails)
        const fallbackTemplates = {
            'heros_journey': {
                name: 'The Hero Journey',
                description: 'A monomyth cycle where a protagonist leaves the known world, undergoes trials, gains wisdom or power, and returns transformed.',
                genre: 'Epic Fantasy/Adventure/Sci-Fi',
                suggested_length: 80000,
                themes: ['Transformation', 'Courage', 'Self-discovery', 'Good vs. Evil', 'Sacrifice'],
                beats: [
                    {name: 'Ordinary World', description: 'Hero normal life before transformation', act: 1},
                    {name: 'Call to Adventure', description: 'The inciting incident that disrupts the ordinary world', act: 1},
                    {name: 'Refusal of the Call', description: 'Hero reluctance or fear to accept the adventure', act: 1},
                    {name: 'Meeting the Mentor', description: 'Wise figure gives advice, magical items, or training', act: 1},
                    {name: 'Crossing the Threshold', description: 'Hero commits to the adventure and enters the special world', act: 2},
                    {name: 'Tests, Allies, and Enemies', description: 'Hero faces challenges and learns the rules of the special world', act: 2},
                    {name: 'Approach to the Inmost Cave', description: 'Hero prepares for the major challenge', act: 2},
                    {name: 'The Ordeal', description: 'Crisis point where hero faces greatest fear', act: 2},
                    {name: 'Reward (Seizing the Sword)', description: 'Hero survives and gains something from the experience', act: 2},
                    {name: 'The Road Back', description: 'Hero begins journey back to ordinary world', act: 3},
                    {name: 'Resurrection', description: 'Final test where hero is purified and transformed', act: 3},
                    {name: 'Return with the Elixir', description: 'Hero returns home transformed and able to help others', act: 3}
                ]
            },
            'three_act': {
                name: 'Three-Act Structure',
                description: 'Classical screenplay-style format with rising action, climax, and resolution.',
                genre: 'Commercial Fiction/Screenplay',
                suggested_length: 70000,
                themes: ['Conflict resolution', 'Character growth', 'Justice', 'Love', 'Redemption'],
                beats: [
                    {name: 'Setup', description: 'Introduce characters, world, and normal situation', act: 1},
                    {name: 'Inciting Incident', description: 'Event that sets the main plot in motion', act: 1},
                    {name: 'Plot Point 1', description: 'Major event that propels protagonist into Act 2', act: 1},
                    {name: 'Rising Action', description: 'Obstacles and complications increase', act: 2},
                    {name: 'Midpoint', description: 'Major revelation or twist that changes everything', act: 2},
                    {name: 'Plot Point 2', description: 'Lowest point that leads to final confrontation', act: 2},
                    {name: 'Climax', description: 'Final confrontation and peak emotional moment', act: 3},
                    {name: 'Falling Action', description: 'Immediate consequences of the climax', act: 3},
                    {name: 'Denouement', description: 'Resolution and new equilibrium', act: 3}
                ]
            },
            'pixar_formula': {
                name: 'Pixar Story Formula',
                description: 'A flexible story skeleton that encourages emotional depth and transformation using "Once upon a time" structure.',
                genre: 'Family/Adventure/Animation-inspired',
                suggested_length: 50000,
                themes: ['Friendship', 'Family', 'Acceptance', 'Growing up', 'Finding your place'],
                beats: [
                    {name: 'Once upon a time', description: 'Establish the world and main character situation', act: 1},
                    {name: 'Every day', description: 'Show the routine or pattern of the character life', act: 1},
                    {name: 'Until one day', description: 'The inciting incident that disrupts the routine', act: 1},
                    {name: 'Because of that (1st)', description: 'First consequence and character initial response', act: 2},
                    {name: 'Because of that (2nd)', description: 'Second consequence that escalates the situation', act: 2},
                    {name: 'Because of that (3rd)', description: 'Third consequence that leads to crisis', act: 2},
                    {name: 'Until finally', description: 'The climactic resolution and character transformation', act: 3}
                ]
            },
            'story_circle': {
                name: 'Dan Harmon Story Circle',
                description: 'Evolution of the Hero Journey focused on internal character change through 8 stages.',
                genre: 'Character-driven/Serialized Fiction',
                suggested_length: 65000,
                themes: ['Personal growth', 'Identity', 'Community', 'Responsibility', 'Self-awareness'],
                beats: [
                    {name: 'You (Comfort Zone)', description: 'Character in familiar environment and role', act: 1},
                    {name: 'Need (Desire/Lack)', description: 'Character becomes aware of what they want or lack', act: 1},
                    {name: 'Go (Unfamiliar Situation)', description: 'Character enters an unfamiliar situation', act: 2},
                    {name: 'Search (Adaptation)', description: 'Character adapts to new challenges and rules', act: 2},
                    {name: 'Find (Discovery)', description: 'Character finds what they thought they wanted', act: 2},
                    {name: 'Take (Heavy Price)', description: 'Character pays a heavy price for what they found', act: 3},
                    {name: 'Return (Familiar Environment)', description: 'Character returns to familiar environment', act: 3},
                    {name: 'Change (Transformed)', description: 'Character is now capable of change in others', act: 3}
                ]
            },
            'before_after': {
                name: 'Before and After Arc',
                description: 'Focuses on transformation across a visible or emotional axis through clear contrast.',
                genre: 'Redemption/Coming-of-age/Dystopian',
                suggested_length: 60000,
                themes: ['Redemption', 'Change', 'Hope', 'Second chances', 'Social justice'],
                beats: [
                    {name: 'Before State', description: 'Establish character or world in initial state', act: 1},
                    {name: 'Catalyst Event', description: 'Incident that makes change necessary or possible', act: 1},
                    {name: 'Resistance', description: 'Character or system resists change', act: 1},
                    {name: 'First Steps', description: 'Small changes begin to take hold', act: 2},
                    {name: 'Momentum Building', description: 'Changes accelerate and become more significant', act: 2},
                    {name: 'Crisis Point', description: 'Change is threatened or tested severely', act: 2},
                    {name: 'Breakthrough', description: 'Character or system fully embraces transformation', act: 3},
                    {name: 'After State', description: 'New equilibrium showing complete transformation', act: 3}
                ]
            },
            'what_if': {
                name: 'Hypothetical/What If',
                description: 'Starts from a speculative premise and logically explores consequences.',
                genre: 'Sci-Fi/Speculative/Philosophical Fiction',
                suggested_length: 75000,
                themes: ['Innovation', 'Unintended consequences', 'Human nature', 'Progress', 'Adaptation'],
                beats: [
                    {name: 'The Premise', description: 'Establish the hypothetical scenario or what if question', act: 1},
                    {name: 'Initial Consequences', description: 'Immediate effects of the premise on characters and world', act: 1},
                    {name: 'Exploration Phase', description: 'Characters test and experiment with the new reality', act: 2},
                    {name: 'Complications', description: 'Unintended consequences and new problems emerge', act: 2},
                    {name: 'Escalation', description: 'The premise effects spiral beyond original scope', act: 2},
                    {name: 'Breaking Point', description: 'The system or situation becomes unsustainable', act: 3},
                    {name: 'Resolution/Collapse', description: 'Characters must adapt, escape, or accept the new reality', act: 3}
                ]
            }
        };
        
        let storyTemplates = fallbackTemplates; // Initialize with fallback data
        
        // Update template information display
        function updateTemplateInfo() {
            try {
                const templateSelect = document.getElementById('story_template');
                if (!templateSelect) return;
                
                const selectedId = templateSelect.value;
                
                const templateDescription = document.getElementById('template_description');
                const beatProgress = document.getElementById('beat_progress');
                
                if (!selectedId) {
                    if (templateDescription) templateDescription.style.display = 'none';
                    if (beatProgress) beatProgress.style.display = 'none';
                    return;
                }
                
                // Use fallback templates or loaded templates
                const template = storyTemplates[selectedId] || fallbackTemplates[selectedId];
                
                if (!template) {
                    if (templateDescription) templateDescription.style.display = 'none';
                    if (beatProgress) beatProgress.style.display = 'none';
                    return;
                }
                
                // Update template details safely
                const setTextContent = (id, text) => {
                    const elem = document.getElementById(id);
                    if (elem) elem.textContent = text;
                };
                
                setTextContent('template_name', template.name);
                setTextContent('template_desc', template.description);
                setTextContent('template_genre', template.genre);
                setTextContent('template_length', template.suggested_length.toLocaleString());
                setTextContent('template_beats', template.beats ? template.beats.length : 0);
                setTextContent('template_themes', template.themes.join(', '));
                
                // Show beat progress
                if (template.beats && template.beats.length > 0) {
                    const beatList = document.getElementById('beat_list');
                    if (beatList) {
                        beatList.innerHTML = '';
                        
                        template.beats.forEach((beat, index) => {
                            const beatDiv = document.createElement('div');
                            beatDiv.className = 'beat-item';
                            beatDiv.innerHTML = `
                                <div class="beat-header">
                                    <span class="beat-number">Act ${beat.act} - Beat ${index + 1}</span>
                                    <span class="beat-name">${beat.name}</span>
                                </div>
                                <div class="beat-description">${beat.description}</div>
                            `;
                            beatList.appendChild(beatDiv);
                        });
                    }
                    
                    if (beatProgress) beatProgress.style.display = 'block';
                }
                
                if (templateDescription) templateDescription.style.display = 'block';
                
            } catch (error) {
                console.error('Error updating template info:', error);
            }
        }
        
        // Initialize story structure tracking
        function initializeStoryStructure() {
            try {
                const templateSelect = document.getElementById('story_template');
                const universeInput = document.getElementById('journey_universe');
                
                if (!templateSelect || !universeInput) {
                    alert('Please ensure template is selected and universe name is provided');
                    return;
                }
                
                const selectedId = templateSelect.value;
                const universeName = universeInput.value.trim();
                
                if (!selectedId || !universeName) {
                    alert('Please select a template and enter a universe name');
                    return;
                }
                
                showResults('Initializing story structure tracking...');
                
                fetch('/api/story-structure', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        universe_name: universeName,
                        template_id: selectedId,
                        action: 'initialize'
                    })
                })
                .then(response => response.json())
                .then(result => {
                    if (result.success) {
                        showResults(`Story structure initialized for ${universeName}! Template: ${fallbackTemplates[selectedId].name}`);
                    } else {
                        showResults(`Error: ${result.error}`, 'error');
                    }
                })
                .catch(error => {
                    showResults(`Error: ${error.message}`, 'error');
                });
                
            } catch (error) {
                console.error('Error initializing story structure:', error);
                alert('Error initializing story structure');
            }
        }
        
        // Use natural language parameters
        function useNLParams() {
            if (nlConfig) {
                createProject(nlConfig);
            }
        }
        
        // Run stage
        function runStage(stage) {
            if (!currentProjectId) {
                alert('Please create a project first');
                return;
            }
            
            fetch('/api/run-stage', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    project_id: currentProjectId,
                    stage: stage
                })
            })
            .then(response => response.json())
            .then(result => {
                if (result.success) {
                    showResults(`Stage ${stage} started successfully. Check back for results.`);
                    loadProjects();
                } else {
                    showResults(`Error: ${result.error}`, 'error');
                }
            })
            .catch(error => {
                showResults(`Error: ${error.message}`, 'error');
            });
        }
        
        // Open dashboard
        function openDashboard() {
            window.open('/dashboard', '_blank');
        }
        
        // Run tests
        function runTests() {
            showResults('Running consistency tests...');
            
            fetch('/api/test')
                .then(response => response.json())
                .then(result => {
                    if (result.success) {
                        showResults('All tests passed! ✅', 'success');
                    } else {
                        showResults(`Tests failed: ${result.error}`, 'error');
                    }
                })
                .catch(error => {
                    showResults(`Error running tests: ${error.message}`, 'error');
                });
        }
        
        // Show results
        function showResults(message, type = 'info') {
            const section = document.getElementById('resultsSection');
            const content = document.getElementById('resultsContent');
            
            const className = type === 'error' ? 'status-error' : type === 'success' ? 'status-success' : 'status-warning';
            
            content.innerHTML = `<p class="status-indicator ${className}">${message}</p>`;
            section.style.display = 'block';
        }
        
        // View project details
        function viewProject(projectId) {
            currentProjectId = projectId;
            showResults(`Selected project: ${projectId}`);
        }
        
        // Load sessions for a universe
        function loadSessions() {
            const universeName = document.getElementById('session_universe').value.trim();
            if (!universeName) {
                alert('Please enter a universe name');
                return;
            }
            
            fetch(`/api/sessions?universe=${encodeURIComponent(universeName)}`)
                .then(response => response.json())
                .then(result => {
                    if (result.success) {
                        displaySessions(result.sessions, universeName);
                    } else {
                        alert(`Error: ${result.error}`);
                    }
                })
                .catch(error => {
                    alert(`Error: ${error.message}`);
                });
        }
        
        // Display sessions
        function displaySessions(sessions, universeName) {
            const container = document.getElementById('sessions_content');
            
            if (sessions.length === 0) {
                container.innerHTML = '<p>No sessions found for this universe.</p>';
            } else {
                const html = sessions.map(session => `
                    <div class="project-item">
                        <h4>${session.book_title || 'Untitled'} (${session.session_id})</h4>
                        <p><strong>Genre:</strong> ${session.genre}</p>
                        <p><strong>Chapters:</strong> ${session.chapter_count}</p>
                        <p><strong>Last Updated:</strong> ${new Date(session.last_updated).toLocaleDateString()}</p>
                        <button class="btn" style="font-size: 12px; padding: 6px 12px;" onclick="loadSession('${universeName}', '${session.session_id}')">Load Session</button>
                    </div>
                `).join('');
                
                container.innerHTML = html;
            }
            
            document.getElementById('sessions_list').style.display = 'block';
        }
        
        // Load a specific session
        function loadSession(universeName, sessionId) {
            fetch('/api/load-session', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    universe_name: universeName,
                    session_id: sessionId
                })
            })
            .then(response => response.json())
            .then(result => {
                if (result.success) {
                    showResults(`Session loaded: ${sessionId}. Chapters: ${result.session.total_chapters}, Words: ${result.session.total_words}`);
                    currentProjectId = sessionId; // Use session as current project
                } else {
                    showResults(`Error: ${result.error}`, 'error');
                }
            })
            .catch(error => {
                showResults(`Error: ${error.message}`, 'error');
            });
        }
        
        // Save character voice profile
        function saveCharacterVoice() {
            const universeName = document.getElementById('session_universe').value.trim();
            const charName = document.getElementById('char_name').value.trim();
            const charStyle = document.getElementById('char_style').value.trim();
            const charPatterns = document.getElementById('char_patterns').value.trim();
            const charNotes = document.getElementById('char_notes').value.trim();
            
            if (!universeName || !charName) {
                alert('Please enter universe name and character name');
                return;
            }
            
            const voiceProfile = {
                style: charStyle,
                speech_patterns: charPatterns,
                voice_notes: charNotes
            };
            
            fetch('/api/character-voices', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    universe_name: universeName,
                    action: 'set',
                    character_name: charName,
                    voice_profile: voiceProfile
                })
            })
            .then(response => response.json())
            .then(result => {
                if (result.success) {
                    showResults(`Character voice profile saved for ${charName}`);
                    // Clear form
                    document.getElementById('char_name').value = '';
                    document.getElementById('char_style').value = '';
                    document.getElementById('char_patterns').value = '';
                    document.getElementById('char_notes').value = '';
                } else {
                    showResults(`Error: ${result.error}`, 'error');
                }
            })
            .catch(error => {
                showResults(`Error: ${error.message}`, 'error');
            });
        }
        
        // Validate dialogue consistency
        function validateDialogue() {
            const universeName = document.getElementById('session_universe').value.trim();
            const charName = document.getElementById('char_name').value.trim();
            const dialogueText = document.getElementById('dialogue_text').value.trim();
            
            if (!universeName || !charName || !dialogueText) {
                alert('Please enter universe name, character name, and dialogue text');
                return;
            }
            
            fetch('/api/character-voices', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    universe_name: universeName,
                    action: 'validate',
                    character_name: charName,
                    dialogue_text: dialogueText
                })
            })
            .then(response => response.json())
            .then(result => {
                if (result.success) {
                    const resultsDiv = document.getElementById('dialogue_results');
                    
                    if (result.is_consistent) {
                        resultsDiv.innerHTML = '<p class="status-indicator status-success">✅ Dialogue is consistent with character voice!</p>';
                    } else {
                        const issues = result.inconsistencies.map(issue => `<li>${issue}</li>`).join('');
                        resultsDiv.innerHTML = `
                            <p class="status-indicator status-error">⚠️ Voice inconsistencies detected:</p>
                            <ul>${issues}</ul>
                        `;
                    }
                    
                    resultsDiv.style.display = 'block';
                } else {
                    showResults(`Error: ${result.error}`, 'error');
                }
            })
            .catch(error => {
                showResults(`Error: ${error.message}`, 'error');
            });
        }
        
        // Update journey mode
        function updateJourneyMode() {
            const mode = document.getElementById('journey_mode').value;
            
            if (mode === 'template') {
                loadStoryTemplates();
                document.getElementById('template_section').style.display = 'block';
                document.getElementById('custom_section').style.display = 'none';
            } else if (mode === 'custom') {
                document.getElementById('template_section').style.display = 'none';
                document.getElementById('custom_section').style.display = 'block';
            } else {
                document.getElementById('template_section').style.display = 'none';
                document.getElementById('custom_section').style.display = 'none';
            }
        }
        
        // Global templates storage
        // storyTemplates already declared above
        
        // Load story templates
        function loadStoryTemplates() {
            fetch('/api/journey-templates')
                .then(response => response.json())
                .then(result => {
                    if (result.success) {
                        const select = document.getElementById('story_template');
                        select.innerHTML = '<option value="">Select a template...</option>';
                        
                        result.templates.forEach(template => {
                            const option = document.createElement('option');
                            option.value = template.id;
                            option.textContent = template.name;
                            option.dataset.template = JSON.stringify(template);
                            select.appendChild(option);
                        });
                        
                        document.getElementById('templates_list').style.display = 'block';
                    } else {
                        alert(`Error: ${result.error}`);
                    }
                })
                .catch(error => {
                    alert(`Error: ${error.message}`);
                });
        }
        
        // Show template details
        function showTemplateDetails() {
            const select = document.getElementById('story_template');
            const option = select.selectedOptions[0];
            
            if (option && option.dataset.template) {
                const template = JSON.parse(option.dataset.template);
                const detailsDiv = document.getElementById('template_details');
                
                detailsDiv.innerHTML = `
                    <h5>${template.name}</h5>
                    <p><strong>Description:</strong> ${template.description}</p>
                    <p><strong>Genre:</strong> ${template.genre}</p>
                    <p><strong>Themes:</strong> ${template.themes.join(', ')}</p>
                    <p><strong>Tone:</strong> ${template.tone}</p>
                    <p><strong>Length:</strong> ${template.suggested_length}</p>
                `;
                
                // Pre-fill form with template data
                document.getElementById('journey_genre').value = template.genre;
                document.getElementById('journey_themes').value = template.themes.join(', ');
                document.getElementById('journey_tone').value = template.tone;
                
                detailsDiv.style.display = 'block';
            } else {
                document.getElementById('template_details').style.display = 'none';
            }
        }
        
        // Create creative journey
        function createCreativeJourney() {
            const journeyData = {
                universe_name: document.getElementById('journey_universe').value.trim(),
                book_title: document.getElementById('journey_title').value.trim(),
                genre: document.getElementById('journey_genre').value,
                themes: document.getElementById('journey_themes').value.split(',').map(t => t.trim()).filter(t => t),
                tone: document.getElementById('journey_tone').value.trim(),
                word_count_goal: parseInt(document.getElementById('journey_word_count').value) || 50000,
                template_used: document.getElementById('story_template').value || null
            };
            
            if (!journeyData.universe_name || !journeyData.book_title) {
                alert('Please enter universe name and book title');
                return;
            }
            
            fetch('/api/creative-journey', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    action: 'create',
                    ...journeyData
                })
            })
            .then(response => response.json())
            .then(result => {
                if (result.success) {
                    displayJourneyResults(result.journey_data);
                } else {
                    showResults(`Error: ${result.error}`, 'error');
                }
            })
            .catch(error => {
                showResults(`Error: ${error.message}`, 'error');
            });
        }
        
        // Display journey results
        function displayJourneyResults(journeyData) {
            const container = document.getElementById('journey_content');
            
            container.innerHTML = `
                <div class="project-item">
                    <h4>🌟 ${journeyData.book_title}</h4>
                    <p><strong>Universe:</strong> ${journeyData.universe_name}</p>
                    <p><strong>Genre:</strong> ${journeyData.genre}</p>
                    <p><strong>Themes:</strong> ${journeyData.themes.join(', ')}</p>
                    <p><strong>Tone:</strong> ${journeyData.tone}</p>
                    <p><strong>Target Words:</strong> ${journeyData.word_count_goal.toLocaleString()}</p>
                    ${journeyData.template_used ? `<p><strong>Template:</strong> ${journeyData.template_used}</p>` : ''}
                    <p><strong>Created:</strong> ${new Date(journeyData.created_at).toLocaleString()}</p>
                </div>
            `;
            
            document.getElementById('journey_results').style.display = 'block';
            showResults('Creative journey created successfully! Your story foundation is ready.');
        }
        
        // Proceed to story generation
        function proceedToStoryGeneration() {
            const universeName = document.getElementById('journey_universe').value.trim();
            if (universeName) {
                switchTab('manual');
                document.getElementById('universe_name').value = universeName;
                showResults('Journey data loaded into story generator. Ready to begin!');
            }
        }
        
        // Switch multimedia tabs
        function switchMultimediaTab(tabName) {
            document.querySelectorAll('.multimedia-content').forEach(content => {
                content.style.display = 'none';
            });
            
            document.querySelectorAll('#multimedia .tab').forEach(tab => {
                tab.classList.remove('active');
            });
            
            document.getElementById(tabName).style.display = 'block';
            event.target.classList.add('active');
        }
        
        // Generate chapter art
        function generateChapterArt() {
            const universeName = document.getElementById('mm_universe').value.trim();
            const chapterNumber = parseInt(document.getElementById('art_chapter').value) || 1;
            const sceneDescription = document.getElementById('art_description').value.trim();
            const style = document.getElementById('art_style').value;
            const engine = document.getElementById('art_engine').value;
            
            if (!universeName || !sceneDescription) {
                alert('Please enter universe name and scene description');
                return;
            }
            
            showResults('Generating chapter artwork... This may take a moment.');
            
            fetch('/api/generate-multimedia', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    universe_name: universeName,
                    type: 'chapter_art',
                    chapter_number: chapterNumber,
                    scene_description: sceneDescription,
                    style: style,
                    engine: engine
                })
            })
            .then(response => response.json())
            .then(result => {
                displayMultimediaResult(result, 'Chapter Art');
            })
            .catch(error => {
                showResults(`Error: ${error.message}`, 'error');
            });
        }
        
        // Generate character portrait
        function generateCharacterPortrait() {
            const universeName = document.getElementById('mm_universe').value.trim();
            const characterName = document.getElementById('char_portrait_name').value.trim();
            const characterDescription = document.getElementById('char_portrait_desc').value.trim();
            const style = document.getElementById('portrait_style').value;
            
            if (!universeName || !characterName || !characterDescription) {
                alert('Please enter universe name, character name, and description');
                return;
            }
            
            showResults('Generating character portrait... This may take a moment.');
            
            fetch('/api/generate-multimedia', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    universe_name: universeName,
                    type: 'character_portrait',
                    character_name: characterName,
                    character_description: characterDescription,
                    style: style,
                    engine: 'auto'
                })
            })
            .then(response => response.json())
            .then(result => {
                displayMultimediaResult(result, 'Character Portrait');
            })
            .catch(error => {
                showResults(`Error: ${error.message}`, 'error');
            });
        }
        
        // Generate narration
        function generateNarration() {
            const universeName = document.getElementById('mm_universe').value.trim();
            const chapterNumber = parseInt(document.getElementById('narr_chapter').value) || 1;
            const chapterText = document.getElementById('narr_text').value.trim();
            const voiceStyle = document.getElementById('voice_style').value;
            
            if (!universeName || !chapterText) {
                alert('Please enter universe name and chapter text');
                return;
            }
            
            showResults('Generating narration script... This may take a moment.');
            
            fetch('/api/generate-multimedia', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    universe_name: universeName,
                    type: 'narration',
                    chapter_number: chapterNumber,
                    chapter_text: chapterText,
                    voice_style: voiceStyle
                })
            })
            .then(response => response.json())
            .then(result => {
                displayMultimediaResult(result, 'Narration Script');
            })
            .catch(error => {
                showResults(`Error: ${error.message}`, 'error');
            });
        }
        
        // Display multimedia generation result
        function displayMultimediaResult(result, contentType) {
            const container = document.getElementById('multimedia_content');
            
            if (result.success && result.result) {
                const data = result.result;
                let contentHtml = `
                    <div class="project-item">
                        <h4>✅ ${contentType} Generated</h4>
                        <p><strong>Engine Used:</strong> ${data.engine_used || 'Unknown'}</p>
                        <p><strong>Generated:</strong> ${new Date(data.timestamp).toLocaleString()}</p>
                `;
                
                if (data.image_url) {
                    contentHtml += `<p><strong>Image:</strong> <a href="${data.image_url}" target="_blank">View Generated Image</a></p>`;
                }
                
                if (data.image_path) {
                    contentHtml += `<p><strong>File:</strong> ${data.image_path}</p>`;
                }
                
                if (data.script_text) {
                    contentHtml += `
                        <details>
                            <summary><strong>Generated Script</strong></summary>
                            <div style="background: #f5f5f5; padding: 10px; margin: 10px 0; border-radius: 5px; white-space: pre-wrap; max-height: 300px; overflow-y: auto;">${data.script_text}</div>
                        </details>
                    `;
                }
                
                if (data.description) {
                    contentHtml += `
                        <details>
                            <summary><strong>Art Description</strong></summary>
                            <div style="background: #f5f5f5; padding: 10px; margin: 10px 0; border-radius: 5px; max-height: 200px; overflow-y: auto;">${data.description}</div>
                        </details>
                    `;
                }
                
                contentHtml += '</div>';
                container.innerHTML = contentHtml;
                
                showResults(`${contentType} generated successfully!`);
            } else {
                container.innerHTML = `
                    <div class="project-item">
                        <h4>❌ ${contentType} Generation Failed</h4>
                        <p><strong>Error:</strong> ${result.error || 'Unknown error occurred'}</p>
                        <p>Check console logs for details.</p>
                    </div>
                `;
                showResults(`Failed to generate ${contentType.toLowerCase()}`, 'error');
            }
            
            document.getElementById('multimedia_results').style.display = 'block';
        }
    </script>
</body>
</html>
        """

def launch_streamlit_dashboard():
    """Launch Streamlit dashboard in background"""
    try:
        # Check if dashboard is already running
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('localhost', 8501))
        sock.close()
        
        if result != 0:  # Port is available, start Streamlit
            subprocess.Popen([
                sys.executable, '-m', 'streamlit', 'run', 
                'dashboard.py', '--server.port=8501', '--server.headless=true'
            ])
            print("🚀 Streamlit dashboard launched on port 8501")
        else:
            print("📊 Streamlit dashboard already running on port 8501")
            
    except Exception as e:
        print(f"⚠️ Could not launch dashboard: {e}")

def main():
    """Start the enhanced web server"""
    # Validate API key
    if not validate_api_key():
        print("❌ OpenAI API key not found!")
        print("Please set your OPENAI_API_KEY in the .env file or as an environment variable.")
        return
    
    # Initialize database
    try:
        db = DatabaseManager()
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"⚠️ Database initialization warning: {e}")
    
    # Launch Streamlit dashboard
    launch_streamlit_dashboard()
    
    # Start web server - MUST use port 5000 for Replit preview
    PORT = 5000
    handler = EnhancedStoryHandler
    
    # Simple port setup
    import time
    
    try:
        with socketserver.TCPServer(("", PORT), handler) as httpd:
            httpd.allow_reuse_address = True
            print("=" * 60)
            print("🌐 Enhanced FicUniverse Web Interface")
            print("=" * 60)
            print(f"🌐 Server running at http://0.0.0.0:{PORT}")
            print(f"🔗 Local access: http://localhost:{PORT}")
            print("📊 Dashboard available at http://localhost:8501")
            print("📝 Open your browser and visit the URL above to use the application")
            print("🔑 Make sure your OpenAI API key is set as an environment variable")
            print("💾 Database ready for storing your projects and results")
            print("⏹️  Press Ctrl+C to stop the server")
            print("=" * 60)
            
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print("\n👋 Server stopped by user")
                
    except OSError as e:
        print(f"❌ Could not start server on port {PORT}: {e}")
        print("🔄 Port might be in use. Server will attempt to start anyway...")
        
        # Try with socket reuse
        import socket
        try:
            class ReusableTCPServer(socketserver.TCPServer):
                allow_reuse_address = True
                
            with ReusableTCPServer(("", PORT), handler) as httpd:
                print(f"🌐 Server successfully started on port {PORT}")
                httpd.serve_forever()
                
        except Exception as fallback_error:
            print(f"❌ Could not start server: {fallback_error}")
            print("Please check if another process is using port 5000.")

if __name__ == "__main__":
    main()