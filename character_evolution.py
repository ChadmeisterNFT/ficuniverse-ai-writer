#!/usr/bin/env python3
"""
🧠 Character Evolution & Voice Modeling System for FicUniverse
Tracks character development and maintains voice consistency across chapters
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Set
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()

class CharacterEvolutionTracker:
    """Tracks character development and evolution across chapters"""
    
    def __init__(self, universe_name: str):
        self.universe_name = universe_name
        self.project_dir = Path("projects") / universe_name
        self.character_history_file = self.project_dir / "character_history.json"
        self.character_voices_file = self.project_dir / "character_voices.json"
        self.console = Console()
        
        # Ensure project directory exists
        self.project_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize files if they don't exist
        self._initialize_files()
    
    def _initialize_files(self):
        """Initialize character tracking files if they don't exist"""
        if not self.character_history_file.exists():
            self._save_character_history({})
        
        if not self.character_voices_file.exists():
            self._save_character_voices({})
    
    def _load_character_history(self) -> Dict[str, List[Dict[str, Any]]]:
        """Load character history from file"""
        try:
            with open(self.character_history_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.console.print(f"[red]❌ Error loading character history: {e}[/red]")
            return {}
    
    def _save_character_history(self, history: Dict[str, List[Dict[str, Any]]]):
        """Save character history to file"""
        try:
            with open(self.character_history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
            self.console.print(f"[green]📊 Character history updated: {self.character_history_file}[/green]")
        except Exception as e:
            self.console.print(f"[red]❌ Error saving character history: {e}[/red]")
    
    def _load_character_voices(self) -> Dict[str, Dict[str, str]]:
        """Load character voice profiles from file"""
        try:
            with open(self.character_voices_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.console.print(f"[red]❌ Error loading character voices: {e}[/red]")
            return {}
    
    def _save_character_voices(self, voices: Dict[str, Dict[str, str]]):
        """Save character voice profiles to file"""
        try:
            with open(self.character_voices_file, 'w', encoding='utf-8') as f:
                json.dump(voices, f, indent=2, ensure_ascii=False)
            self.console.print(f"[green]🎭 Character voices updated: {self.character_voices_file}[/green]")
        except Exception as e:
            self.console.print(f"[red]❌ Error saving character voices: {e}[/red]")
    
    def add_character_evolution(self, character_name: str, chapter: int, 
                              trait: str, notes: str, evolution_type: str = "trait") -> bool:
        """Add character evolution entry"""
        try:
            history = self._load_character_history()
            
            if character_name not in history:
                history[character_name] = []
            
            evolution_entry = {
                "chapter": chapter,
                "trait": trait,
                "notes": notes,
                "evolution_type": evolution_type,
                "timestamp": datetime.now().isoformat()
            }
            
            history[character_name].append(evolution_entry)
            self._save_character_history(history)
            
            return True
            
        except Exception as e:
            self.console.print(f"[red]❌ Error adding character evolution: {e}[/red]")
            return False
    
    def add_character_voice_profile(self, character_name: str, voice_profile: Dict[str, str]) -> bool:
        """Add or update character voice profile"""
        try:
            voices = self._load_character_voices()
            
            # Default voice profile structure
            default_profile = {
                "style": "neutral",
                "tone": "balanced",
                "speech_patterns": "normal",
                "vocabulary": "standard",
                "accent_notes": "",
                "personality_voice": "",
                "example_phrases": "",
                "voice_notes": ""
            }
            
            # Merge with provided profile
            if character_name not in voices:
                voices[character_name] = default_profile.copy()
            
            voices[character_name].update(voice_profile)
            voices[character_name]["last_updated"] = datetime.now().isoformat()
            
            self._save_character_voices(voices)
            return True
            
        except Exception as e:
            self.console.print(f"[red]❌ Error updating character voice: {e}[/red]")
            return False
    
    def get_character_evolution(self, character_name: str) -> List[Dict[str, Any]]:
        """Get evolution history for a specific character"""
        history = self._load_character_history()
        return history.get(character_name, [])
    
    def get_character_voice_profile(self, character_name: str) -> Dict[str, str]:
        """Get voice profile for a specific character"""
        voices = self._load_character_voices()
        return voices.get(character_name, {})
    
    def get_all_characters(self) -> Set[str]:
        """Get set of all tracked characters"""
        history = self._load_character_history()
        voices = self._load_character_voices()
        return set(history.keys()) | set(voices.keys())
    
    def analyze_character_development(self, character_name: str) -> Dict[str, Any]:
        """Analyze character development patterns"""
        evolution = self.get_character_evolution(character_name)
        
        if not evolution:
            return {"error": "No evolution data found"}
        
        # Sort by chapter
        evolution_sorted = sorted(evolution, key=lambda x: x["chapter"])
        
        analysis = {
            "character_name": character_name,
            "first_appearance": evolution_sorted[0]["chapter"],
            "last_update": evolution_sorted[-1]["chapter"],
            "total_entries": len(evolution),
            "evolution_types": {},
            "chapter_range": evolution_sorted[-1]["chapter"] - evolution_sorted[0]["chapter"] + 1,
            "traits_mentioned": [],
            "major_changes": []
        }
        
        # Analyze evolution types and traits
        for entry in evolution:
            evo_type = entry.get("evolution_type", "trait")
            if evo_type not in analysis["evolution_types"]:
                analysis["evolution_types"][evo_type] = 0
            analysis["evolution_types"][evo_type] += 1
            
            trait = entry.get("trait", "")
            if trait and trait not in analysis["traits_mentioned"]:
                analysis["traits_mentioned"].append(trait)
            
            # Identify major changes (role shifts, significant developments)
            notes = entry.get("notes", "").lower()
            if any(keyword in notes for keyword in ["becomes", "transforms", "gains", "loses", "shifts"]):
                analysis["major_changes"].append({
                    "chapter": entry["chapter"],
                    "change": entry["notes"]
                })
        
        return analysis
    
    def detect_voice_inconsistencies(self, character_name: str, dialogue_text: str) -> List[str]:
        """Detect potential voice inconsistencies in dialogue"""
        voice_profile = self.get_character_voice_profile(character_name)
        
        if not voice_profile:
            return ["No voice profile found for character"]
        
        inconsistencies = []
        dialogue_lower = dialogue_text.lower()
        
        # Check style consistency
        expected_style = voice_profile.get("style", "").lower()
        if "formal" in expected_style and any(word in dialogue_lower for word in ["ain't", "gonna", "wanna"]):
            inconsistencies.append("Informal language detected in formal character speech")
        
        if "casual" in expected_style and any(phrase in dialogue_lower for phrase in ["indeed", "furthermore", "nevertheless"]):
            inconsistencies.append("Formal language detected in casual character speech")
        
        # Check tone consistency
        expected_tone = voice_profile.get("tone", "").lower()
        if "sarcastic" in expected_tone and "?" not in dialogue_text and "!" not in dialogue_text:
            inconsistencies.append("Lacks sarcastic markers for sarcastic character")
        
        # Check speech patterns
        patterns = voice_profile.get("speech_patterns", "").lower()
        if "short sentences" in patterns and len(dialogue_text.split('.')) < 2 and len(dialogue_text) > 50:
            inconsistencies.append("Long speech detected for character with short sentence pattern")
        
        return inconsistencies
    
    def generate_character_report(self, character_name: str) -> str:
        """Generate comprehensive character development report"""
        evolution = self.get_character_evolution(character_name)
        voice_profile = self.get_character_voice_profile(character_name)
        analysis = self.analyze_character_development(character_name)
        
        report_lines = [
            f"🧠 CHARACTER DEVELOPMENT REPORT: {character_name.upper()}",
            "=" * 60,
            ""
        ]
        
        # Voice Profile Section
        if voice_profile:
            report_lines.extend([
                "🎭 VOICE PROFILE:",
                f"Style: {voice_profile.get('style', 'Not defined')}",
                f"Tone: {voice_profile.get('tone', 'Not defined')}",
                f"Speech Patterns: {voice_profile.get('speech_patterns', 'Not defined')}",
                f"Personality Voice: {voice_profile.get('personality_voice', 'Not defined')}",
                ""
            ])
        
        # Development Analysis
        if "error" not in analysis:
            report_lines.extend([
                "📊 DEVELOPMENT ANALYSIS:",
                f"First Appearance: Chapter {analysis['first_appearance']}",
                f"Latest Update: Chapter {analysis['last_update']}",
                f"Total Evolution Entries: {analysis['total_entries']}",
                f"Traits Mentioned: {', '.join(analysis['traits_mentioned'])}",
                ""
            ])
            
            if analysis["major_changes"]:
                report_lines.extend([
                    "🔄 MAJOR CHANGES:",
                    *[f"Chapter {change['chapter']}: {change['change']}" for change in analysis["major_changes"]],
                    ""
                ])
        
        # Evolution Timeline
        if evolution:
            report_lines.extend([
                "📅 EVOLUTION TIMELINE:",
                *[f"Chapter {entry['chapter']}: {entry['trait']} - {entry['notes']}" for entry in sorted(evolution, key=lambda x: x['chapter'])],
                ""
            ])
        
        return "\n".join(report_lines)
    
    def export_character_data(self) -> Dict[str, Any]:
        """Export all character data for API/dashboard use"""
        return {
            "character_history": self._load_character_history(),
            "character_voices": self._load_character_voices(),
            "universe_name": self.universe_name,
            "export_timestamp": datetime.now().isoformat(),
            "total_characters": len(self.get_all_characters())
        }
    
    def display_character_summary(self):
        """Display character summary table"""
        characters = self.get_all_characters()
        
        if not characters:
            self.console.print(Panel("[yellow]No characters tracked yet[/yellow]", 
                                   title="🧠 Character Tracker"))
            return
        
        table = Table(title=f"🧠 Character Tracker - {self.universe_name}")
        table.add_column("Character", style="cyan")
        table.add_column("Evolution Entries", style="blue")
        table.add_column("Voice Profile", style="green")
        table.add_column("Latest Chapter", style="magenta")
        
        for character in sorted(characters):
            evolution = self.get_character_evolution(character)
            voice_profile = self.get_character_voice_profile(character)
            
            latest_chapter = max([entry["chapter"] for entry in evolution]) if evolution else "N/A"
            has_voice = "✅" if voice_profile else "❌"
            
            table.add_row(
                character,
                str(len(evolution)),
                has_voice,
                str(latest_chapter)
            )
        
        self.console.print(table)

def process_chapter_for_character_evolution(universe_name: str, chapter_text: str, chapter_number: int) -> bool:
    """Process a chapter to extract character evolution automatically"""
    tracker = CharacterEvolutionTracker(universe_name)
    
    # Simple character mention detection (this could be enhanced with NLP)
    evolution_keywords = [
        "becomes", "transforms", "grows", "changes", "develops", "evolves",
        "gains", "loses", "learns", "realizes", "discovers", "shifts"
    ]
    
    # Look for character evolution patterns in text
    lines = chapter_text.split('.')
    characters_found = set()
    
    for line in lines:
        line_lower = line.lower()
        
        # Check for evolution keywords
        if any(keyword in line_lower for keyword in evolution_keywords):
            # Try to extract character names (simple approach - look for capitalized words)
            words = line.split()
            for word in words:
                if word.isalpha() and word[0].isupper() and len(word) > 2:
                    # Likely a character name
                    if any(keyword in line_lower for keyword in evolution_keywords):
                        # Extract trait/change information
                        trait = "development"
                        for keyword in evolution_keywords:
                            if keyword in line_lower:
                                trait = keyword
                                break
                        
                        tracker.add_character_evolution(
                            character_name=word,
                            chapter=chapter_number,
                            trait=trait,
                            notes=line.strip(),
                            evolution_type="auto_detected"
                        )
                        
                        characters_found.add(word)
    
    if characters_found:
        console.print(f"[green]🧠 Character evolution detected for: {', '.join(characters_found)}[/green]")
        return True
    
    return False

def demo_character_evolution():
    """Demo character evolution tracking"""
    console = Console()
    
    console.print("╭─────────────────────────────────────────────────╮")
    console.print("│ 🧠 Character Evolution Demo                    │")
    console.print("╰─────────────────────────────────────────────────╯")
    console.print()
    
    # Create demo tracker
    tracker = CharacterEvolutionTracker("Demo_Universe")
    
    # Add character voice profiles
    console.print("[bold blue]Adding character voice profiles...[/bold blue]")
    
    tracker.add_character_voice_profile("Aria", {
        "style": "thoughtful, poetic",
        "tone": "introspective",
        "speech_patterns": "uses metaphors frequently",
        "personality_voice": "philosophical, questioning",
        "example_phrases": "It's like..., I wonder if..., Perhaps..."
    })
    
    tracker.add_character_voice_profile("Rex", {
        "style": "terse, direct",
        "tone": "sarcastic",
        "speech_patterns": "clipped sentences, rhetorical questions",
        "personality_voice": "cynical, witty",
        "example_phrases": "Really? Sure. Whatever."
    })
    
    # Add character evolution entries
    console.print("\n[bold blue]Adding character evolution entries...[/bold blue]")
    
    tracker.add_character_evolution("Aria", 1, "curious", "Shows interest in ancient artifacts")
    tracker.add_character_evolution("Aria", 3, "determined", "Decides to pursue the mystery despite warnings")
    tracker.add_character_evolution("Aria", 5, "conflicted", "Struggles with moral implications of her discoveries")
    
    tracker.add_character_evolution("Rex", 2, "skeptical", "Questions Aria's theories about the artifacts")
    tracker.add_character_evolution("Rex", 4, "protective", "Becomes concerned for Aria's safety")
    
    # Display character summary
    console.print("\n[bold blue]Character summary:[/bold blue]")
    tracker.display_character_summary()
    
    # Generate character reports
    console.print("\n[bold blue]Character development report for Aria:[/bold blue]")
    aria_report = tracker.generate_character_report("Aria")
    console.print(aria_report)
    
    # Test voice consistency
    console.print("\n[bold blue]Testing voice consistency...[/bold blue]")
    test_dialogue = "Yeah, whatever. Ain't gonna work anyway."
    inconsistencies = tracker.detect_voice_inconsistencies("Aria", test_dialogue)
    
    if inconsistencies:
        console.print("[red]Voice inconsistencies detected:[/red]")
        for issue in inconsistencies:
            console.print(f"  • {issue}")
    else:
        console.print("[green]No voice inconsistencies detected[/green]")

if __name__ == "__main__":
    demo_character_evolution()