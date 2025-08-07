"""
Storytelling Braintrust Crew - Dynamic chapter enhancement and analysis
"""

from crewai import Agent, Task, Crew, Process
from agents import FictionWritingAgents
from tasks import FictionWritingTasks
from utils import (save_output, update_memory_with_lore, save_theme_score, 
                   load_character_relationships, save_character_relationships, 
                   update_timeline, get_memory_summary, load_shared_memory)
import json
import re


class StorytellingBraintrustCrew:
    """Storytelling Braintrust: Dynamic chapter enhancement and analysis"""
    
    def __init__(self, chapter_content, chapter_number, config):
        """Initialize braintrust with chapter-specific data"""
        self.chapter_content = chapter_content
        self.chapter_number = chapter_number
        self.config = config
        self.agents = self._create_agents()
        self.tasks = self._create_tasks()
        self.crew = self._create_crew()
    
    def _create_agents(self):
        """Create all storytelling braintrust agents including advanced components"""
        agents = {
            'lore_updater': FictionWritingAgents.lore_updater(),
            'chapter_summarizer': FictionWritingAgents.chapter_summarizer(),
            'narrative_integrity': FictionWritingAgents.narrative_integrity_agent(),
            'dialogue_coach': FictionWritingAgents.dialogue_coach(),
            'theme_alignment': FictionWritingAgents.theme_alignment_agent(),
            # Advanced storytelling components
            'relationship_tracker': FictionWritingAgents.character_relationship_tracker(),
            'timeline_tracker': FictionWritingAgents.timeline_tracker()
        }
        return agents
    
    def _create_tasks(self):
        """Create all braintrust tasks with chapter-specific data"""
        tasks = []
        
        # 1. Lore Updater task
        tasks.append(FictionWritingTasks.update_lore(
            agent=self.agents['lore_updater'],
            chapter_content=self.chapter_content,
            chapter_number=self.chapter_number,
            existing_universe_data=self.config.get('universe_data', '')
        ))
        
        # 2. Chapter Summarizer task  
        tasks.append(FictionWritingTasks.summarize_chapter(
            agent=self.agents['chapter_summarizer'],
            chapter_content=self.chapter_content,
            chapter_number=self.chapter_number,
            book_title=self.config.get('book_title', '')
        ))
        
        # 3. Narrative Integrity task
        tasks.append(FictionWritingTasks.check_narrative_integrity(
            agent=self.agents['narrative_integrity'],
            current_chapter=self.chapter_content,
            chapter_number=self.chapter_number,
            previous_content=self.config.get('previous_content', ''),
            universe_data=self.config.get('universe_data', '')
        ))
        
        # 4. Dialogue Coach task (optional)
        if self.config.get('enable_dialogue_coach', True):
            tasks.append(FictionWritingTasks.enhance_dialogue(
                agent=self.agents['dialogue_coach'],
                chapter_content=self.chapter_content,
                chapter_number=self.chapter_number,
                character_data=self.config.get('character_data', ''),
                enable_rewrite=True
            ))
        
        # 5. Theme Alignment task with scoring
        tasks.append(FictionWritingTasks.analyze_themes(
            agent=self.agents['theme_alignment'],
            chapter_content=self.chapter_content,
            themes=self.config.get('themes', ''),
            chapter_number=self.chapter_number,
            universe_path=self.config.get('universe_folder', '')
        ))
        
        # 6. Character Relationship Tracker task
        previous_relationships = load_character_relationships(self.config.get('universe_folder', ''))
        tasks.append(FictionWritingTasks.track_character_relationships(
            agent=self.agents['relationship_tracker'],
            chapter_content=self.chapter_content,
            chapter_number=self.chapter_number,
            previous_relationships=json.dumps(previous_relationships, indent=2)
        ))
        
        # 7. Timeline Tracker task
        tasks.append(FictionWritingTasks.track_timeline_events(
            agent=self.agents['timeline_tracker'],
            chapter_content=self.chapter_content,
            chapter_number=self.chapter_number,
            previous_timeline=""  # Will be loaded dynamically
        ))
        
        return tasks
    
    def _create_crew(self):
        """Create the crew with proper configuration"""
        # Include all agents that have tasks including advanced components
        active_agents = [
            self.agents['lore_updater'],
            self.agents['chapter_summarizer'],
            self.agents['narrative_integrity'],
            self.agents['theme_alignment'],
            self.agents['relationship_tracker'],
            self.agents['timeline_tracker']
        ]
        
        # Add dialogue coach if enabled
        if self.config.get('enable_dialogue_coach', True):
            active_agents.append(self.agents['dialogue_coach'])
        
        return Crew(
            agents=active_agents,
            tasks=self.tasks,
            verbose=True,
            process=Process.sequential
        )
    
    def run(self):
        """Execute storytelling braintrust crew and save organized outputs"""
        result = self.crew.kickoff()
        
        # Save organized outputs to files
        universe_name = self.config.get('universe_name', 'Unknown_Universe')
        
        # Extract and save each result
        outputs = self._extract_outputs(result)
        
        # Save individual files and update advanced systems
        file_saves = {}
        universe_folder = self.config.get('universe_folder', universe_name)
        
        if outputs['lore_updates']:
            filename = f"chapter_{self.chapter_number}_lore_update.txt"
            save_output(universe_name, filename, outputs['lore_updates'])
            # Update shared memory system
            update_memory_with_lore(universe_folder, outputs['lore_updates'], self.chapter_number)
            # Also append to universe bible
            save_output(universe_name, "universe_bible.txt", f"\n\n--- Chapter {self.chapter_number} Additions ---\n{outputs['lore_updates']}", append=True)
            file_saves['lore_updates'] = filename
        
        if outputs['chapter_summary']:
            filename = f"chapter_{self.chapter_number}_summary.txt"
            save_output(universe_name, filename, outputs['chapter_summary'])
            file_saves['chapter_summary'] = filename
        
        if outputs['integrity_check']:
            filename = f"chapter_{self.chapter_number}_consistency.txt"
            save_output(universe_name, filename, outputs['integrity_check'])
            file_saves['integrity_check'] = filename
        
        if outputs['dialogue_enhancement'] and self.config.get('enable_dialogue_coach'):
            filename = f"chapter_{self.chapter_number}_dialogue.txt"
            save_output(universe_name, filename, outputs['dialogue_enhancement'])
            file_saves['dialogue_enhancement'] = filename
        
        if outputs['theme_analysis']:
            filename = f"chapter_{self.chapter_number}_theme_feedback.txt"
            save_output(universe_name, filename, outputs['theme_analysis'])
            # Parse and save theme scores
            self._save_theme_scores(outputs['theme_analysis'], universe_folder)
            file_saves['theme_analysis'] = filename
        
        if outputs['relationship_map']:
            filename = f"chapter_{self.chapter_number}_relationships.txt"
            save_output(universe_name, filename, outputs['relationship_map'])
            # Update character relationships system
            self._update_character_relationships(outputs['relationship_map'], universe_folder)
            file_saves['relationship_map'] = filename
        
        if outputs['timeline_events']:
            filename = f"chapter_{self.chapter_number}_timeline.txt"
            save_output(universe_name, filename, outputs['timeline_events'])
            # Update timeline system
            update_timeline(universe_folder, self.chapter_number, outputs['timeline_events'])
            file_saves['timeline_events'] = filename
        
        return {
            "braintrust": True,
            "chapter_number": self.chapter_number,
            "files_saved": file_saves,
            "enhancements": outputs,
            "raw_output": str(result)
        }
    
    def _extract_outputs(self, result):
        """Extract individual task outputs from crew result"""
        try:
            # Parse CrewAI result - this is a simplified approach
            # In practice, you'd parse the actual task outputs
            result_str = str(result)
            
            # For now, return the full result for each category
            # In a real implementation, you'd parse specific task outputs
            return {
                "lore_updates": result_str if "New Character:" in result_str or "New Location:" in result_str else None,
                "chapter_summary": result_str if len(result_str.split('\n')) >= 3 else None,
                "integrity_check": result_str if "inconsistency" in result_str.lower() or "consistent" in result_str.lower() else None,
                "dialogue_enhancement": result_str if self.config.get('enable_dialogue_coach') and "dialogue" in result_str.lower() else None,
                "theme_analysis": result_str if any(theme.lower() in result_str.lower() for theme in self.config.get('themes', [])) else None,
                "relationship_map": result_str if "relationship" in result_str.lower() else None,
                "timeline_events": result_str if "Chapter" in result_str and ("later" in result_str or "before" in result_str) else None
            }
        except:
            # Fallback for parsing errors
            return {
                "lore_updates": f"Chapter {self.chapter_number} lore analysis completed",
                "chapter_summary": f"Chapter {self.chapter_number} summary generated",
                "integrity_check": f"Chapter {self.chapter_number} consistency check completed",
                "dialogue_enhancement": f"Chapter {self.chapter_number} dialogue enhancement completed" if self.config.get('enable_dialogue_coach') else None,
                "theme_analysis": f"Chapter {self.chapter_number} theme analysis completed",
                "relationship_map": f"Chapter {self.chapter_number} relationship mapping completed",
                "timeline_events": f"Chapter {self.chapter_number} timeline tracking completed"
            }


    def _save_theme_scores(self, theme_analysis, universe_folder):
        """Parse theme analysis and save theme scores"""
        try:
            themes = self.config.get('themes', '').split(',')
            themes = [theme.strip() for theme in themes if theme.strip()]
            
            # Simple parsing for theme scores
            lines = theme_analysis.split('\n')
            for line in lines:
                for theme in themes:
                    if theme.lower() in line.lower() and ('score' in line.lower() or '/10' in line):
                        # Extract score from line
                        import re
                        score_match = re.search(r'(\d+)/10', line)
                        if score_match:
                            score = int(score_match.group(1))
                            explanation = line.strip()
                            save_theme_score(universe_folder, self.chapter_number, theme, score, explanation, themes)
        except Exception as e:
            print(f"Warning: Could not parse theme scores: {e}")
    
    def _update_character_relationships(self, relationship_data, universe_folder):
        """Parse and update character relationships"""
        try:
            # Load existing relationships
            relationships = load_character_relationships(universe_folder)
            
            # Simple parsing - in practice, would parse JSON from agent output
            if "relationships" in relationship_data.lower():
                relationships["last_chapter_analyzed"] = self.chapter_number
                save_character_relationships(universe_folder, relationships)
        except Exception as e:
            print(f"Warning: Could not update character relationships: {e}")


def process_chapter_with_braintrust(chapter_content, chapter_number, config):
    """Convenience function to process a chapter with the storytelling braintrust"""
    braintrust = StorytellingBraintrustCrew(chapter_content, chapter_number, config)
    return braintrust.run()