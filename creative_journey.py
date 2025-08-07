#!/usr/bin/env python3
"""
💡 Creative Journey Mode for FicUniverse
Interactive guided storytelling assistant for building stories step by step
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table

console = Console()

class CreativeJourneyGuide:
    """Interactive guide for creative story development"""
    
    def __init__(self):
        self.console = Console()
        self.journey_data = {}
        self.templates = self._load_story_templates()
    
    def _load_story_templates(self) -> Dict[str, Dict[str, Any]]:
        """Load predefined story templates"""
        return {
            "noir_detective": {
                "name": "Noir Detective Story",
                "description": "A classic detective story with dark atmosphere and moral ambiguity",
                "genre": "mystery",
                "themes": ["justice", "corruption", "truth"],
                "tone": "dark and gritty",
                "style": "noir, atmospheric",
                "suggested_length": "short story (10,000-20,000 words)",
                "character_archetypes": [
                    "Hard-boiled detective with a troubled past",
                    "Mysterious femme fatale with hidden motives",
                    "Corrupt official with dark secrets",
                    "Victim with a complex background"
                ],
                "plot_structure": "Investigation → Complications → Revelation → Resolution"
            },
            
            "scifi_trilogy": {
                "name": "Three-Book Sci-Fi Arc",
                "description": "Epic science fiction saga spanning multiple books",
                "genre": "science fiction",
                "themes": ["technology", "humanity", "progress", "identity"],
                "tone": "epic and thoughtful",
                "style": "detailed world-building, philosophical",
                "suggested_length": "trilogy (300,000+ words total)",
                "character_archetypes": [
                    "Reluctant hero discovering hidden abilities",
                    "Wise mentor with mysterious knowledge",
                    "Antagonist with understandable motivations",
                    "Ensemble cast representing different perspectives"
                ],
                "plot_structure": "Book 1: Discovery → Book 2: Conflict → Book 3: Resolution"
            },
            
            "steampunk_romance": {
                "name": "Steampunk Romance World",
                "description": "Victorian-era fantasy with steam technology and romantic elements",
                "genre": "steampunk romance",
                "themes": ["love", "technology", "social class", "progress"],
                "tone": "adventurous and romantic",
                "style": "ornate, Victorian-inspired",
                "suggested_length": "novel (80,000-100,000 words)",
                "character_archetypes": [
                    "Brilliant inventor challenging social norms",
                    "Aristocrat torn between duty and desire",
                    "Quirky supporting characters",
                    "Antagonist representing old-world values"
                ],
                "plot_structure": "Meeting → Obstacles → Growth → Union"
            },
            
            "fantasy_epic": {
                "name": "Epic Fantasy Adventure",
                "description": "Grand fantasy with magic, quests, and world-spanning adventure",
                "genre": "epic fantasy",
                "themes": ["heroism", "sacrifice", "good vs evil", "destiny"],
                "tone": "epic and inspiring",
                "style": "detailed, immersive",
                "suggested_length": "epic novel (120,000+ words)",
                "character_archetypes": [
                    "Chosen one with hidden heritage",
                    "Wise wizard or mentor figure",
                    "Loyal companions with diverse skills",
                    "Dark lord or ancient evil"
                ],
                "plot_structure": "Call to Adventure → Journey → Trials → Ultimate Confrontation"
            },
            
            "psychological_thriller": {
                "name": "Psychological Thriller",
                "description": "Mind-bending thriller exploring psychological depths",
                "genre": "psychological thriller",
                "themes": ["reality", "memory", "identity", "trust"],
                "tone": "tense and unsettling",
                "style": "introspective, suspenseful",
                "suggested_length": "novel (70,000-90,000 words)",
                "character_archetypes": [
                    "Unreliable protagonist questioning reality",
                    "Mysterious figure with hidden agenda",
                    "Professional helper (therapist, detective)",
                    "Shadows from the past"
                ],
                "plot_structure": "Normalcy → Disturbance → Investigation → Revelation"
            }
        }
    
    def start_creative_journey(self) -> Dict[str, Any]:
        """Begin the creative journey process"""
        self.console.print("╭────────────────────────────────────────────────╮")
        self.console.print("│ 💡 Welcome to Creative Journey Mode           │")
        self.console.print("╰────────────────────────────────────────────────╯")
        self.console.print()
        
        self.console.print("I'll guide you through creating your story step by step.")
        self.console.print("We'll explore your ideas and build a complete creative foundation.")
        self.console.print()
        
        # Step 1: Choose approach
        approach = self._choose_approach()
        
        if approach == "template":
            self.journey_data = self._guided_template_selection()
        elif approach == "custom":
            self.journey_data = self._custom_story_builder()
        else:
            self.journey_data = self._quick_start_mode()
        
        # Final review and confirmation
        self._review_and_confirm()
        
        # Save journey data
        self._save_creative_journey()
        
        return self.journey_data
    
    def _choose_approach(self) -> str:
        """Let user choose their creative approach"""
        self.console.print(Panel(
            "How would you like to begin your creative journey?",
            title="🎨 Choose Your Path"
        ))
        
        approaches = [
            ("template", "🎯 Use a Story Template", "Start with proven story structures and archetypes"),
            ("custom", "🛠️ Custom Story Builder", "Build your story from scratch with guided questions"),
            ("quick", "⚡ Quick Start", "Jump right in with minimal setup")
        ]
        
        for i, (key, name, desc) in enumerate(approaches, 1):
            self.console.print(f"{i}. [bold]{name}[/bold]")
            self.console.print(f"   {desc}")
            self.console.print()
        
        choice = Prompt.ask(
            "Choose your approach",
            choices=["1", "2", "3", "template", "custom", "quick"],
            default="1"
        )
        
        if choice in ["1", "template"]:
            return "template"
        elif choice in ["2", "custom"]:
            return "custom"
        else:
            return "quick"
    
    def _guided_template_selection(self) -> Dict[str, Any]:
        """Guide user through template selection and customization"""
        self.console.print(Panel(
            "Let's explore some proven story templates to inspire your project.",
            title="📚 Story Templates"
        ))
        
        # Show templates
        table = Table(title="Available Story Templates")
        table.add_column("ID", style="cyan")
        table.add_column("Template", style="green")
        table.add_column("Genre", style="yellow")
        table.add_column("Description", style="white")
        
        template_keys = list(self.templates.keys())
        for i, key in enumerate(template_keys, 1):
            template = self.templates[key]
            table.add_row(
                str(i),
                template["name"],
                template["genre"],
                template["description"][:60] + "..." if len(template["description"]) > 60 else template["description"]
            )
        
        self.console.print(table)
        self.console.print()
        
        # Template selection
        choice = Prompt.ask(
            "Select a template to explore",
            choices=[str(i) for i in range(1, len(template_keys) + 1)],
            default="1"
        )
        
        selected_template = self.templates[template_keys[int(choice) - 1]]
        
        # Show template details
        self._show_template_details(selected_template)
        
        # Customize template
        if Confirm.ask("Would you like to customize this template?", default=True):
            return self._customize_template(selected_template)
        else:
            return self._template_to_journey_data(selected_template)
    
    def _show_template_details(self, template: Dict[str, Any]):
        """Show detailed template information"""
        self.console.print(Panel(
            f"[bold]{template['name']}[/bold]\n\n"
            f"[cyan]Description:[/cyan] {template['description']}\n"
            f"[cyan]Genre:[/cyan] {template['genre']}\n"
            f"[cyan]Themes:[/cyan] {', '.join(template['themes'])}\n"
            f"[cyan]Tone:[/cyan] {template['tone']}\n"
            f"[cyan]Style:[/cyan] {template['style']}\n"
            f"[cyan]Suggested Length:[/cyan] {template['suggested_length']}\n"
            f"[cyan]Plot Structure:[/cyan] {template['plot_structure']}",
            title="📖 Template Details"
        ))
        
        self.console.print(Panel(
            "\n".join([f"• {archetype}" for archetype in template["character_archetypes"]]),
            title="👥 Character Archetypes"
        ))
    
    def _customize_template(self, template: Dict[str, Any]) -> Dict[str, Any]:
        """Allow user to customize the selected template"""
        self.console.print(Panel(
            "Let's customize this template to match your vision.",
            title="✨ Template Customization"
        ))
        
        journey_data = self._template_to_journey_data(template)
        
        # Universe name
        universe_name = Prompt.ask(
            "What's the name of your story universe?",
            default=f"My_{template['genre'].replace(' ', '_').title()}_World"
        )
        journey_data["universe_name"] = universe_name
        
        # Book title
        book_title = Prompt.ask(
            "What's your book/story title?",
            default="Untitled Story"
        )
        journey_data["book_title"] = book_title
        
        # Customize themes
        self.console.print(f"\n[cyan]Current themes:[/cyan] {', '.join(journey_data['themes'])}")
        if Confirm.ask("Would you like to modify the themes?"):
            custom_themes = Prompt.ask("Enter themes (comma-separated)").split(",")
            journey_data["themes"] = [theme.strip() for theme in custom_themes if theme.strip()]
        
        # Customize tone
        self.console.print(f"\n[cyan]Current tone:[/cyan] {journey_data['tone']}")
        if Confirm.ask("Would you like to change the tone?"):
            journey_data["tone"] = Prompt.ask("Describe your preferred tone")
        
        # Word count goal
        self.console.print(f"\n[cyan]Suggested length:[/cyan] {template['suggested_length']}")
        word_count = Prompt.ask(
            "What's your target word count?",
            default="50000"
        )
        journey_data["word_count_goal"] = int(word_count) if word_count.isdigit() else 50000
        
        # Character customization
        if Confirm.ask("Would you like to customize the main characters?"):
            journey_data["characters"] = self._customize_characters(template["character_archetypes"])
        
        return journey_data
    
    def _customize_characters(self, archetypes: List[str]) -> List[Dict[str, str]]:
        """Allow user to customize character archetypes"""
        characters = []
        
        self.console.print(Panel("Let's define your main characters", title="👥 Character Creation"))
        
        for archetype in archetypes:
            self.console.print(f"\n[cyan]Character Archetype:[/cyan] {archetype}")
            
            name = Prompt.ask("Character name", default="Character")
            description = Prompt.ask("Brief character description")
            role = Prompt.ask("Role in story", default=archetype)
            
            characters.append({
                "name": name,
                "archetype": archetype,
                "description": description,
                "role": role
            })
        
        return characters
    
    def _custom_story_builder(self) -> Dict[str, Any]:
        """Build a custom story from scratch"""
        self.console.print(Panel(
            "Let's build your unique story from the ground up!",
            title="🛠️ Custom Story Builder"
        ))
        
        journey_data = {}
        
        # Core story elements
        journey_data["universe_name"] = Prompt.ask("What's the name of your story universe?")
        journey_data["book_title"] = Prompt.ask("What's your book/story title?")
        journey_data["genre"] = Prompt.ask("What genre is your story?", default="fantasy")
        
        # Themes exploration
        self.console.print("\n[cyan]Let's explore the themes of your story.[/cyan]")
        self.console.print("Themes are the deeper meanings and messages in your story.")
        self.console.print("Examples: love, sacrifice, redemption, power, identity, justice")
        
        themes_input = Prompt.ask("What themes do you want to explore? (comma-separated)")
        journey_data["themes"] = [theme.strip() for theme in themes_input.split(",") if theme.strip()]
        
        # Tone and style
        journey_data["tone"] = Prompt.ask(
            "What's the overall tone of your story?",
            default="balanced"
        )
        
        journey_data["style_instruction"] = Prompt.ask(
            "Describe your preferred writing style",
            default="engaging and descriptive"
        )
        
        # Story scope
        word_count = Prompt.ask("Target word count?", default="50000")
        journey_data["word_count_goal"] = int(word_count) if word_count.isdigit() else 50000
        
        # Story concept
        journey_data["story_concept"] = Prompt.ask(
            "Describe your story concept in 1-2 sentences"
        )
        
        # Main characters
        if Confirm.ask("Would you like to define your main characters now?", default=True):
            journey_data["characters"] = self._create_custom_characters()
        
        # Setting
        if Confirm.ask("Would you like to describe your story's setting?", default=True):
            journey_data["setting"] = self._create_setting()
        
        return journey_data
    
    def _create_custom_characters(self) -> List[Dict[str, str]]:
        """Create custom characters interactively"""
        characters = []
        
        self.console.print(Panel("Let's create your main characters", title="👥 Character Creation"))
        
        while True:
            self.console.print(f"\n[cyan]Creating character #{len(characters) + 1}[/cyan]")
            
            name = Prompt.ask("Character name")
            description = Prompt.ask("Character description")
            role = Prompt.ask("Role in the story")
            motivation = Prompt.ask("What drives this character?", default="Unknown")
            
            characters.append({
                "name": name,
                "description": description,
                "role": role,
                "motivation": motivation
            })
            
            if not Confirm.ask("Add another character?", default=False):
                break
        
        return characters
    
    def _create_setting(self) -> Dict[str, str]:
        """Create story setting interactively"""
        self.console.print(Panel("Describe your story's world", title="🌍 Setting Creation"))
        
        return {
            "world_type": Prompt.ask("What type of world is it?", default="fantasy realm"),
            "time_period": Prompt.ask("When does it take place?", default="medieval times"),
            "location": Prompt.ask("Primary location/setting"),
            "atmosphere": Prompt.ask("Describe the atmosphere", default="mysterious")
        }
    
    def _quick_start_mode(self) -> Dict[str, Any]:
        """Quick start with minimal setup"""
        self.console.print(Panel(
            "Quick Start Mode - Get writing fast!",
            title="⚡ Quick Start"
        ))
        
        return {
            "universe_name": Prompt.ask("Universe name", default="My_Story_Universe"),
            "book_title": Prompt.ask("Story title", default="Untitled Story"),
            "genre": Prompt.ask("Genre", default="fantasy"),
            "themes": ["adventure", "growth"],
            "tone": "engaging",
            "style_instruction": "clear and engaging prose",
            "word_count_goal": 50000,
            "quick_start": True
        }
    
    def _template_to_journey_data(self, template: Dict[str, Any]) -> Dict[str, Any]:
        """Convert template to journey data format"""
        return {
            "template_used": template["name"],
            "universe_name": f"My_{template['genre'].replace(' ', '_').title()}_World",
            "book_title": "Untitled Story",
            "genre": template["genre"],
            "themes": template["themes"],
            "tone": template["tone"],
            "style_instruction": template["style"],
            "word_count_goal": self._extract_word_count(template["suggested_length"]),
            "character_archetypes": template["character_archetypes"],
            "plot_structure": template["plot_structure"],
            "story_concept": template["description"]
        }
    
    def _extract_word_count(self, length_text: str) -> int:
        """Extract word count from length description"""
        if "10,000-20,000" in length_text:
            return 15000
        elif "300,000+" in length_text:
            return 300000
        elif "80,000-100,000" in length_text:
            return 90000
        elif "120,000+" in length_text:
            return 120000
        elif "70,000-90,000" in length_text:
            return 80000
        else:
            return 50000
    
    def _review_and_confirm(self):
        """Review the journey data with the user"""
        self.console.print(Panel(
            "Let's review your creative journey choices:",
            title="📋 Creative Review"
        ))
        
        # Create review table
        table = Table(title="Your Story Foundation")
        table.add_column("Element", style="cyan")
        table.add_column("Your Choice", style="green")
        
        table.add_row("Universe Name", self.journey_data.get("universe_name", "Not set"))
        table.add_row("Book Title", self.journey_data.get("book_title", "Not set"))
        table.add_row("Genre", self.journey_data.get("genre", "Not set"))
        table.add_row("Themes", ", ".join(self.journey_data.get("themes", [])))
        table.add_row("Tone", self.journey_data.get("tone", "Not set"))
        table.add_row("Word Count Goal", str(self.journey_data.get("word_count_goal", "Not set")))
        
        self.console.print(table)
        
        if "characters" in self.journey_data:
            char_table = Table(title="Your Characters")
            char_table.add_column("Name", style="yellow")
            char_table.add_column("Role/Description", style="white")
            
            for char in self.journey_data["characters"]:
                role = char.get("role", char.get("archetype", "Character"))
                char_table.add_row(char["name"], role)
            
            self.console.print(char_table)
        
        if not Confirm.ask("Are you happy with these choices?", default=True):
            self.console.print("You can modify individual elements or restart the journey.")
            # Could add modification logic here
    
    def _save_creative_journey(self):
        """Save the creative journey data"""
        # Add metadata
        self.journey_data["created_at"] = datetime.now().isoformat()
        self.journey_data["journey_version"] = "1.0"
        self.journey_data["next_steps"] = [
            "Run the story generation pipeline",
            "Begin writing your first chapter",
            "Develop your characters further",
            "Expand your world-building"
        ]
        
        # Determine save location
        universe_name = self.journey_data.get("universe_name", "Creative_Journey")
        project_dir = Path("projects") / universe_name
        project_dir.mkdir(parents=True, exist_ok=True)
        
        # Save creative journey file
        journey_file = project_dir / "creative_journey.json"
        with open(journey_file, 'w', encoding='utf-8') as f:
            json.dump(self.journey_data, f, indent=2, ensure_ascii=False)
        
        self.console.print(f"\n[green]✅ Creative journey saved: {journey_file}[/green]")
        
        # Show next steps
        self.console.print(Panel(
            "\n".join([f"• {step}" for step in self.journey_data["next_steps"]]),
            title="🚀 Next Steps"
        ))
    
    def load_creative_journey(self, universe_name: str) -> Optional[Dict[str, Any]]:
        """Load existing creative journey"""
        journey_file = Path("projects") / universe_name / "creative_journey.json"
        
        if journey_file.exists():
            try:
                with open(journey_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                self.console.print(f"[red]❌ Error loading creative journey: {e}[/red]")
        
        return None
    
    def get_journey_summary(self, universe_name: str) -> Optional[str]:
        """Get a summary of the creative journey"""
        journey_data = self.load_creative_journey(universe_name)
        
        if not journey_data:
            return None
        
        summary_parts = [
            f"Universe: {journey_data.get('universe_name', 'Unknown')}",
            f"Title: {journey_data.get('book_title', 'Untitled')}",
            f"Genre: {journey_data.get('genre', 'Unknown')}",
            f"Themes: {', '.join(journey_data.get('themes', []))}",
            f"Target: {journey_data.get('word_count_goal', 'Unknown')} words"
        ]
        
        if "template_used" in journey_data:
            summary_parts.append(f"Based on: {journey_data['template_used']}")
        
        return " | ".join(summary_parts)

def demo_creative_journey():
    """Demo the creative journey system"""
    console = Console()
    
    console.print("╭─────────────────────────────────────────────────╮")
    console.print("│ 💡 Creative Journey Demo                       │")
    console.print("╰─────────────────────────────────────────────────╯")
    console.print()
    
    # Create guide
    guide = CreativeJourneyGuide()
    
    # Show available templates
    console.print("[bold blue]Available Story Templates:[/bold blue]")
    for key, template in guide.templates.items():
        console.print(f"• [green]{template['name']}[/green]: {template['description']}")
    
    console.print(f"\n[cyan]Total templates available: {len(guide.templates)}[/cyan]")
    console.print("[yellow]Run 'python creative_journey.py' for interactive journey mode[/yellow]")

if __name__ == "__main__":
    # Run interactive creative journey
    guide = CreativeJourneyGuide()
    journey_data = guide.start_creative_journey()
    
    console.print(f"\n[green]🎉 Creative journey complete![/green]")
    console.print(f"Universe: {journey_data.get('universe_name')}")
    console.print("Ready to begin your storytelling adventure!")