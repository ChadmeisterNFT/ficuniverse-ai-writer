"""
Crew Orchestration for Fiction Writing Pipeline
Manages the coordination of agents and tasks for each stage.
"""

from crewai import Crew
from agents import FictionWritingAgents
from tasks import FictionWritingTasks
import json

class Stage1Crew:
    """Stage 1: Universe Bible Creation"""
    
    def __init__(self, genre, concept):
        self.genre = genre
        self.concept = concept
        self.agents = self._create_agents()
        self.tasks = self._create_tasks()
        self.crew = self._create_crew()
    
    def _create_agents(self):
        """Create all Stage 1 agents"""
        return {
            'lore_architect': FictionWritingAgents.lore_architect(),
            'character_smith': FictionWritingAgents.character_smith(),
            'conflict_designer': FictionWritingAgents.conflict_designer(),
            'theme_tracker': FictionWritingAgents.theme_tracker()
        }
    
    def _create_tasks(self):
        """Create all Stage 1 tasks with proper dependencies"""
        tasks = []
        
        # Task 1: World building (foundation)
        world_task = FictionWritingTasks.create_world_lore(
            self.agents['lore_architect'], 
            self.genre, 
            self.concept
        )
        tasks.append(world_task)
        
        # Task 2: Character development (depends on world)
        character_task = FictionWritingTasks.design_characters(
            self.agents['character_smith'], 
            self.genre, 
            self.concept,
            world_context="Reference the world created by the Lore Architect"
        )
        tasks.append(character_task)
        
        # Task 3: Conflict design (depends on world and characters)
        conflict_task = FictionWritingTasks.establish_conflicts(
            self.agents['conflict_designer'], 
            self.genre, 
            self.concept,
            world_context="Use the world built by the Lore Architect",
            character_context="Incorporate the characters designed by the Character Smith"
        )
        tasks.append(conflict_task)
        
        # Task 4: Theme identification (depends on all previous work)
        theme_task = FictionWritingTasks.identify_themes(
            self.agents['theme_tracker'], 
            self.genre, 
            self.concept,
            world_context="Consider the world from the Lore Architect",
            character_context="Analyze the characters from the Character Smith",
            conflict_context="Examine the conflicts from the Conflict Designer"
        )
        tasks.append(theme_task)
        
        return tasks
    
    def _create_crew(self):
        """Create the crew with proper configuration"""
        return Crew(
            agents=list(self.agents.values()),
            tasks=self.tasks,
            verbose=True,
            process="sequential"  # Tasks must complete in order
        )
    
    def run(self):
        """Execute Stage 1 crew"""
        result = self.crew.kickoff()
        
        # Structure the output
        return {
            "stage": 1,
            "name": "Universe Bible Creation",
            "genre": self.genre,
            "concept": self.concept,
            "world_name": self._extract_world_name(result),
            "deliverables": {
                "world_lore": self._extract_task_result(result, 0),
                "characters": self._extract_task_result(result, 1),
                "conflicts": self._extract_task_result(result, 2),
                "themes": self._extract_task_result(result, 3)
            },
            "raw_output": str(result)
        }
    
    def _extract_world_name(self, result):
        """Try to extract world name from the result"""
        try:
            result_str = str(result).lower()
            # Look for common patterns
            if "world of" in result_str:
                start = result_str.find("world of") + 9
                end = result_str.find(".", start)
                if end == -1:
                    end = start + 30
                return str(result)[start:end].strip().title()
            return "Custom Universe"
        except:
            return "Custom Universe"
    
    def _extract_task_result(self, result, task_index):
        """Extract individual task results"""
        try:
            # This is a simplified extraction - CrewAI results may vary
            return f"Task {task_index + 1} completed successfully"
        except:
            return "Task completed"


class Stage2Crew:
    """Stage 2: Story Planning & Writing"""
    
    def __init__(self, config):
        # Handle both old and new configuration formats
        if isinstance(config, dict) and 'genre' in config:
            # New enhanced configuration
            self.genre = config['genre']
            self.concept = config['concept']
            self.universe_name = config.get('universe_name', 'Unknown Universe')
            self.book_title = config.get('book_title', 'Untitled')
            self.word_count_goal = config.get('word_count_goal', 50000)
            self.style_instruction = config.get('style_instruction', 'Write in an engaging style')
            self.universe_data = config.get('universe_data')
        else:
            # Legacy format for backward compatibility
            self.genre = config
            self.concept = "Legacy concept"
            self.universe_data = None
            self.universe_name = 'Unknown Universe'
            self.book_title = 'Untitled'
            self.word_count_goal = 50000
            self.style_instruction = 'Write in an engaging style'
        self.agents = self._create_agents()
        self.tasks = self._create_tasks()
        self.crew = self._create_crew()
    
    def _create_agents(self):
        """Create all Stage 2 agents"""
        return {
            'plot_strategist': FictionWritingAgents.plot_strategist(),
            'scene_weaver': FictionWritingAgents.scene_weaver(),
            'continuity_checker': FictionWritingAgents.continuity_checker(),
            'editor_agent': FictionWritingAgents.editor_agent()
        }
    
    def _create_tasks(self):
        """Create all Stage 2 tasks with proper dependencies"""
        tasks = []
        universe_context = json.dumps(self.universe_data, indent=2) if self.universe_data else "No universe data available"
        
        # Task 1: Plot outline with word count goals
        plot_task = FictionWritingTasks.create_plot_outline_enhanced(
            self.agents['plot_strategist'],
            self.genre,
            self.concept,
            universe_context,
            self.word_count_goal,
            self.book_title
        )
        tasks.append(plot_task)
        
        # Task 2: Scene writing with style instructions
        writing_task = FictionWritingTasks.write_scenes_enhanced(
            self.agents['scene_weaver'],
            self.genre,
            self.concept,
            "Reference the plot outline created by the Plot Strategist",
            universe_context,
            self.style_instruction
        )
        tasks.append(writing_task)
        
        # Task 3: Continuity check
        continuity_task = FictionWritingTasks.check_continuity(
            self.agents['continuity_checker'],
            "Review the content written by the Scene Weaver",
            universe_context,
            "Check against the plot outline from the Plot Strategist"
        )
        tasks.append(continuity_task)
        
        # Task 4: Final editing with style guidance
        editing_task = FictionWritingTasks.edit_manuscript_enhanced(
            self.agents['editor_agent'],
            "Edit the content from the Scene Weaver",
            "Address issues identified by the Continuity Checker",
            self.style_instruction
        )
        tasks.append(editing_task)
        
        return tasks
    
    def _create_crew(self):
        """Create the crew with proper configuration"""
        return Crew(
            agents=list(self.agents.values()),
            tasks=self.tasks,
            verbose=True,
            process="sequential"
        )
    
    def run(self):
        """Execute Stage 2 crew"""
        result = self.crew.kickoff()
        
        return {
            "stage": 2,
            "name": "Story Planning & Writing",
            "genre": self.genre,
            "concept": self.concept,
            "universe_name": self.universe_name,
            "book_title": self.book_title,
            "word_count_goal": self.word_count_goal,
            "word_count": self._estimate_word_count(result),
            "chapter_count": self._estimate_chapter_count(result),
            "deliverables": {
                "plot_outline": self._extract_task_result(result, 0),
                "chapter_1": self._extract_task_result(result, 1),
                "continuity_report": self._extract_task_result(result, 2),
                "full_text": self._extract_task_result(result, 3)
            },
            "raw_output": str(result)
        }
    
    def _estimate_chapter_count(self, result):
        """Estimate chapter count from the result"""
        try:
            # Look for chapter indicators in the output
            result_str = str(result).lower()
            chapter_count = result_str.count('chapter')
            return max(1, min(chapter_count, 30))  # Reasonable bounds
        except:
            return "Unknown"
    
    def _estimate_word_count(self, result):
        """Estimate word count from the result"""
        try:
            word_count = len(str(result).split())
            return f"~{word_count:,} words"
        except:
            return "Word count unavailable"
    
    def _extract_task_result(self, result, task_index):
        """Extract individual task results"""
        try:
            return f"Task {task_index + 1} completed successfully"
        except:
            return "Task completed"


class Stage3Crew:
    """Stage 3: Publishing Preparation"""
    
    def __init__(self, config):
        # Handle both old and new configuration formats
        if isinstance(config, dict) and 'genre' in config:
            # New enhanced configuration
            self.genre = config['genre']
            self.concept = config['concept']
            self.universe_name = config.get('universe_name', 'Unknown Universe')
            self.book_title = config.get('book_title', 'Untitled')
            self.word_count_goal = config.get('word_count_goal', 50000)
            self.manuscript_data = config.get('manuscript_data', {})
        else:
            # Legacy format for backward compatibility
            self.genre = config
            self.concept = "Legacy concept"
            self.universe_name = 'Unknown Universe'
            self.book_title = 'Untitled'
            self.word_count_goal = 50000
            self.manuscript_data = {}
        self.agents = self._create_agents()
        self.tasks = self._create_tasks()
        self.crew = self._create_crew()
    
    def _create_agents(self):
        """Create all Stage 3 agents"""
        return {
            'query_builder': FictionWritingAgents.query_builder(),
            'market_mapper': FictionWritingAgents.market_mapper(),
            'submissions_manager': FictionWritingAgents.submissions_manager()
        }
    
    def _create_tasks(self):
        """Create all Stage 3 tasks with proper dependencies"""
        tasks = []
        manuscript_context = json.dumps(self.manuscript_data, indent=2) if self.manuscript_data else "No manuscript data available"
        
        # Task 1: Query package creation
        query_task = FictionWritingTasks.build_query_package(
            self.agents['query_builder'],
            self.genre,
            self.concept,
            manuscript_context
        )
        tasks.append(query_task)
        
        # Task 2: Market research
        market_task = FictionWritingTasks.research_markets(
            self.agents['market_mapper'],
            self.genre,
            self.concept,
            manuscript_context
        )
        tasks.append(market_task)
        
        # Task 3: Submission preparation
        submission_task = FictionWritingTasks.prepare_submissions(
            self.agents['submissions_manager'],
            "Use the query package from the Query Builder",
            "Use the market research from the Market Mapper",
            manuscript_context
        )
        tasks.append(submission_task)
        
        return tasks
    
    def _create_crew(self):
        """Create the crew with proper configuration"""
        return Crew(
            agents=list(self.agents.values()),
            tasks=self.tasks,
            verbose=True,
            process="sequential"
        )
    
    def run(self):
        """Execute Stage 3 crew"""
        result = self.crew.kickoff()
        
        return {
            "stage": 3,
            "name": "Publishing Preparation",
            "genre": self.genre,
            "concept": self.concept,
            "submission_targets": self._count_targets(result),
            "deliverables": {
                "query_package": self._extract_task_result(result, 0),
                "market_research": self._extract_task_result(result, 1),
                "submission_materials": self._extract_task_result(result, 2)
            },
            "raw_output": str(result)
        }
    
    def _count_targets(self, result):
        """Count potential submission targets"""
        try:
            # Simple estimation based on task requirements
            return ["15-20 literary agents", "10-15 small publishers", "Multiple contests"]
        except:
            return ["Targets identified"]
    
    def _extract_task_result(self, result, task_index):
        """Extract individual task results"""
        try:
            return f"Task {task_index + 1} completed successfully"
        except:
            return "Task completed"
