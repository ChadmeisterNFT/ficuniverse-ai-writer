#!/usr/bin/env python3
"""
AI-Powered Fiction Writing Pipeline using CrewAI
Main entry point for the multi-agent fiction writing system.
"""

import argparse
import os
import sys
import json
from pathlib import Path
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich import print as rprint

# Load environment variables
load_dotenv()

# Import our custom modules
from crews import Stage1Crew, Stage2Crew, Stage3Crew
from utils import save_output, save_output_legacy, load_project, ensure_project_dir, validate_api_key, sanitize_filename

console = Console()

def display_banner():
    """Display the application banner"""
    banner = Text("🎭 AI Fiction Writing Pipeline", style="bold magenta")
    subtitle = Text("Powered by CrewAI - From World-Building to Manuscript Submission", style="italic cyan")
    
    console.print(Panel.fit(f"{banner}\n{subtitle}", border_style="bright_blue"))
    console.print()

def get_user_input():
    """Get comprehensive project configuration from user"""
    console.print("[bold cyan]📝 Fiction Writing Project Configuration[/bold cyan]")
    console.print()
    
    # 🌌 1. Universe & Project Naming
    console.print("[bold green]🌌 Universe & Project Details[/bold green]")
    universe_name = console.input("[yellow]Enter your Universe Name (e.g., 'The Eclipse War', 'Mystic Realms'): [/yellow]").strip()
    if not universe_name:
        console.print("[red]⚠️ Universe name is required![/red]")
        sys.exit(1)
    
    book_title = console.input("[yellow]Enter Book Title (optional, press enter to skip): [/yellow]").strip()
    if not book_title:
        book_title = f"{universe_name} - Book 1"
        console.print(f"[dim]Using default book title: {book_title}[/dim]")
    
    # Genre selection
    genre = console.input("[yellow]Enter the genre for your story (e.g., Fantasy, Sci-Fi, Mystery): [/yellow]").strip()
    if not genre:
        genre = "Fantasy"
        console.print(f"[dim]Using default genre: {genre}[/dim]")
    
    # Story concept
    concept = console.input("[yellow]Enter your story concept or world idea: [/yellow]").strip()
    if not concept:
        console.print("[red]⚠️ Story concept is required![/red]")
        sys.exit(1)
    
    console.print()
    
    # 🧮 2. Word Count Goal
    console.print("[bold green]🧮 Word Count Target[/bold green]")
    word_count_input = console.input("[yellow]Enter target word count for the book (e.g., 50000, 80000) [default: 50000]: [/yellow]").strip()
    
    try:
        word_count_goal = int(word_count_input) if word_count_input else 50000
        if word_count_goal < 1000:
            console.print("[yellow]⚠️ Word count seems low, setting minimum to 10,000[/yellow]")
            word_count_goal = 10000
    except ValueError:
        console.print("[yellow]⚠️ Invalid word count, using default: 50,000[/yellow]")
        word_count_goal = 50000
    
    console.print(f"[dim]Target word count: {word_count_goal:,} words[/dim]")
    console.print()
    
    # 🎨 3. Writing Style & Author Persona
    console.print("[bold green]🎨 Writing Style & Voice[/bold green]")
    writing_style = console.input("[yellow]Enter desired writing style (e.g., poetic, minimalist, gritty, descriptive) [optional]: [/yellow]").strip()
    
    author_persona = console.input("[yellow]Enter author persona to emulate (e.g., Tolkien, Murakami, Neil Gaiman) [optional]: [/yellow]").strip()
    
    # Combine style and persona
    style_instruction = ""
    if writing_style and author_persona:
        style_instruction = f"Write in a {writing_style} style mimicking {author_persona}'s voice"
    elif writing_style:
        style_instruction = f"Write in a {writing_style} style"
    elif author_persona:
        style_instruction = f"Write mimicking {author_persona}'s voice and style"
    else:
        style_instruction = "Write in an engaging, immersive style appropriate for the genre"
    
    console.print(f"[dim]Style instruction: {style_instruction}[/dim]")
    console.print()
    
    # 📖 4. Storytelling Braintrust Configuration
    console.print("[bold green]📖 Storytelling Braintrust Settings[/bold green]")
    
    # Book tone
    book_tone = console.input("[yellow]Enter the emotional tone of your book (e.g., dark, hopeful, surreal, mysterious) [optional]: [/yellow]").strip()
    if not book_tone:
        book_tone = "balanced"
        console.print(f"[dim]Using default tone: {book_tone}[/dim]")
    
    # Key themes to track
    themes_input = console.input("[yellow]Enter key themes to track (comma-separated, e.g., redemption, survival, identity): [/yellow]").strip()
    if themes_input:
        themes = [theme.strip() for theme in themes_input.split(',') if theme.strip()]
    else:
        themes = ["growth", "conflict"]
        console.print(f"[dim]Using default themes: {', '.join(themes)}[/dim]")
    
    # Dialogue coaching option
    enable_dialogue_coach = console.input("[yellow]Enable Dialogue Coach for enhanced character voices? (y/n) [default: y]: [/yellow]").strip().lower()
    enable_dialogue_coach = enable_dialogue_coach in ['y', 'yes', ''] 
    
    console.print(f"[dim]Book tone: {book_tone}[/dim]")
    console.print(f"[dim]Themes to track: {', '.join(themes)}[/dim]")
    console.print(f"[dim]Dialogue coach: {'Enabled' if enable_dialogue_coach else 'Disabled'}[/dim]")
    console.print()
    
    return {
        'universe_name': universe_name,
        'book_title': book_title,
        'genre': genre,
        'concept': concept,
        'word_count_goal': word_count_goal,
        'writing_style': writing_style,
        'author_persona': author_persona,
        'style_instruction': style_instruction,
        'book_tone': book_tone,
        'themes': themes,
        'enable_dialogue_coach': enable_dialogue_coach
    }

def run_stage_1(config, project_dir):
    """Run Stage 1: Universe Bible Creation"""
    console.print(Panel("[bold green]🌍 Stage 1: Universe Bible Creation[/bold green]", expand=False))
    console.print("Activating agents: Lore Architect, Character Smith, Conflict Designer, Theme Tracker")
    console.print(f"[dim]Universe: {config['universe_name']} | Genre: {config['genre']}[/dim]")
    console.print()
    
    try:
        crew = Stage1Crew(config['genre'], config['concept'])
        with console.status("[bold green]Creating your fictional universe..."):
            result = crew.run()
        
        # Save results in multiple formats
        universe_folder = sanitize_filename(config['universe_name'])
        
        # Save as organized text files
        save_output(universe_folder, "universe_bible.txt", result)
        
        # Save legacy JSON format for backward compatibility
        output_file = project_dir / "stage1_universe_bible.json"
        save_output_legacy(result, output_file)
        
        console.print(f"[bold green]✅ Stage 1 Complete![/bold green]")
        console.print(f"[dim]Universe files saved to: outputs/{universe_folder}/[/dim]")
        console.print()
        
        # Display summary
        if isinstance(result, dict):
            world_name = result.get('world_name', config['universe_name'])
            console.print(Panel(f"[bold]Universe Created:[/bold] {world_name}", 
                              title="Summary", border_style="green"))
        
        return result
        
    except Exception as e:
        console.print(f"[bold red]❌ Error in Stage 1: {str(e)}[/bold red]")
        return None

def run_stage_2(config, project_dir, universe_data=None):
    """Run Stage 2: Story Planning & Writing with Storytelling Braintrust"""
    console.print(Panel("[bold blue]📖 Stage 2: Story Planning & Writing with Braintrust[/bold blue]", expand=False))
    console.print("Activating agents: Plot Strategist, Scene Weaver, Continuity Checker, Editor Agent")
    console.print(f"[bold green]+ Storytelling Braintrust: Lore Updater, Chapter Summarizer, Narrative Integrity, Theme Alignment{'+ Dialogue Coach' if config.get('enable_dialogue_coach') else ''}[/bold green]")
    console.print(f"[dim]Target: {config['word_count_goal']:,} words | Style: {config['style_instruction']}[/dim]")
    console.print(f"[dim]Themes: {', '.join(config.get('themes', []))} | Tone: {config.get('book_tone', 'balanced')}[/dim]")
    console.print()
    
    try:
        # Pass enhanced configuration to crew
        enhanced_config = {
            'genre': config['genre'],
            'concept': config['concept'],
            'universe_name': config['universe_name'],
            'book_title': config['book_title'],
            'word_count_goal': config['word_count_goal'],
            'style_instruction': config['style_instruction'],
            'universe_data': universe_data
        }
        
        # Run main Story Planning & Writing crew
        crew = Stage2Crew(enhanced_config)
        with console.status("[bold blue]Crafting your story..."):
            result = crew.run()
        
        # Save initial results in multiple formats
        universe_folder = sanitize_filename(config['universe_name'])
        
        # Save as organized text files
        save_output(universe_folder, "plot_outline.txt", result.get('plot_outline', ''))
        save_output(universe_folder, "chapter_1_draft.txt", result.get('chapter_1', ''))
        save_output(universe_folder, "full_manuscript.txt", result.get('full_text', ''))
        
        # Process chapters with Storytelling Braintrust
        console.print("[bold green]🧠 Activating Storytelling Braintrust...[/bold green]")
        console.print("[dim]Enhancing chapters with lore tracking, summaries, consistency checks, and theme analysis[/dim]")
        
        # Import braintrust functionality
        from braintrust_crew import process_chapter_with_braintrust
        
        # Extract chapters for braintrust processing
        chapters = extract_chapters_from_result(result)
        braintrust_results = []
        
        if chapters:
            for i, chapter_content in enumerate(chapters, 1):
                console.print(f"[dim]🔍 Processing Chapter {i} with braintrust...[/dim]")
                
                # Prepare braintrust config
                braintrust_config = {
                    'universe_name': config['universe_name'],
                    'book_title': config['book_title'],
                    'themes': config.get('themes', []),
                    'book_tone': config.get('book_tone', 'balanced'),
                    'enable_dialogue_coach': config.get('enable_dialogue_coach', True),
                    'universe_data': str(universe_data) if universe_data else '',
                    'previous_content': '\n'.join(chapters[:i-1]) if i > 1 else '',
                    'character_data': str(universe_data.get('deliverables', {}).get('characters', '')) if universe_data else ''
                }
                
                try:
                    with console.status(f"[bold green]Analyzing Chapter {i}..."):
                        braintrust_result = process_chapter_with_braintrust(
                            chapter_content, i, braintrust_config
                        )
                    braintrust_results.append(braintrust_result)
                    
                    # Display what was saved
                    if braintrust_result.get('files_saved'):
                        for enhancement_type, filename in braintrust_result['files_saved'].items():
                            console.print(f"[dim]💾 Saved: {filename}[/dim]")
                    
                except Exception as e:
                    console.print(f"[yellow]⚠️ Chapter {i} braintrust analysis failed: {str(e)}[/yellow]")
                    continue
        
        # Save legacy JSON format
        output_file = project_dir / "stage2_manuscript.json"
        save_output_legacy(result, output_file)
        
        console.print(f"[bold green]✅ Stage 2 Complete with Braintrust Enhancement![/bold green]")
        console.print(f"[dim]Manuscript files saved to: outputs/{universe_folder}/[/dim]")
        console.print(f"[dim]Braintrust enhancements: {len(braintrust_results)} chapters analyzed[/dim]")
        console.print()
        
        # Display enhanced summary
        if isinstance(result, dict):
            word_count = result.get('word_count', 'Unknown')
            chapters_count = result.get('chapter_count', len(chapters) if chapters else 'Unknown')
            enhanced_files = sum(len(br.get('files_saved', {})) for br in braintrust_results)
            console.print(Panel(
                f"[bold]{config['book_title']}[/bold]\n"
                f"Completed: {word_count} words across {chapters_count} chapters\n"
                f"Braintrust enhancements: {enhanced_files} analysis files generated\n"
                f"Themes tracked: {', '.join(config.get('themes', []))}", 
                title="Enhanced Manuscript Summary", border_style="blue"
            ))
        
        # Combine results
        enhanced_result = result.copy() if isinstance(result, dict) else {}
        enhanced_result['braintrust_results'] = braintrust_results
        enhanced_result['enhanced_files_count'] = enhanced_files
        
        return enhanced_result
        
    except Exception as e:
        console.print(f"[bold red]❌ Error in Enhanced Stage 2: {str(e)}[/bold red]")
        return None


def extract_chapters_from_result(result):
    """Extract individual chapters from Stage 2 crew result"""
    try:
        # This is a simplified extraction - you might need to adjust based on actual crew output format
        if isinstance(result, dict):
            # Look for chapter content in various possible keys
            full_text = result.get('full_text', '')
            chapter_1 = result.get('chapter_1', '')
            
            if full_text and 'Chapter' in full_text:
                # Split by chapter markers
                chapters = []
                parts = full_text.split('Chapter')
                for i, part in enumerate(parts[1:], 1):  # Skip first empty part
                    if part.strip():
                        chapters.append(f"Chapter {i}\n{part.strip()}")
                return chapters
            elif chapter_1:
                # Just return the first chapter for now
                return [chapter_1]
            
        # Fallback: create a sample chapter for demonstration
        return [f"This is a sample chapter for braintrust processing. In a real implementation, this would be the actual chapter content generated by the Scene Weaver agent."]
        
    except Exception as e:
        console.print(f"[yellow]⚠️ Could not extract chapters: {str(e)}[/yellow]")
        return []

def run_stage_3(config, project_dir, manuscript_data=None):
    """Run Stage 3: Publishing Preparation"""
    console.print(Panel("[bold magenta]📬 Stage 3: Publishing Preparation[/bold magenta]", expand=False))
    console.print("Activating agents: Query Builder, Market Mapper, Submissions Manager")
    console.print(f"[dim]Book: {config['book_title']} | Genre: {config['genre']}[/dim]")
    console.print()
    
    try:
        # Pass enhanced configuration to crew
        enhanced_config = {
            'genre': config['genre'],
            'concept': config['concept'],
            'universe_name': config['universe_name'],
            'book_title': config['book_title'],
            'word_count_goal': config['word_count_goal'],
            'manuscript_data': manuscript_data
        }
        
        crew = Stage3Crew(enhanced_config)
        with console.status("[bold magenta]Preparing for submission..."):
            result = crew.run()
        
        # Save results in multiple formats
        universe_folder = sanitize_filename(config['universe_name'])
        
        # Save as organized text files
        save_output(universe_folder, "query_letter.txt", result.get('query_letter', ''))
        save_output(universe_folder, "synopsis.txt", result.get('synopsis', ''))
        save_output(universe_folder, "submission_targets.txt", result.get('submission_list', ''))
        
        # Save legacy JSON format
        output_file = project_dir / "stage3_submission_package.json"
        save_output_legacy(result, output_file)
        
        console.print(f"[bold green]✅ Stage 3 Complete![/bold green]")
        console.print(f"[dim]Submission files saved to: outputs/{universe_folder}/[/dim]")
        console.print()
        
        # Display summary
        if isinstance(result, dict):
            targets = result.get('submission_targets', [])
            console.print(Panel(f"[bold]{config['book_title']}[/bold]\nReady for submission to {len(targets)} potential publishers/agents", 
                              title="Submission Package", border_style="magenta"))
        
        return result
        
    except Exception as e:
        console.print(f"[bold red]❌ Error in Stage 3: {str(e)}[/bold red]")
        return None

def run_full_pipeline(config, project_dir):
    """Run all three stages sequentially"""
    console.print(Panel("[bold yellow]🚀 Running Full Fiction Writing Pipeline[/bold yellow]", expand=False))
    console.print(f"[dim]Universe: {config['universe_name']} | Book: {config['book_title']}[/dim]")
    console.print(f"[dim]Target: {config['word_count_goal']:,} words | Style: {config['style_instruction']}[/dim]")
    console.print()
    
    # Stage 1
    universe_data = run_stage_1(config, project_dir)
    if not universe_data:
        return False
    
    # Stage 2
    manuscript_data = run_stage_2(config, project_dir, universe_data)
    if not manuscript_data:
        return False
    
    # Stage 3
    submission_data = run_stage_3(config, project_dir, manuscript_data)
    if not submission_data:
        return False
    
    universe_folder = sanitize_filename(config['universe_name'])
    console.print(Panel("[bold green]🎉 Full Pipeline Complete![/bold green]", expand=False))
    console.print(f"[dim]All outputs saved in: outputs/{universe_folder}/ and {project_dir}[/dim]")
    return True

def main():
    """Main application entry point"""
    parser = argparse.ArgumentParser(
        description="AI-Powered Fiction Writing Pipeline using CrewAI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --stage 1           # Run only Stage 1 (Universe Bible)
  python main.py --stage 2           # Run only Stage 2 (Story Writing)
  python main.py --stage 3           # Run only Stage 3 (Publishing Prep)
  python main.py --full              # Run all stages sequentially
        """
    )
    
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--stage", type=int, choices=[1, 2, 3], 
                      help="Run specific stage (1: Universe Bible, 2: Story Writing, 3: Publishing Prep)")
    group.add_argument("--full", action="store_true", 
                      help="Run complete pipeline (all stages)")
    
    args = parser.parse_args()
    
    display_banner()
    
    # Validate API key
    if not validate_api_key():
        console.print("[bold red]❌ OpenAI API key not found![/bold red]")
        console.print("Please set your OPENAI_API_KEY in the .env file or as an environment variable.")
        console.print("See README.md for setup instructions.")
        sys.exit(1)
    
    # Get comprehensive user configuration
    config = get_user_input()
    
    # Create project directory
    project_dir = ensure_project_dir(config['concept'])
    universe_folder = sanitize_filename(config['universe_name'])
    
    console.print(f"[dim]Project directory: {project_dir}[/dim]")
    console.print(f"[dim]Universe outputs: outputs/{universe_folder}/[/dim]")
    console.print()
    
    try:
        if args.full:
            success = run_full_pipeline(config, project_dir)
            sys.exit(0 if success else 1)
        
        elif args.stage == 1:
            result = run_stage_1(config, project_dir)
            sys.exit(0 if result else 1)
        
        elif args.stage == 2:
            # Try to load universe data from Stage 1
            universe_file = project_dir / "stage1_universe_bible.json"
            universe_data = load_project(universe_file) if universe_file.exists() else None
            
            if not universe_data:
                console.print("[yellow]⚠️ No universe data found from Stage 1. Running with concept only.[/yellow]")
            
            result = run_stage_2(config, project_dir, universe_data)
            sys.exit(0 if result else 1)
        
        elif args.stage == 3:
            # Try to load manuscript data from Stage 2
            manuscript_file = project_dir / "stage2_manuscript.json"
            manuscript_data = load_project(manuscript_file) if manuscript_file.exists() else None
            
            if not manuscript_data:
                console.print("[yellow]⚠️ No manuscript data found from Stage 2. Running with concept only.[/yellow]")
            
            result = run_stage_3(config, project_dir, manuscript_data)
            sys.exit(0 if result else 1)
    
    except KeyboardInterrupt:
        console.print("\n[yellow]⚠️ Operation cancelled by user.[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[bold red]❌ Unexpected error: {str(e)}[/bold red]")
        sys.exit(1)

if __name__ == "__main__":
    main()
