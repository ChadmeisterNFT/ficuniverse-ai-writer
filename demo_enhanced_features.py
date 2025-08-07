#!/usr/bin/env python3
"""
Demo script showcasing the enhanced CLI features
This creates a sample output structure to demonstrate the new capabilities
"""

import os
from pathlib import Path
from utils import save_output, sanitize_filename

def create_demo_outputs():
    """Create demo outputs showing the enhanced file organization"""
    
    print("🎭 Creating Demo Outputs for Enhanced Fiction Writing Pipeline")
    print("=" * 70)
    
    # Demo configuration
    demo_config = {
        'universe_name': 'The Crimson Eclipse',
        'book_title': 'Shadows of the Eclipse War',
        'genre': 'Fantasy',
        'concept': 'A world where solar eclipses grant magical powers',
        'word_count_goal': 75000,
        'writing_style': 'poetic',
        'author_persona': 'Neil Gaiman',
        'style_instruction': 'Write in a poetic style mimicking Neil Gaiman\'s voice'
    }
    
    universe_folder = sanitize_filename(demo_config['universe_name'])
    print(f"📁 Creating outputs in: outputs/{universe_folder}/")
    print()
    
    # Stage 1 - Universe Bible outputs
    print("🌍 Stage 1 - Universe Bible Creation")
    
    universe_bible = f"""# {demo_config['universe_name']} - Universe Bible

## World Overview
Name: {demo_config['universe_name']}
Genre: {demo_config['genre']}
Concept: {demo_config['concept']}

## Geography & Setting
The world of Aethros consists of three major continents connected by floating sky bridges that activate only during solar eclipses...

## Magic System - Eclipse Powers
During solar eclipses, individuals can channel celestial energy through specialized crystals called "Umbral Shards"...

## Political Structure
The Eclipse Council governs the realm, with representatives from each of the seven Eclipse Kingdoms...

## Cultural Elements
The Festival of Shadows occurs every eclipse, where people gather to witness the awakening of dormant magical abilities...
"""
    
    save_output(universe_folder, "universe_bible.txt", universe_bible)
    
    # Stage 2 - Story Planning & Writing outputs
    print("📖 Stage 2 - Story Planning & Writing")
    
    plot_outline = f"""# {demo_config['book_title']} - Plot Outline

TARGET WORD COUNT: {demo_config['word_count_goal']:,} words
STYLE: {demo_config['style_instruction']}

## Three-Act Structure

### Act I: The Awakening (Chapters 1-8, ~25,000 words)
**Chapter 1: "The Last Light"** (3,200 words)
- Introduction of protagonist Lyra in the capital city during eclipse preparation
- Establish the world's dependence on eclipse magic
- Inciting incident: Lyra discovers she can see eclipse magic even when others cannot

**Chapter 2: "Shadows Whisper"** (3,100 words)
- Lyra's first attempts to understand her unique ability
- Meet supporting characters: Kael (mentor) and Zara (rival)
- Rising tension as eclipse approaches

### Act II: The Conflict (Chapters 9-18, ~35,000 words)
**Chapter 9: "The Eclipse War Begins"** (3,500 words)
- Major plot twist: Eclipse magic is being weaponized
- Character development: Lyra must choose between safety and heroism

### Act III: The Resolution (Chapters 19-25, ~15,000 words)
**Chapter 25: "Dawn After Eclipse"** (2,800 words)
- Final confrontation and resolution
- Character arcs complete, world changed

TOTAL ESTIMATED WORD COUNT: {demo_config['word_count_goal']:,} words
"""
    
    save_output(universe_folder, "plot_outline.txt", plot_outline)
    
    chapter_1 = f"""# Chapter 1: The Last Light
*{demo_config['book_title']}*
*Written in {demo_config['style_instruction']}*

The sun hung like a dying ember in the pewter sky, its light filtering through the crystal spires of Umbros City with the weight of ancient prophecy. Lyra pressed her palm against the cool glass of her tower window, watching the eclipse preparations unfold in the plaza below like a carefully choreographed dance between shadow and light.

Today was different. Today, the very air seemed to whisper secrets.

"Another eclipse comes," she murmured, her breath fogging the glass. In the courtyard below, Eclipse Wardens arranged their ceremonial umbral shards in precise geometric patterns, each crystal humming with dormant power that only she seemed able to perceive...

[This continues for approximately 3,200 words in Neil Gaiman's poetic style]
"""
    
    save_output(universe_folder, "chapter_1_draft.txt", chapter_1)
    
    full_manuscript = f"""# {demo_config['book_title']}
## Complete Manuscript Draft
## Word Count Goal: {demo_config['word_count_goal']:,} words
## Style: {demo_config['style_instruction']}

{chapter_1}

# Chapter 2: Shadows Whisper
[Additional chapters would continue here...]

# Chapter 25: Dawn After Eclipse
[Final chapter completing the {demo_config['word_count_goal']:,} word target...]
"""
    
    save_output(universe_folder, "full_manuscript.txt", full_manuscript)
    
    # Stage 3 - Publishing Preparation outputs
    print("📬 Stage 3 - Publishing Preparation")
    
    query_letter = f"""# Query Letter
## {demo_config['book_title']}

Dear [Agent Name],

I am seeking representation for {demo_config['book_title']}, a {demo_config['word_count_goal']:,}-word {demo_config['genre'].lower()} novel set in {demo_config['universe_name']}.

In a world where solar eclipses grant magical powers through ancient crystal shards, seventeen-year-old Lyra discovers she possesses the rare ability to see eclipse magic even when others cannot. When a mysterious faction begins weaponizing eclipse power to start a war, Lyra must choose between the safety of anonymity and the dangerous path of heroism.

{demo_config['book_title']} combines the atmospheric storytelling of Neil Gaiman with the rich world-building of Brandon Sanderson, exploring themes of power, responsibility, and the shadows we cast in the light.

[Bio and publication history would follow]

Thank you for your time and consideration.

Sincerely,
[Author Name]
"""
    
    save_output(universe_folder, "query_letter.txt", query_letter)
    
    synopsis = f"""# Synopsis
## {demo_config['book_title']}

**Genre:** {demo_config['genre']}
**Word Count:** {demo_config['word_count_goal']:,} words
**Style:** {demo_config['style_instruction']}

In {demo_config['universe_name']}, solar eclipses are more than astronomical events—they are moments when magic awakens...

[Full synopsis revealing the complete plot including ending]
"""
    
    save_output(universe_folder, "synopsis.txt", synopsis)
    
    submission_targets = f"""# Submission Targets
## {demo_config['book_title']} - {demo_config['genre']} Novel

### Literary Agents
1. **Jane Chen** - ABC Literary Agency
   - Specializes in fantasy with unique magic systems
   - Represents authors similar to our style
   - Contact: jane@abclit.com

2. **Robert Martinez** - XYZ Literary
   - Known for debut fantasy authors
   - Appreciates atmospheric writing
   - Contact: robert@xyzlit.com

### Publishers
1. **Tor Books** - Major fantasy publisher
2. **DAW Books** - Speculative fiction focus
3. **Orbit Books** - Epic fantasy specialists

### Submission Timeline
- Week 1-2: Query top 5 agents
- Week 3-4: Follow up and query next tier
- Month 2: Consider small press options if needed
"""
    
    save_output(universe_folder, "submission_targets.txt", submission_targets)
    
    print(f"\n✅ Demo outputs created successfully!")
    print(f"📁 Check outputs/{universe_folder}/ to see the organized file structure")
    print("\n📋 Files created:")
    print("  📖 universe_bible.txt - Complete world-building")
    print("  📝 plot_outline.txt - Chapter breakdown with word counts")
    print("  📄 chapter_1_draft.txt - Opening chapter sample")
    print("  📚 full_manuscript.txt - Complete manuscript structure")
    print("  ✉️ query_letter.txt - Professional query letter")
    print("  📋 synopsis.txt - Complete story synopsis")
    print("  🎯 submission_targets.txt - Agent and publisher list")
    
    print(f"\n🎨 Writing Style: {demo_config['style_instruction']}")
    print(f"🧮 Word Count Goal: {demo_config['word_count_goal']:,} words")
    print(f"🌌 Universe: {demo_config['universe_name']}")
    print(f"📚 Book: {demo_config['book_title']}")
    
    return True

if __name__ == "__main__":
    create_demo_outputs()