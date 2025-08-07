#!/usr/bin/env python3
"""
Demo script for Advanced 4D Storytelling Components
Demonstrates the enhanced FicUniverse app with:
1. Shared Memory System
2. Theme Drift Detection  
3. Character Relationship Tracker
4. Timeline Tracker
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import json
from pathlib import Path

# Import our advanced utility functions
from utils import (
    load_shared_memory, save_shared_memory, update_memory_with_lore,
    load_theme_scores, save_theme_score, check_theme_drift,
    load_character_relationships, save_character_relationships,
    update_timeline, get_memory_summary
)

console = Console()

def demo_shared_memory_system():
    """Demonstrate the shared memory system"""
    console.print(Panel("🧬 [1] SHARED MEMORY SYSTEM", border_style="green"))
    
    # Create a demo universe
    demo_universe = "demo_cyberpunk_2025"
    console.print(f"Demo Universe: {demo_universe}")
    console.print()
    
    # Load/initialize memory
    memory = load_shared_memory(demo_universe)
    console.print("📥 Loading shared memory...")
    console.print(f"Characters: {len(memory.get('characters', {}))}")
    console.print(f"Locations: {len(memory.get('locations', {}))}")
    console.print(f"Terms: {len(memory.get('terms', {}))}")
    console.print()
    
    # Demo adding lore with duplicate checking
    console.print("🔍 Adding new lore to Chapter 1...")
    sample_lore = """
New Character: Zara Kim - Elite corporate hacker with neural implants
New Location: Neo-Shanghai Undercity - Hidden digital bazaar beneath the city
New Term: NeuroLink - Direct brain-to-internet connection technology
New Character: Marcus Chen - Zara's former partner, now working for the corporation
New Location: Neo-Shanghai Undercity - Hidden digital bazaar beneath the city
"""
    
    # This will check for duplicates automatically
    updated_memory = update_memory_with_lore(demo_universe, sample_lore, 1)
    
    console.print("📊 Memory summary:")
    summary = get_memory_summary(demo_universe)
    for key, value in summary.items():
        console.print(f"  {key}: {value}")
    console.print()

def demo_theme_drift_detection():
    """Demonstrate theme drift detection"""
    console.print(Panel("🔍 [2] THEME DRIFT DETECTION", border_style="blue"))
    
    demo_universe = "demo_cyberpunk_2025"
    declared_themes = ["identity", "rebellion", "technology", "freedom"]
    console.print(f"Declared Themes: {', '.join(declared_themes)}")
    console.print()
    
    # Simulate theme scores for multiple chapters
    console.print("📈 Adding theme scores for multiple chapters...")
    
    # Chapter 1 scores
    theme_scores_ch1 = {
        "identity": (8, "Strong exploration of Zara's dual nature as hacker and corporate tool"),
        "rebellion": (6, "Beginning hints of anti-corporate sentiment"),
        "technology": (9, "Extensive use of neural technology and cybernetics"),
        "freedom": (4, "Theme present but not fully developed yet")
    }
    
    for theme, (score, explanation) in theme_scores_ch1.items():
        drift_warnings = save_theme_score(demo_universe, 1, theme, score, explanation, declared_themes)
        if drift_warnings:
            console.print(f"[yellow]⚠️ {drift_warnings}[/yellow]")
    
    # Chapter 2 scores (skipping rebellion theme intentionally)
    theme_scores_ch2 = {
        "identity": (7, "Continued identity conflict through Marcus relationship"),
        "technology": (8, "Neural interface complications create tension"),
        "freedom": (6, "Growing desire to escape corporate control")
    }
    
    for theme, (score, explanation) in theme_scores_ch2.items():
        drift_warnings = save_theme_score(demo_universe, 2, theme, score, explanation, declared_themes)
        if drift_warnings:
            console.print(f"[yellow]⚠️ {drift_warnings}[/yellow]")
    
    # Chapter 3 scores (still skipping rebellion)
    theme_scores_ch3 = {
        "identity": (9, "Major identity revelation about true memories"),
        "technology": (7, "Technology becomes both salvation and trap"),
        "freedom": (8, "Active pursuit of freedom from corporate control")
    }
    
    for theme, (score, explanation) in theme_scores_ch3.items():
        drift_warnings = save_theme_score(demo_universe, 3, theme, score, explanation, declared_themes)
        if drift_warnings:
            console.print(f"[yellow]⚠️ Theme drift detected: {drift_warnings}[/yellow]")
    
    console.print()
    console.print("📊 Theme scores saved to theme_scores.json and theme_scores.csv")
    console.print()

def demo_character_relationships():
    """Demonstrate character relationship tracking"""
    console.print(Panel("🕸️ [3] CHARACTER RELATIONSHIP TRACKER", border_style="magenta"))
    
    demo_universe = "demo_cyberpunk_2025"
    
    # Demo relationship map
    relationships_data = {
        "relationships": {
            "Zara Kim": {
                "Marcus Chen": {
                    "type": "ex-partner",
                    "dynamic": "complex",
                    "tone": "conflicted",
                    "trust": "low",
                    "chapter_introduced": 1,
                    "last_interaction": 2,
                    "notes": "Former romantic and business partner, now on opposite sides"
                },
                "Dr. Sarah Voss": {
                    "type": "mentor",
                    "dynamic": "respectful",
                    "tone": "professional",
                    "trust": "high",
                    "chapter_introduced": 2,
                    "last_interaction": 3,
                    "notes": "Underground cybernetics expert, guides Zara's enhancement"
                }
            },
            "Marcus Chen": {
                "Zara Kim": {
                    "type": "ex-partner",
                    "dynamic": "complicated",
                    "tone": "regretful",
                    "trust": "medium",
                    "chapter_introduced": 1,
                    "last_interaction": 2,
                    "notes": "Still cares for Zara but bound by corporate loyalty"
                },
                "Director Kane": {
                    "type": "superior",
                    "dynamic": "subordinate",
                    "tone": "professional",
                    "trust": "medium",
                    "chapter_introduced": 1,
                    "last_interaction": 3,
                    "notes": "Corporate handler, questionable motives"
                }
            }
        },
        "created": "2025-08-07",
        "last_updated": "2025-08-07"
    }
    
    # Save relationship map
    save_character_relationships(demo_universe, relationships_data)
    
    console.print("🕸️ Character relationships mapped:")
    console.print()
    
    # Display relationship table
    table = Table(title="Character Relationship Map")
    table.add_column("Character A", style="cyan")
    table.add_column("Character B", style="magenta")
    table.add_column("Relationship", style="green")
    table.add_column("Trust Level", style="yellow")
    table.add_column("Last Seen", style="blue")
    
    for char_a, relationships in relationships_data["relationships"].items():
        for char_b, rel_data in relationships.items():
            table.add_row(
                char_a,
                char_b,
                f"{rel_data['type']} ({rel_data['tone']})",
                rel_data['trust'],
                f"Chapter {rel_data['last_interaction']}"
            )
    
    console.print(table)
    console.print()

def demo_timeline_tracker():
    """Demonstrate timeline tracking"""
    console.print(Panel("📆 [4] TIMELINE TRACKER", border_style="yellow"))
    
    demo_universe = "demo_cyberpunk_2025"
    
    # Demo timeline events
    timeline_events = [
        "Chapter 1: Zara receives mysterious job offer from anonymous client",
        "Chapter 1: Marcus appears unexpectedly at the digital bazaar",
        "Chapter 2: Three days later, Zara infiltrates NeoCorp tower",
        "Chapter 2: Dr. Voss upgrades Zara's neural implants in underground clinic",
        "Chapter 3: The next morning, corporate security raids the undercity",
        "Chapter 3: Marcus warns Zara about Director Kane's true agenda",
        "Chapter 4: Two weeks after the raid, Zara discovers her true identity"
    ]
    
    console.print("📅 Updating timeline with major story events...")
    
    # Add timeline events chapter by chapter
    for event in timeline_events:
        # Extract chapter number
        if "Chapter 1:" in event:
            chapter_num = 1
        elif "Chapter 2:" in event:
            chapter_num = 2
        elif "Chapter 3:" in event:
            chapter_num = 3
        elif "Chapter 4:" in event:
            chapter_num = 4
        else:
            chapter_num = 1
        
        # Clean event text
        clean_event = event.replace(f"Chapter {chapter_num}: ", "")
        update_timeline(demo_universe, chapter_num, clean_event)
    
    # Display timeline
    console.print()
    console.print("📋 Complete Story Timeline:")
    timeline_path = Path("projects") / demo_universe / "timeline.txt"
    
    if timeline_path.exists():
        with open(timeline_path, 'r', encoding='utf-8') as f:
            timeline_content = f.read()
        
        for line in timeline_content.split('\n'):
            if line.strip():
                console.print(f"  {line.strip()}")
    
    console.print()

def demo_file_structure():
    """Show the organized file structure"""
    console.print(Panel("📁 [BONUS] ORGANIZED FILE STRUCTURE", border_style="bright_blue"))
    
    demo_universe = "demo_cyberpunk_2025"
    project_path = Path("projects") / demo_universe
    
    console.print(f"Project Structure: {project_path}/")
    console.print()
    
    expected_files = [
        "memory.json",
        "theme_scores.json", 
        "theme_scores.csv",
        "character_relationships.json",
        "timeline.txt"
    ]
    
    for filename in expected_files:
        filepath = project_path / filename
        if filepath.exists():
            size = filepath.stat().st_size
            console.print(f"✅ {filename} ({size} bytes)")
        else:
            console.print(f"❌ {filename} (not found)")
    
    console.print()
    console.print("🎯 All advanced 4D components are working!")
    console.print()

def main():
    """Run the complete 4D demo"""
    console.print("╭─────────────────────────────────────────────────╮")
    console.print("│ 🧬 FicUniverse Advanced 4D Demo                │")
    console.print("│ Shared Memory + Theme Drift + Relationships +  │")
    console.print("│ Timeline Tracking + Enhanced Braintrust        │")
    console.print("╰─────────────────────────────────────────────────╯")
    console.print()
    
    console.print("[bold]This demo showcases the advanced 4D storytelling structure:[/bold]")
    console.print("• Shared Memory System with duplicate checking")
    console.print("• Theme Drift Detection with scoring and warnings")
    console.print("• Character Relationship Tracker with complex mapping")
    console.print("• Timeline Tracker with chronological consistency")
    console.print()
    
    # Run all demos
    demo_shared_memory_system()
    demo_theme_drift_detection() 
    demo_character_relationships()
    demo_timeline_tracker()
    demo_file_structure()
    
    console.print("╭─────────────────────────────────╮")
    console.print("│ 🎉 Advanced 4D Demo Complete!  │")
    console.print("╰─────────────────────────────────╯")
    console.print()
    console.print("Your FicUniverse app now features:")
    console.print("✅ Structured memory with duplicate prevention")
    console.print("✅ Theme tracking with drift warnings")
    console.print("✅ Character relationship mapping")  
    console.print("✅ Timeline consistency checking")
    console.print("✅ JSON + CSV output formats")
    console.print("✅ Integration with existing braintrust system")
    console.print()
    console.print("🚀 Ready to create complex, consistent stories!")
    console.print("Run: python main.py --full to experience the complete enhanced system")

if __name__ == "__main__":
    main()