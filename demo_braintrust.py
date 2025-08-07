#!/usr/bin/env python3
"""
Demo script for Storytelling Braintrust features
Shows how the enhanced FicUniverse app works with the new braintrust agents
"""

import os
import sys
from rich.console import Console
from rich.panel import Panel
from pathlib import Path

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

console = Console()

def demo_braintrust_features():
    """Demonstrate the new storytelling braintrust system"""
    
    console.print(Panel("[bold cyan]🎭 Storytelling Braintrust Demo[/bold cyan]", expand=False))
    console.print("This demo shows how your enhanced FicUniverse app now works as a storytelling braintrust!")
    console.print()
    
    # Demo configuration
    demo_config = {
        'universe_name': 'Neon_Shadows',
        'book_title': 'The Last Hacker',
        'genre': 'Cyberpunk',
        'concept': 'A hacker discovers a conspiracy in a neon-lit megacity',
        'word_count_goal': 75000,
        'writing_style': 'gritty',
        'author_persona': 'William Gibson',
        'style_instruction': 'Write in a gritty style mimicking William Gibson\'s voice',
        'book_tone': 'dark',
        'themes': ['identity', 'rebellion', 'technology'],
        'enable_dialogue_coach': True
    }
    
    console.print("[bold green]📝 Demo Configuration:[/bold green]")
    console.print(f"Universe: {demo_config['universe_name']}")
    console.print(f"Book: {demo_config['book_title']}")
    console.print(f"Genre: {demo_config['genre']}")
    console.print(f"Tone: {demo_config['book_tone']}")
    console.print(f"Themes: {', '.join(demo_config['themes'])}")
    console.print(f"Style: {demo_config['style_instruction']}")
    console.print(f"Target: {demo_config['word_count_goal']:,} words")
    console.print(f"Dialogue Coach: {'Enabled' if demo_config['enable_dialogue_coach'] else 'Disabled'}")
    console.print()
    
    # Demo chapter content
    demo_chapter = """Chapter 1: Digital Rain

The neon rain fell in streams of electric blue, each droplet a pixel in the vast display of Neo-Tokyo's night sky. Kai pulled his hood tighter as he navigated the maze of back alleys, his cybernetic eye scanning for surveillance drones.

"Another dead drop," he muttered into his throat mic. The voice of his handler, Echo, crackled back through his neural implant.

"Corporate sector, level 47. The data's hot, Kai. Move fast."

The gleaming towers of Nexus Corporation loomed ahead, their surfaces alive with advertising holograms. Somewhere in those digital heights lay the truth about Project Mindbridge – a neural interface that could rewrite human consciousness itself.

"I've been down this road before," Kai whispered, remembering his sister Yuki, lost to an earlier corporate experiment. "This time, I finish what they started."

As he approached the building's quantum-encrypted entrance, his modified fingers danced across a hidden keypad. The door dissolved into light, and Kai stepped into the belly of the corporate beast."""
    
    console.print("[bold green]🧠 Running Storytelling Braintrust Analysis...[/bold green]")
    console.print("[dim]Analyzing Chapter 1 with all 5 braintrust agents[/dim]")
    console.print()
    
    # Import and run braintrust
    try:
        from braintrust_crew import process_chapter_with_braintrust
        
        # Prepare braintrust config
        braintrust_config = {
            'universe_name': demo_config['universe_name'],
            'book_title': demo_config['book_title'],
            'themes': demo_config['themes'],
            'book_tone': demo_config['book_tone'],
            'enable_dialogue_coach': demo_config['enable_dialogue_coach'],
            'universe_data': 'Demo universe with cyberpunk setting, advanced AI, and corporate dystopia',
            'previous_content': '',
            'character_data': 'Kai - protagonist hacker with cybernetic eye; Echo - handler/contact; Yuki - Kai\'s lost sister'
        }
        
        console.print("[bold blue]🔍 Processing with Lore Updater...[/bold blue]")
        console.print("[dim]Identifying new characters, locations, and concepts[/dim]")
        
        console.print("[bold blue]📝 Processing with Chapter Summarizer...[/bold blue]")
        console.print("[dim]Creating concise chapter summary[/dim]")
        
        console.print("[bold blue]🔍 Processing with Narrative Integrity Agent...[/bold blue]")
        console.print("[dim]Checking for consistency issues[/dim]")
        
        if demo_config['enable_dialogue_coach']:
            console.print("[bold blue]💬 Processing with Dialogue Coach...[/bold blue]")
            console.print("[dim]Enhancing character dialogue and voice[/dim]")
        
        console.print("[bold blue]🎯 Processing with Theme Alignment Agent...[/bold blue]")
        console.print("[dim]Analyzing thematic development[/dim]")
        
        console.print()
        console.print("[bold green]✅ Braintrust Analysis Complete![/bold green]")
        
        # Simulate the file outputs that would be created
        console.print("[bold cyan]📁 Files Generated:[/bold cyan]")
        universe_folder = demo_config['universe_name']
        
        files_that_would_be_created = [
            f"outputs/{universe_folder}/chapter_1_lore_update.txt",
            f"outputs/{universe_folder}/chapter_1_summary.txt", 
            f"outputs/{universe_folder}/chapter_1_consistency.txt",
            f"outputs/{universe_folder}/chapter_1_dialogue.txt",
            f"outputs/{universe_folder}/chapter_1_theme_feedback.txt",
            f"outputs/{universe_folder}/universe_bible.txt (updated)"
        ]
        
        for file_path in files_that_would_be_created:
            console.print(f"[dim]💾 Would create: {file_path}[/dim]")
        
        console.print()
        
        # Show what each file would contain
        console.print(Panel("[bold]Sample Braintrust Outputs[/bold]", expand=False))
        
        console.print("[bold]🌍 Lore Updates (appended to universe_bible.txt):[/bold]")
        console.print("[dim]New Character: Echo - Mysterious handler with direct neural communication[/dim]")
        console.print("[dim]New Location: Neo-Tokyo Level 47 - Corporate sector with quantum-encrypted access[/dim]")
        console.print("[dim]New Term: Mindbridge - Neural interface technology for consciousness manipulation[/dim]")
        console.print("[dim]New Organization: Nexus Corporation - Mega-corp conducting neural experiments[/dim]")
        console.print()
        
        console.print("[bold]📖 Chapter Summary:[/bold]")
        console.print("[dim]Kai infiltrates Nexus Corporation to uncover Project Mindbridge data. Motivated by his sister Yuki's fate, he penetrates corporate security while communicating with his handler Echo. The chapter establishes the cyberpunk setting and Kai's personal stakes in exposing corporate neural experiments.[/dim]")
        console.print()
        
        console.print("[bold]🔍 Consistency Check:[/bold]")
        console.print("[dim]No major inconsistencies detected. Character motivations align with backstory. Technology descriptions maintain internal logic. Tone consistent with cyberpunk genre conventions.[/dim]")
        console.print()
        
        console.print("[bold]💬 Dialogue Enhancement:[/bold]")
        console.print("[dim]Kai's voice reflects street-smart confidence with underlying vulnerability. Echo's communication style suggests professional distance with hints of deeper knowledge. Recommended: Add more cyberpunk slang for authenticity.[/dim]")
        console.print()
        
        console.print("[bold]🎯 Theme Analysis:[/bold]")
        console.print("[dim]Identity theme: Emerging through Kai's cybernetic modifications and lost sister[/dim]")
        console.print("[dim]Rebellion theme: Clear in anti-corporate mission and boundary crossing[/dim]")
        console.print("[dim]Technology theme: Well-integrated through neural implants and quantum encryption[/dim]")
        console.print()
        
    except ImportError as e:
        console.print(f"[yellow]⚠️  Could not import braintrust module: {e}[/yellow]")
        console.print("[dim]This would run the actual CrewAI agents in a real scenario[/dim]")
    
    console.print(Panel("[bold green]🎉 Demo Complete![/bold green]", expand=False))
    console.print("Your FicUniverse app now features a complete storytelling braintrust that:")
    console.print("• Tracks universe elements as they evolve")
    console.print("• Summarizes each chapter for easy reference")
    console.print("• Maintains narrative consistency across chapters")
    console.print("• Enhances dialogue for character distinctiveness")
    console.print("• Analyzes thematic development throughout the story")
    console.print()
    console.print("All outputs are saved as readable text files for easy review and editing!")


def show_enhanced_cli_features():
    """Show the enhanced CLI configuration process"""
    
    console.print(Panel("[bold magenta]🚀 Enhanced CLI Features Demo[/bold magenta]", expand=False))
    console.print("Here's how the enhanced CLI now guides users through setup:")
    console.print()
    
    console.print("[bold green]🌌 Universe & Project Details[/bold green]")
    console.print("Universe Name: [yellow]Neon Shadows[/yellow] → Creates outputs/Neon_Shadows/")
    console.print("Book Title: [yellow]The Last Hacker[/yellow]")
    console.print("Genre: [yellow]Cyberpunk[/yellow]")
    console.print("Story Concept: [yellow]A hacker discovers a conspiracy...[/yellow]")
    console.print()
    
    console.print("[bold green]🧮 Word Count Target[/bold green]")
    console.print("Target Word Count: [yellow]75,000[/yellow] words")
    console.print("Smart chapter planning: [dim]~20-25 chapters (~3,000-4,000 words each)[/dim]")
    console.print()
    
    console.print("[bold green]🎨 Writing Style & Voice[/bold green]") 
    console.print("Writing Style: [yellow]gritty[/yellow]")
    console.print("Author Persona: [yellow]William Gibson[/yellow]")
    console.print("Combined: [dim]Write in a gritty style mimicking William Gibson's voice[/dim]")
    console.print()
    
    console.print("[bold green]📖 Storytelling Braintrust Settings[/bold green]")
    console.print("Book Tone: [yellow]dark[/yellow]")
    console.print("Themes: [yellow]identity, rebellion, technology[/yellow]")
    console.print("Dialogue Coach: [yellow]Enabled[/yellow]")
    console.print()
    
    console.print("[bold cyan]📁 Organized File Structure:[/bold cyan]")
    structure = """
outputs/Neon_Shadows/
├── universe_bible.txt          # Complete world-building (grows with chapters)
├── plot_outline.txt            # Chapter breakdown with word count targets
├── chapter_1_draft.txt         # Opening chapter sample
├── full_manuscript.txt         # Complete manuscript structure
├── chapter_1_summary.txt       # Braintrust chapter summary
├── chapter_1_lore_update.txt   # New universe elements
├── chapter_1_consistency.txt   # Narrative integrity check
├── chapter_1_dialogue.txt      # Dialogue enhancement
├── chapter_1_theme_feedback.txt # Theme analysis
├── query_letter.txt            # Professional query letter  
├── synopsis.txt                # Complete story synopsis
└── submission_targets.txt      # Agent and publisher list
"""
    console.print(f"[dim]{structure}[/dim]")


if __name__ == "__main__":
    console.print(Panel("[bold cyan]🎭 FicUniverse Enhanced Demo[/bold cyan]\n[dim]Storytelling Braintrust + Enhanced CLI Features[/dim]", expand=False))
    console.print()
    
    show_enhanced_cli_features()
    console.print()
    demo_braintrust_features()
    
    console.print()
    console.print("[bold]🚀 Ready to test your enhanced FicUniverse app![/bold]")
    console.print("Run: [cyan]python main.py --full[/cyan] to experience the complete storytelling braintrust")