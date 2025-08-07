#!/usr/bin/env python3
"""
🎨 Multimedia Generation System for FicUniverse
Handles visual and audio content generation using ChatGPT and optional third-party APIs
"""

import os
import json
import base64
import requests
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from rich.console import Console
from rich.panel import Panel

console = Console()

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

class MultimediaGenerator:
    """Generate multimedia content for FicUniverse stories"""
    
    def __init__(self, universe_name: str):
        self.universe_name = universe_name
        self.project_dir = Path("projects") / universe_name
        self.visuals_dir = self.project_dir / "chapter_visuals"
        self.audio_dir = self.project_dir / "chapter_audio"
        self.console = Console()
        
        # Ensure directories exist
        self.project_dir.mkdir(parents=True, exist_ok=True)
        self.visuals_dir.mkdir(exist_ok=True)
        self.audio_dir.mkdir(exist_ok=True)
        
        # Initialize API clients
        self.openai_client = None
        self.elevenlabs_api_key = None
        self.stability_api_key = None
        
        self._initialize_apis()
    
    def _initialize_apis(self):
        """Initialize API clients based on available keys"""
        # OpenAI (ChatGPT + DALL-E)
        if OPENAI_AVAILABLE and os.getenv("OPENAI_API_KEY"):
            self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            self.console.print("[green]✅ OpenAI API initialized[/green]")
        
        # ElevenLabs (optional)
        self.elevenlabs_api_key = os.getenv("ELEVENLABS_API_KEY")
        if self.elevenlabs_api_key:
            self.console.print("[green]✅ ElevenLabs API key found[/green]")
        
        # Stability AI (optional)
        self.stability_api_key = os.getenv("STABILITY_API_KEY")
        if self.stability_api_key:
            self.console.print("[green]✅ Stability AI API key found[/green]")
    
    def generate_chapter_art(self, chapter_number: int, scene_description: str, 
                           style: str = "cinematic", engine: str = "auto") -> Dict[str, Any]:
        """Generate chapter artwork based on scene description"""
        try:
            result = {
                "chapter": chapter_number,
                "type": "chapter_art",
                "timestamp": datetime.now().isoformat(),
                "success": False,
                "image_url": None,
                "image_path": None,
                "prompt_used": None,
                "engine_used": None
            }
            
            # Create artistic prompt
            art_prompt = self._create_chapter_art_prompt(scene_description, style)
            result["prompt_used"] = art_prompt
            
            # Try different engines based on availability and preference
            if engine == "auto":
                if self.openai_client:
                    engine = "dalle"
                elif self.stability_api_key:
                    engine = "stability"
                else:
                    engine = "chatgpt_description"
            
            if engine == "dalle" and self.openai_client:
                result = self._generate_with_dalle(result, art_prompt)
            elif engine == "stability" and self.stability_api_key:
                result = self._generate_with_stability(result, art_prompt)
            else:
                # Fallback to ChatGPT text description
                result = self._generate_art_description(result, art_prompt)
            
            # Save manifest
            self._save_visual_manifest(chapter_number, result)
            
            return result
            
        except Exception as e:
            self.console.print(f"[red]❌ Error generating chapter art: {e}[/red]")
            return {"success": False, "error": str(e)}
    
    def generate_character_portrait(self, character_name: str, character_description: str,
                                  style: str = "portrait", engine: str = "auto") -> Dict[str, Any]:
        """Generate character portrait based on character sheet"""
        try:
            result = {
                "character": character_name,
                "type": "character_portrait",
                "timestamp": datetime.now().isoformat(),
                "success": False,
                "image_url": None,
                "image_path": None,
                "prompt_used": None,
                "engine_used": None
            }
            
            # Create character portrait prompt
            portrait_prompt = self._create_character_portrait_prompt(character_description, style)
            result["prompt_used"] = portrait_prompt
            
            # Generate based on available engines
            if engine == "auto":
                if self.openai_client:
                    engine = "dalle"
                elif self.stability_api_key:
                    engine = "stability"
                else:
                    engine = "chatgpt_description"
            
            if engine == "dalle" and self.openai_client:
                result = self._generate_with_dalle(result, portrait_prompt)
            elif engine == "stability" and self.stability_api_key:
                result = self._generate_with_stability(result, portrait_prompt)
            else:
                result = self._generate_character_description(result, portrait_prompt)
            
            # Save to character-specific manifest
            self._save_character_manifest(character_name, result)
            
            return result
            
        except Exception as e:
            self.console.print(f"[red]❌ Error generating character portrait: {e}[/red]")
            return {"success": False, "error": str(e)}
    
    def generate_narration_script(self, chapter_number: int, chapter_text: str,
                                voice_style: str = "neutral") -> Dict[str, Any]:
        """Generate narration script for chapter"""
        try:
            result = {
                "chapter": chapter_number,
                "type": "narration_script",
                "timestamp": datetime.now().isoformat(),
                "success": False,
                "script_text": None,
                "audio_url": None,
                "audio_path": None,
                "voice_style": voice_style
            }
            
            # Generate script with ChatGPT
            if self.openai_client:
                script = self._generate_script_with_chatgpt(chapter_text, voice_style)
                result["script_text"] = script
                result["success"] = True
                result["engine_used"] = "chatgpt"
                
                # Save script to file
                script_file = self.audio_dir / f"chapter_{chapter_number}_script.txt"
                with open(script_file, 'w', encoding='utf-8') as f:
                    f.write(script)
                
                # Try to generate audio if ElevenLabs is available
                if self.elevenlabs_api_key:
                    audio_result = self._generate_audio_with_elevenlabs(script, voice_style)
                    if audio_result.get("success"):
                        result["audio_path"] = audio_result["audio_path"]
                        result["audio_url"] = audio_result.get("audio_url")
            
            # Save audio manifest
            self._save_audio_manifest(chapter_number, result)
            
            return result
            
        except Exception as e:
            self.console.print(f"[red]❌ Error generating narration: {e}[/red]")
            return {"success": False, "error": str(e)}
    
    def _create_chapter_art_prompt(self, scene_description: str, style: str) -> str:
        """Create optimized prompt for chapter artwork"""
        style_modifiers = {
            "cinematic": "cinematic composition, dramatic lighting, film quality",
            "illustration": "detailed illustration, artistic, book cover style",
            "concept_art": "concept art style, detailed environment, atmospheric",
            "watercolor": "watercolor painting style, soft edges, artistic",
            "digital_art": "digital art, vibrant colors, detailed textures"
        }
        
        modifier = style_modifiers.get(style, "artistic, detailed")
        
        return f"""Create a {modifier} artwork depicting: {scene_description}
        
        Style: {style}
        Focus: The key dramatic moment or setting from the scene
        Mood: Match the emotional tone of the scene
        Quality: High detail, professional artwork suitable for publication
        Composition: Visually striking, suitable for chapter illustration"""
    
    def _create_character_portrait_prompt(self, character_description: str, style: str) -> str:
        """Create optimized prompt for character portraits"""
        return f"""Create a detailed character portrait: {character_description}
        
        Style: {style} portrait
        Focus: Face and upper body, capturing personality
        Quality: High detail, professional character art
        Background: Simple or contextually appropriate
        Expression: Matches character personality and role"""
    
    def _generate_with_dalle(self, result: Dict, prompt: str) -> Dict[str, Any]:
        """Generate image using DALL-E"""
        try:
            response = self.openai_client.images.generate(
                model="dall-e-3",
                prompt=prompt[:4000],  # DALL-E prompt limit
                size="1024x1024",
                quality="standard",
                n=1
            )
            
            if response.data and len(response.data) > 0:
                image_url = response.data[0].url
                result["image_url"] = image_url
                result["success"] = True
                result["engine_used"] = "dalle-3"
                
                # Download and save image
                if image_url:
                    image_path = self._download_and_save_image(image_url, result.get("chapter", "character"))
                    result["image_path"] = str(image_path)
                
                self.console.print("[green]✅ DALL-E image generated successfully[/green]")
            
        except Exception as e:
            self.console.print(f"[red]❌ DALL-E generation failed: {e}[/red]")
            result["error"] = str(e)
        
        return result
    
    def _generate_with_stability(self, result: Dict, prompt: str) -> Dict[str, Any]:
        """Generate image using Stability AI"""
        try:
            # Stability AI API call would go here
            # For now, fallback to description
            self.console.print("[yellow]⚠️ Stability AI integration not yet implemented[/yellow]")
            result = self._generate_art_description(result, prompt)
            
        except Exception as e:
            self.console.print(f"[red]❌ Stability AI generation failed: {e}[/red]")
            result["error"] = str(e)
        
        return result
    
    def _generate_art_description(self, result: Dict, prompt: str) -> Dict[str, Any]:
        """Generate detailed art description using ChatGPT"""
        try:
            if not self.openai_client:
                result["error"] = "No image generation API available"
                return result
            
            description_prompt = f"""Based on this art prompt, create a detailed visual description that could guide an artist:

            {prompt}

            Provide a comprehensive description including:
            - Composition and framing
            - Color palette and lighting
            - Specific visual details
            - Mood and atmosphere
            - Artistic style notes

            Write this as if instructing a professional artist."""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": description_prompt}],
                max_tokens=1000
            )
            
            description = response.choices[0].message.content
            
            # Save description as text file
            if result.get("chapter"):
                desc_file = self.visuals_dir / f"chapter_{result['chapter']}_art_description.txt"
            else:
                desc_file = self.visuals_dir / f"{result.get('character', 'character')}_description.txt"
            
            with open(desc_file, 'w', encoding='utf-8') as f:
                f.write(f"Art Prompt: {prompt}\n\n")
                f.write(f"Detailed Description:\n{description}")
            
            result["image_path"] = str(desc_file)
            result["description"] = description
            result["success"] = True
            result["engine_used"] = "chatgpt_description"
            
            self.console.print("[green]✅ Art description generated[/green]")
            
        except Exception as e:
            self.console.print(f"[red]❌ Description generation failed: {e}[/red]")
            result["error"] = str(e)
        
        return result
    
    def _generate_character_description(self, result: Dict, prompt: str) -> Dict[str, Any]:
        """Generate detailed character description using ChatGPT"""
        return self._generate_art_description(result, prompt)
    
    def _generate_script_with_chatgpt(self, chapter_text: str, voice_style: str) -> str:
        """Generate narration script using ChatGPT"""
        script_prompt = f"""Convert this chapter text into a narration script suitable for voice acting:

        Chapter Text:
        {chapter_text[:3000]}

        Instructions:
        - Voice style: {voice_style}
        - Create a natural, flowing narration
        - Include pacing notes in [brackets] where needed
        - Mark emotional emphasis with *asterisks*
        - Keep the narrative engaging for audio
        - Length: Suitable for 3-5 minute reading

        Format as a professional voice actor script."""
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": script_prompt}],
            max_tokens=1500
        )
        
        return response.choices[0].message.content
    
    def _generate_audio_with_elevenlabs(self, script_text: str, voice_style: str) -> Dict[str, Any]:
        """Generate audio using ElevenLabs API"""
        try:
            # ElevenLabs implementation would go here
            # For now, return placeholder
            self.console.print("[yellow]⚠️ ElevenLabs audio generation not yet implemented[/yellow]")
            return {"success": False, "message": "Audio generation not implemented"}
            
        except Exception as e:
            self.console.print(f"[red]❌ ElevenLabs generation failed: {e}[/red]")
            return {"success": False, "error": str(e)}
    
    def _download_and_save_image(self, image_url: str, identifier: Union[str, int]) -> Path:
        """Download and save image from URL"""
        try:
            response = requests.get(image_url)
            response.raise_for_status()
            
            # Determine filename
            if isinstance(identifier, int):
                filename = f"chapter_{identifier}_art.png"
            else:
                filename = f"{identifier}_portrait.png"
            
            image_path = self.visuals_dir / filename
            
            with open(image_path, 'wb') as f:
                f.write(response.content)
            
            self.console.print(f"[green]💾 Image saved: {image_path}[/green]")
            return image_path
            
        except Exception as e:
            self.console.print(f"[red]❌ Image download failed: {e}[/red]")
            raise
    
    def _save_visual_manifest(self, chapter_number: int, result: Dict[str, Any]):
        """Save visual generation manifest"""
        manifest_file = self.visuals_dir / "visuals_manifest.json"
        
        # Load existing manifest
        manifest = {}
        if manifest_file.exists():
            try:
                with open(manifest_file, 'r', encoding='utf-8') as f:
                    manifest = json.load(f)
            except:
                pass
        
        # Add new entry
        chapter_key = f"chapter_{chapter_number}"
        if chapter_key not in manifest:
            manifest[chapter_key] = []
        
        manifest[chapter_key].append(result)
        
        # Save manifest
        with open(manifest_file, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
    
    def _save_character_manifest(self, character_name: str, result: Dict[str, Any]):
        """Save character generation manifest"""
        manifest_file = self.visuals_dir / "character_manifest.json"
        
        # Load existing manifest
        manifest = {}
        if manifest_file.exists():
            try:
                with open(manifest_file, 'r', encoding='utf-8') as f:
                    manifest = json.load(f)
            except:
                pass
        
        # Add new entry
        if character_name not in manifest:
            manifest[character_name] = []
        
        manifest[character_name].append(result)
        
        # Save manifest
        with open(manifest_file, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
    
    def _save_audio_manifest(self, chapter_number: int, result: Dict[str, Any]):
        """Save audio generation manifest"""
        manifest_file = self.audio_dir / "audio_manifest.json"
        
        # Load existing manifest
        manifest = {}
        if manifest_file.exists():
            try:
                with open(manifest_file, 'r', encoding='utf-8') as f:
                    manifest = json.load(f)
            except:
                pass
        
        # Add new entry
        chapter_key = f"chapter_{chapter_number}"
        if chapter_key not in manifest:
            manifest[chapter_key] = []
        
        manifest[chapter_key].append(result)
        
        # Save manifest
        with open(manifest_file, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
    
    def get_multimedia_summary(self) -> Dict[str, Any]:
        """Get summary of all generated multimedia content"""
        summary = {
            "universe": self.universe_name,
            "generated_at": datetime.now().isoformat(),
            "visuals": {"chapters": 0, "characters": 0},
            "audio": {"scripts": 0, "recordings": 0},
            "files": []
        }
        
        try:
            # Check visual manifest
            visual_manifest = self.visuals_dir / "visuals_manifest.json"
            if visual_manifest.exists():
                with open(visual_manifest, 'r') as f:
                    data = json.load(f)
                    summary["visuals"]["chapters"] = len(data)
            
            # Check character manifest
            char_manifest = self.visuals_dir / "character_manifest.json"
            if char_manifest.exists():
                with open(char_manifest, 'r') as f:
                    data = json.load(f)
                    summary["visuals"]["characters"] = len(data)
            
            # Check audio manifest
            audio_manifest = self.audio_dir / "audio_manifest.json"
            if audio_manifest.exists():
                with open(audio_manifest, 'r') as f:
                    data = json.load(f)
                    summary["audio"]["scripts"] = len(data)
            
            # List all files
            for visual_file in self.visuals_dir.glob("*"):
                if visual_file.is_file():
                    summary["files"].append(str(visual_file))
            
            for audio_file in self.audio_dir.glob("*"):
                if audio_file.is_file():
                    summary["files"].append(str(audio_file))
            
        except Exception as e:
            summary["error"] = str(e)
        
        return summary

def demo_multimedia_generation():
    """Demo multimedia generation capabilities"""
    console = Console()
    
    console.print("╭─────────────────────────────────────────────────╮")
    console.print("│ 🎨 Multimedia Generation Demo                  │")
    console.print("╰─────────────────────────────────────────────────╯")
    console.print()
    
    # Create demo multimedia generator
    generator = MultimediaGenerator("Multimedia_Demo")
    
    # Test chapter art generation
    console.print("[bold blue]Generating chapter artwork...[/bold blue]")
    art_result = generator.generate_chapter_art(
        chapter_number=1,
        scene_description="A lone warrior stands on a cliff overlooking a vast, mystical forest shrouded in morning mist. Ancient ruins peek through the canopy below.",
        style="cinematic"
    )
    
    if art_result["success"]:
        console.print(f"[green]✅ Chapter art generated: {art_result.get('image_path', 'Generated successfully')}[/green]")
    else:
        console.print(f"[yellow]⚠️ Art generation: {art_result.get('error', 'Used description fallback')}[/yellow]")
    
    # Test character portrait generation
    console.print("\n[bold blue]Generating character portrait...[/bold blue]")
    portrait_result = generator.generate_character_portrait(
        character_name="Aria",
        character_description="A young elven scholar with silver hair and piercing green eyes. Wears flowing robes adorned with ancient runes. Carries herself with quiet confidence.",
        style="portrait"
    )
    
    if portrait_result["success"]:
        console.print(f"[green]✅ Character portrait generated: {portrait_result.get('image_path', 'Generated successfully')}[/green]")
    else:
        console.print(f"[yellow]⚠️ Portrait generation: {portrait_result.get('error', 'Used description fallback')}[/yellow]")
    
    # Test narration script generation
    console.print("\n[bold blue]Generating narration script...[/bold blue]")
    narration_result = generator.generate_narration_script(
        chapter_number=1,
        chapter_text="The morning sun cast long shadows across the ancient forest. Aria stepped carefully along the cliff's edge, her heart pounding with anticipation. Below, the ruins of a forgotten civilization beckoned to her scholarly curiosity.",
        voice_style="mystical"
    )
    
    if narration_result["success"]:
        console.print(f"[green]✅ Narration script generated[/green]")
    else:
        console.print(f"[yellow]⚠️ Narration generation: {narration_result.get('error', 'Failed')}[/yellow]")
    
    # Show summary
    console.print("\n[bold blue]Multimedia summary:[/bold blue]")
    summary = generator.get_multimedia_summary()
    console.print(f"Visuals: {summary['visuals']['chapters']} chapters, {summary['visuals']['characters']} characters")
    console.print(f"Audio: {summary['audio']['scripts']} scripts")
    console.print(f"Files: {len(summary['files'])} total files")

if __name__ == "__main__":
    demo_multimedia_generation()