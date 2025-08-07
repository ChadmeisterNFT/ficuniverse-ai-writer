#!/usr/bin/env python3
"""
🗣️ FicUniverse Natural Language Interpreter
Converts user prompts into structured project parameters using LangChain and OpenAI
"""

import os
import re
import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from rich.console import Console
from rich.panel import Panel

try:
    from langchain.llms import OpenAI
    from langchain.prompts import PromptTemplate
    from langchain.chains import LLMChain
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False

console = Console()

@dataclass
class ProjectParameters:
    """Structured project parameters extracted from natural language"""
    universe_name: str
    book_title: str
    genre: str
    concept: str
    themes: List[str]
    tone: str
    setting: str
    characters: List[str]
    word_count_goal: int
    style_instruction: str
    confidence_score: float

class NaturalLanguageParser:
    """Parse natural language story concepts into structured parameters"""
    
    def __init__(self):
        self.console = Console()
        
        # Genre keywords mapping
        self.genre_keywords = {
            'fantasy': ['magic', 'dragon', 'sword', 'wizard', 'elf', 'dwarf', 'kingdom', 'quest', 'medieval', 'sorcery'],
            'sci-fi': ['space', 'alien', 'robot', 'future', 'galaxy', 'cyberpunk', 'android', 'terraformed', 'AI', 'technology', 'starship'],
            'romance': ['love', 'relationship', 'dating', 'marriage', 'heart', 'passion', 'couple', 'wedding'],
            'mystery': ['detective', 'murder', 'clue', 'investigation', 'crime', 'suspect', 'police', 'solving'],
            'thriller': ['action', 'chase', 'danger', 'spy', 'betrayal', 'conspiracy', 'assassin', 'survival'],
            'horror': ['ghost', 'monster', 'scary', 'nightmare', 'demon', 'haunted', 'terror', 'zombie'],
            'historical': ['war', 'ancient', 'period', 'century', 'historical', 'past', 'medieval', 'renaissance'],
            'contemporary': ['modern', 'today', 'current', 'realistic', 'everyday', 'contemporary'],
            'literary': ['character study', 'philosophical', 'literary', 'introspective', 'psychological'],
            'adventure': ['journey', 'expedition', 'exploration', 'travel', 'adventure', 'discovery']
        }
        
        # Tone keywords mapping
        self.tone_keywords = {
            'dark': ['dark', 'gritty', 'noir', 'serious', 'brooding', 'somber', 'tragic', 'bleak'],
            'hopeful': ['hopeful', 'optimistic', 'uplifting', 'positive', 'inspiring', 'bright', 'cheerful'],
            'surreal': ['surreal', 'dreamlike', 'bizarre', 'strange', 'weird', 'abstract', 'experimental'],
            'mysterious': ['mysterious', 'enigmatic', 'cryptic', 'secretive', 'puzzling', 'suspenseful'],
            'humorous': ['funny', 'comic', 'humorous', 'witty', 'satirical', 'amusing', 'lighthearted'],
            'epic': ['epic', 'grand', 'sweeping', 'vast', 'monumental', 'legendary'],
            'intimate': ['intimate', 'personal', 'close', 'small-scale', 'character-driven'],
            'balanced': ['balanced', 'mixed', 'varied', 'moderate']
        }
        
        # Theme keywords mapping
        self.theme_keywords = {
            'identity': ['identity', 'self-discovery', 'who am i', 'finding yourself', 'personal growth'],
            'love': ['love', 'romance', 'relationship', 'affection', 'romantic', 'heart'],
            'betrayal': ['betrayal', 'backstab', 'treachery', 'deception', 'double-cross', 'betraying'],
            'redemption': ['redemption', 'forgiveness', 'second chance', 'making amends', 'atonement'],
            'power': ['power', 'control', 'dominance', 'authority', 'influence', 'corruption'],
            'freedom': ['freedom', 'liberty', 'independence', 'escape', 'breaking free', 'autonomy'],
            'family': ['family', 'relatives', 'parents', 'siblings', 'heritage', 'legacy', 'bloodline'],
            'friendship': ['friendship', 'loyalty', 'companionship', 'bonds', 'allies', 'trust'],
            'survival': ['survival', 'endurance', 'staying alive', 'perseverance', 'resilience'],
            'justice': ['justice', 'fairness', 'right and wrong', 'morality', 'ethics', 'law'],
            'sacrifice': ['sacrifice', 'giving up', 'loss', 'selflessness', 'martyrdom'],
            'technology': ['technology', 'digital', 'cyber', 'artificial', 'machines', 'computers'],
            'nature': ['nature', 'environment', 'earth', 'natural', 'wilderness', 'ecology'],
            'war': ['war', 'conflict', 'battle', 'fighting', 'military', 'combat', 'violence'],
            'growth': ['growth', 'development', 'change', 'evolution', 'maturation', 'learning'],
            'memory': ['memory', 'remembering', 'past', 'nostalgia', 'forgotten', 'recall'],
            'reality': ['reality', 'truth', 'what is real', 'perception', 'illusion', 'existence']
        }
        
        # Word count estimation keywords
        self.length_keywords = {
            'short': 15000, 'novella': 25000, 'short story': 5000,
            'novel': 80000, 'epic': 120000, 'trilogy': 250000,
            'quick': 30000, 'full': 80000, 'long': 100000,
            'brief': 20000, 'complete': 75000
        }
    
    def parse_natural_language(self, prompt: str) -> ProjectParameters:
        """Parse natural language prompt into structured parameters"""
        
        # Clean and normalize the prompt
        prompt_lower = prompt.lower().strip()
        
        # Extract genre
        genre = self._extract_genre(prompt_lower)
        
        # Extract tone
        tone = self._extract_tone(prompt_lower)
        
        # Extract themes
        themes = self._extract_themes(prompt_lower)
        
        # Extract setting
        setting = self._extract_setting(prompt)
        
        # Extract characters (basic extraction)
        characters = self._extract_characters(prompt)
        
        # Extract word count
        word_count = self._extract_word_count(prompt_lower)
        
        # Generate universe name
        universe_name = self._generate_universe_name(prompt, genre, setting)
        
        # Generate book title
        book_title = self._generate_book_title(prompt, genre, themes)
        
        # Create style instruction
        style_instruction = self._create_style_instruction(tone, genre)
        
        # Calculate confidence score
        confidence = self._calculate_confidence_score(prompt_lower, genre, themes, tone)
        
        return ProjectParameters(
            universe_name=universe_name,
            book_title=book_title,
            genre=genre,
            concept=prompt,
            themes=themes,
            tone=tone,
            setting=setting,
            characters=characters,
            word_count_goal=word_count,
            style_instruction=style_instruction,
            confidence_score=confidence
        )
    
    def _extract_genre(self, prompt: str) -> str:
        """Extract genre from prompt using keyword matching"""
        genre_scores = {}
        
        for genre, keywords in self.genre_keywords.items():
            score = sum(1 for keyword in keywords if keyword in prompt)
            if score > 0:
                genre_scores[genre] = score
        
        if genre_scores:
            # Return genre with highest score
            return max(genre_scores, key=genre_scores.get)
        
        # Default fallback
        return "fantasy"
    
    def _extract_tone(self, prompt: str) -> str:
        """Extract tone from prompt using keyword matching"""
        tone_scores = {}
        
        for tone, keywords in self.tone_keywords.items():
            score = sum(1 for keyword in keywords if keyword in prompt)
            if score > 0:
                tone_scores[tone] = score
        
        if tone_scores:
            return max(tone_scores, key=tone_scores.get)
        
        return "balanced"
    
    def _extract_themes(self, prompt: str) -> List[str]:
        """Extract themes from prompt using keyword matching"""
        found_themes = []
        
        for theme, keywords in self.theme_keywords.items():
            if any(keyword in prompt for keyword in keywords):
                found_themes.append(theme)
        
        # Ensure we have at least 2-3 themes
        if len(found_themes) == 0:
            found_themes = ["growth", "conflict"]
        elif len(found_themes) == 1:
            found_themes.append("identity")
        
        return found_themes[:4]  # Limit to 4 themes max
    
    def _extract_setting(self, prompt: str) -> str:
        """Extract setting information from prompt"""
        # Look for location-specific words
        setting_patterns = [
            r'on (a|an|the) ([^.!?]+)',
            r'in (a|an|the) ([^.!?]+)',
            r'at (a|an|the) ([^.!?]+)',
            r'terraformed (\w+)',
            r'planet (\w+)',
            r'city of (\w+)',
            r'kingdom of (\w+)'
        ]
        
        for pattern in setting_patterns:
            match = re.search(pattern, prompt, re.IGNORECASE)
            if match:
                if len(match.groups()) > 1:
                    return match.group(2).strip()
                else:
                    return match.group(1).strip()
        
        # Fallback: extract any interesting nouns
        words = prompt.split()
        interesting_words = []
        for word in words:
            word_clean = re.sub(r'[^\w]', '', word)
            if len(word_clean) > 4 and word_clean.lower() not in ['about', 'story', 'novel', 'character']:
                interesting_words.append(word_clean)
        
        if interesting_words:
            return " ".join(interesting_words[:3])
        
        return "Unknown World"
    
    def _extract_characters(self, prompt: str) -> List[str]:
        """Extract character information from prompt"""
        # Look for character descriptions
        character_patterns = [
            r'(\w+) who (\w+)',
            r'(\w+) is (a|an) (\w+)',
            r'protagonist (\w+)',
            r'hero (\w+)',
            r'character (\w+)'
        ]
        
        characters = []
        for pattern in character_patterns:
            matches = re.findall(pattern, prompt, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple) and match[0]:
                    characters.append(match[0].title())
                elif isinstance(match, str):
                    characters.append(match.title())
        
        # Remove duplicates and common words
        characters = list(set(characters))
        characters = [c for c in characters if c.lower() not in ['who', 'about', 'story', 'novel']]
        
        return characters[:5]  # Limit to 5 characters
    
    def _extract_word_count(self, prompt: str) -> int:
        """Extract or estimate word count from prompt"""
        # Look for explicit word counts
        word_count_pattern = r'(\d+)[,\s]*(word|words)'
        match = re.search(word_count_pattern, prompt)
        if match:
            return int(match.group(1))
        
        # Look for length keywords
        for length_keyword, count in self.length_keywords.items():
            if length_keyword in prompt:
                return count
        
        # Default word count
        return 50000
    
    def _generate_universe_name(self, prompt: str, genre: str, setting: str) -> str:
        """Generate a universe name based on prompt content"""
        # Extract key nouns and adjectives
        words = re.findall(r'\b[A-Z][a-z]+\b|\b[a-z]{4,}\b', prompt)
        
        # Filter interesting words
        interesting_words = []
        skip_words = {'story', 'novel', 'about', 'character', 'protagonist', 'want', 'slow', 'burn', 'political'}
        
        for word in words:
            if word.lower() not in skip_words and len(word) > 3:
                interesting_words.append(word.title())
        
        # Generate name combinations
        if len(interesting_words) >= 2:
            return f"{interesting_words[0]} {interesting_words[1]}"
        elif len(interesting_words) == 1:
            genre_suffix = {
                'fantasy': 'Realms',
                'sci-fi': 'Galaxy', 
                'mystery': 'Chronicles',
                'romance': 'Hearts',
                'thriller': 'Shadow'
            }
            return f"{interesting_words[0]} {genre_suffix.get(genre, 'Universe')}"
        else:
            # Fallback using setting
            return f"{setting} Chronicles" if setting != "Unknown World" else "New Universe"
    
    def _generate_book_title(self, prompt: str, genre: str, themes: List[str]) -> str:
        """Generate a book title based on prompt analysis"""
        # Extract potential title words
        words = re.findall(r'\b[A-Z][a-z]+\b|\b[a-z]{4,}\b', prompt)
        
        key_words = []
        for word in words[:10]:  # Look at first 10 words
            if len(word) > 3 and word.lower() not in ['story', 'novel', 'about', 'want']:
                key_words.append(word.title())
        
        if len(key_words) >= 2:
            # Combine words creatively
            if themes and 'betrayal' in themes:
                return f"The {key_words[0]} Betrayal"
            elif themes and 'love' in themes:
                return f"{key_words[0]} of {key_words[1]}"
            else:
                return f"The {key_words[0]} {key_words[1]}"
        elif len(key_words) == 1:
            prefixes = {
                'fantasy': 'The Chronicles of',
                'sci-fi': 'Beyond the',
                'mystery': 'The Case of',
                'romance': 'Love in',
                'thriller': 'The Hunt for'
            }
            prefix = prefixes.get(genre, 'The Story of')
            return f"{prefix} {key_words[0]}"
        else:
            # Ultimate fallback
            return "Untitled Story"
    
    def _create_style_instruction(self, tone: str, genre: str) -> str:
        """Create style instruction based on tone and genre"""
        tone_styles = {
            'dark': 'dark, atmospheric',
            'hopeful': 'uplifting, inspiring',
            'surreal': 'dreamlike, experimental',
            'mysterious': 'suspenseful, enigmatic',
            'humorous': 'witty, lighthearted',
            'epic': 'grand, sweeping',
            'intimate': 'personal, character-driven',
            'balanced': 'engaging, immersive'
        }
        
        style = tone_styles.get(tone, 'engaging')
        return f"Write in a {style} style appropriate for {genre} fiction"
    
    def _calculate_confidence_score(self, prompt: str, genre: str, themes: List[str], tone: str) -> float:
        """Calculate confidence score for the parsing"""
        score = 0.0
        total_checks = 4
        
        # Check genre confidence
        genre_keywords = self.genre_keywords.get(genre, [])
        if any(keyword in prompt for keyword in genre_keywords):
            score += 0.25
        
        # Check theme confidence
        if len(themes) >= 2:
            score += 0.25
        
        # Check tone confidence  
        tone_keywords = self.tone_keywords.get(tone, [])
        if any(keyword in prompt for keyword in tone_keywords):
            score += 0.25
        
        # Check overall prompt quality
        if len(prompt.split()) >= 10:
            score += 0.25
        
        return min(score, 1.0)

class NaturalLanguageInterface:
    """Interface for natural language story creation"""
    
    def __init__(self):
        self.parser = NaturalLanguageParser()
        self.console = Console()
    
    def process_user_prompt(self, prompt: str) -> Dict:
        """Process user prompt and return structured configuration"""
        
        self.console.print(Panel("[bold blue]🗣️ Processing Natural Language Input[/bold blue]", expand=False))
        self.console.print(f"[dim]Input: {prompt}[/dim]")
        self.console.print()
        
        # Parse the prompt
        params = self.parser.parse_natural_language(prompt)
        
        # Display parsed results
        self.console.print("[bold green]📋 Extracted Parameters:[/bold green]")
        self.console.print(f"Universe Name: [cyan]{params.universe_name}[/cyan]")
        self.console.print(f"Book Title: [cyan]{params.book_title}[/cyan]")
        self.console.print(f"Genre: [yellow]{params.genre}[/yellow]")
        self.console.print(f"Tone: [yellow]{params.tone}[/yellow]")
        self.console.print(f"Themes: [green]{', '.join(params.themes)}[/green]")
        self.console.print(f"Setting: [magenta]{params.setting}[/magenta]")
        if params.characters:
            self.console.print(f"Characters: [blue]{', '.join(params.characters)}[/blue]")
        self.console.print(f"Word Count: [red]{params.word_count_goal:,}[/red] words")
        self.console.print(f"Confidence: [{'green' if params.confidence_score > 0.7 else 'yellow' if params.confidence_score > 0.4 else 'red'}]{params.confidence_score:.0%}[/{'green' if params.confidence_score > 0.7 else 'yellow' if params.confidence_score > 0.4 else 'red'}]")
        self.console.print()
        
        # Convert to config format
        config = {
            'universe_name': params.universe_name,
            'book_title': params.book_title,
            'genre': params.genre,
            'concept': params.concept,
            'word_count_goal': params.word_count_goal,
            'writing_style': '',
            'author_persona': '',
            'style_instruction': params.style_instruction,
            'book_tone': params.tone,
            'themes': params.themes,
            'enable_dialogue_coach': True,
            'natural_language_input': True,
            'confidence_score': params.confidence_score
        }
        
        return config
    
    def interactive_mode(self) -> Optional[Dict]:
        """Interactive mode for natural language input"""
        
        self.console.print(Panel("[bold cyan]🗣️ FicUniverse Natural Language Interface[/bold cyan]", expand=False))
        self.console.print()
        
        self.console.print("[bold]Enter your story concept in natural language:[/bold]")
        self.console.print("[dim]Examples:[/dim]")
        self.console.print("[dim]• 'I want a slow-burn sci-fi romance about political betrayal on a terraformed moon'[/dim]")
        self.console.print("[dim]• 'Create a dark fantasy about a cursed knight seeking redemption in ancient kingdoms'[/dim]")
        self.console.print("[dim]• 'Write a mystery novel about family secrets in a small coastal town'[/dim]")
        self.console.print()
        
        try:
            prompt = self.console.input("[yellow]Your story concept: [/yellow]").strip()
            
            if not prompt:
                self.console.print("[red]No input provided. Exiting.[/red]")
                return None
            
            # Process the prompt
            config = self.process_user_prompt(prompt)
            
            # Ask for confirmation
            self.console.print()
            confirm = self.console.input("[yellow]Use these parameters? (y/n) [default: y]: [/yellow]").strip().lower()
            
            if confirm in ['', 'y', 'yes']:
                return config
            else:
                self.console.print("[yellow]Configuration cancelled.[/yellow]")
                return None
                
        except KeyboardInterrupt:
            self.console.print("\n[yellow]⚠️ Operation cancelled by user.[/yellow]")
            return None
        except Exception as e:
            self.console.print(f"\n[red]❌ Error processing input: {str(e)}[/red]")
            return None

def demo_natural_language():
    """Demo the natural language processing capabilities"""
    
    console = Console()
    
    console.print("╭─────────────────────────────────────────────────╮")
    console.print("│ 🗣️ Natural Language Interface Demo             │")
    console.print("╰─────────────────────────────────────────────────╯")
    console.print()
    
    # Test prompts
    test_prompts = [
        "I want a slow-burn sci-fi romance about political betrayal on a terraformed moon",
        "Create a dark fantasy epic about cursed knights seeking redemption in ancient kingdoms", 
        "Write a mystery novel about family secrets and detective work in a small coastal town",
        "Humorous adventure story about unlikely heroes saving the world with magic and friendship",
        "Psychological thriller involving memory manipulation and corporate espionage in the near future"
    ]
    
    interface = NaturalLanguageInterface()
    
    for i, prompt in enumerate(test_prompts, 1):
        console.print(f"[bold blue]Test {i}:[/bold blue]")
        config = interface.process_user_prompt(prompt)
        console.print("─" * 60)
        console.print()

if __name__ == "__main__":
    demo_natural_language()