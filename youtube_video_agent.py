#!/usr/bin/env python3
"""
YouTube Video Generation Agent for Kids
Fully automated agent using Claude AI, ElevenLabs, and MoviePy
Ready to use - just add your API keys!
"""

import os
import json
import subprocess
import sys
from typing import Dict, List, Optional
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ============================================================================
# 1. POEM GENERATOR (Claude)
# ============================================================================

class PoemGenerator:
    """Generates professional poems using Claude AI"""
    
    def __init__(self):
        try:
            from anthropic import Anthropic
            self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
            self.model = "claude-3-5-sonnet-20241022"
        except ImportError:
            print("❌ Error: Install anthropic with: pip install anthropic")
            sys.exit(1)
    
    def generate_poem(self, theme: str = "kindness for children", length: str = "medium") -> str:
        """Generate a professional poem about the given theme"""
        
        prompt = f"""
        Write a professional, engaging poem for children about: {theme}
        
        Requirements:
        - Length: {length} (short=4-8 lines, medium=10-16 lines, long=20+ lines)
        - Tone: Inspirational, fun, and educational
        - Rhyme scheme: Consistent (AABB preferred)
        - Vocabulary: Age-appropriate (4-10 years old)
        - Include positive messages and values
        
        Write ONLY the poem, no additional text.
        """
        
        message = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        
        return message.content[0].text.strip()
    
    def generate_script(self, poem: str) -> Dict:
        """Convert poem into video scenes"""
        
        prompt = f"""
        Convert this poem into a video script with 4-6 distinct scenes.
        
        Poem:
        {poem}
        
        Return ONLY a JSON object (no markdown, no extra text) with this structure:
        {{
            "scenes": [
                {{"scene_number": 1, "narration": "Line 1-2 from poem", "visual_description": "What to show visually", "duration": 5}}
            ]
        }}
        
        Each scene should:
        - Have 1-2 lines from the poem
        - Have a clear visual description
        - Have duration in seconds (3-7 seconds typical)
        """
        
        message = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )
        
        response_text = message.content[0].text.strip()
        
        try:
            start = response_text.find('{')
            end = response_text.rfind('}') + 1
            return json.loads(response_text[start:end])
        except:
            return {
                "scenes": [
                    {"scene_number": 1, "narration": poem, "visual_description": "Children in a sunny classroom learning kindness", "duration": 10}
                ]
            }


# ============================================================================
# 2. TEXT-TO-SPEECH (ElevenLabs)
# ============================================================================

class TextToSpeech:
    """Converts text to professional narration using ElevenLabs"""
    
    def __init__(self):
        try:
            from elevenlabs.client import ElevenLabs
            self.client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))
        except ImportError:
            print("❌ Error: Install elevenlabs with: pip install elevenlabs")
            sys.exit(1)
    
    def text_to_speech(self, text: str, output_path: str = "audio/narration.mp3", voice_id: str = "21m00Tcm4TlvDq8ikWAM") -> str:
        """Convert text to speech"""
        
        print(f"  🎤 Converting text to speech...")
        
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        
        audio = self.client.generate(
            text=text,
            voice=voice_id,
            model="eleven_monolingual_v1"
        )
        
        with open(output_path, "wb") as f:
            for chunk in audio:
                f.write(chunk)
        
        print(f"  ✅ Narration saved: {output_path}")
        return output_path


# ============================================================================
# 3. VIDEO CREATOR (MoviePy)
# ============================================================================

class VideoCreator:
    """Creates video from scenes, narration, and music"""
    
    def __init__(self, width: int = 1280, height: int = 720, fps: int = 24):
        try:
            from moviepy.editor import ImageClip, concatenate_videoclips, AudioFileClip, CompositeAudioClip
            self.ImageClip = ImageClip
            self.concatenate_videoclips = concatenate_videoclips
            self.AudioFileClip = AudioFileClip
            self.CompositeAudioClip = CompositeAudioClip
        except ImportError:
            print("❌ Error: Install moviepy with: pip install moviepy")
            sys.exit(1)
        
        self.width = width
        self.height = height
        self.fps = fps
    
    def create_scene_image(self, description: str, scene_number: int) -> str:
        """Create a simple scene image"""
        
        try:
            from PIL import Image, ImageDraw, ImageFont
        except ImportError:
            print("❌ Error: Install pillow with: pip install pillow")
            sys.exit(1)
        
        output_path = f"scenes/scene_{scene_number}.png"
        os.makedirs("scenes", exist_ok=True)
        
        # Create gradient background
        img = Image.new('RGB', (self.width, self.height), color=(100, 150, 200))
        draw = ImageDraw.Draw(img)
        
        # Try to use a better font, fallback to default
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
        except:
            try:
                font = ImageFont.truetype("C:\Windows\Fonts\arial.ttf", 60)
            except:
                font = ImageFont.load_default()
        
        # Add text
        lines = description.split('\n')
        y_pos = (self.height - len(lines) * 80) // 2
        
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            x_pos = (self.width - text_width) // 2
            draw.text((x_pos, y_pos), line, fill=(255, 255, 255), font=font)
            y_pos += 80
        
        img.save(output_path)
        return output_path
    
    def create_video_from_scenes(self, scenes: List[Dict], narration_path: str, music_path: Optional[str] = None, output_path: str = "output/final_video.mp4") -> str:
        """Create final video from scenes and narration"""
        
        print(f"  🎥 Creating video from {len(scenes)} scenes...")
        
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        
        video_clips = []
        
        for scene in scenes:
            scene_img_path = self.create_scene_image(scene["visual_description"], scene["scene_number"])
            duration = scene.get("duration", 5)
            clip = self.ImageClip(scene_img_path).set_duration(duration)
            video_clips.append(clip)
        
        # Concatenate clips
        final_video = self.concatenate_videoclips(video_clips)
        
        # Add narration
        if narration_path and os.path.exists(narration_path):
            narration = self.AudioFileClip(narration_path)
            final_video = final_video.set_audio(narration)
        
        # Write video
        print(f"  ⏳ Encoding video (this may take a few minutes)...")
        final_video.write_videofile(
            output_path,
            fps=self.fps,
            codec='libx264',
            audio_codec='aac',
            verbose=False,
            logger=None
        )
        
        print(f"  ✅ Video created: {output_path}")
        return output_path


# ============================================================================
# 4. MUSIC HANDLER
# ============================================================================

class MusicHandler:
    """Downloads or generates background music"""
    
    @staticmethod
    def get_royalty_free_music(theme: str = "uplifting") -> Optional[str]:
        """
        Get royalty-free music.
        Currently returns None (you can integrate with Pixabay Music API)
        """
        print(f"  🎵 Background music: Optional (integrate with Pixabay Music API)")
        return None


# ============================================================================
# 5. MAIN AGENT
# ============================================================================

class YouTubeVideoAgent:
    """Main agent that orchestrates the entire video creation process"""
    
    def __init__(self):
        self.poem_generator = PoemGenerator()
        self.tts = TextToSpeech()
        self.video_creator = VideoCreator()
        self.music_handler = MusicHandler()
    
    def generate_complete_video(self, theme: str = "Kindness for Children", length: str = "medium") -> str:
        """Generate complete video from start to finish"""
        
        print("\n" + "="*60)
        print("🎬 YouTube VIDEO GENERATION AGENT")
        print("="*60)
        
        # Step 1: Generate poem
        print("\n📝 STEP 1: Generating poem...")
        print(f"   Theme: {theme}")
        poem = self.poem_generator.generate_poem(theme, length)
        print(f"   ✅ Poem generated!\n")
        print("   " + "-"*50)
        for line in poem.split('\n'):
            print(f"   {line}")
        print("   " + "-"*50)
        
        # Step 2: Convert to script
        print("\n📋 STEP 2: Creating video script...")
        script = self.poem_generator.generate_script(poem)
        num_scenes = len(script.get("scenes", []))
        print(f"   ✅ Script created with {num_scenes} scenes!")
        
        # Step 3: Generate narration
        print("\n🎤 STEP 3: Generating narration (Text-to-Speech)...")
        narration_path = self.tts.text_to_speech(poem)
        
        # Step 4: Create video
        print("\n🎥 STEP 4: Creating video...")
        video_path = self.video_creator.create_video_from_scenes(
            script["scenes"],
            narration_path,
            None,
            "output/final_video.mp4"
        )
        
        print("\n" + "="*60)
        print("🎉 VIDEO GENERATION COMPLETE!")
        print("="*60)
        print(f"\n✨ Your video is ready at: {video_path}")
        print("\n📤 Next steps:")
        print("   1. Review the video")
        print("   2. Upload to YouTube")
        print("   3. Share with the world!")
        print("\n" + "="*60 + "\n")
        
        return video_path


# ============================================================================
# 6. MAIN ENTRY POINT
# ============================================================================

def main():
    """Main function to run the agent""" 
    
    # Check for API keys
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("❌ ERROR: ANTHROPIC_API_KEY not found in .env file")
        print("   Get it from: https://console.anthropic.com")
        sys.exit(1)
    
    if not os.getenv("ELEVENLABS_API_KEY"):
        print("❌ ERROR: ELEVENLABS_API_KEY not found in .env file")
        print("   Get it from: https://elevenlabs.io")
        sys.exit(1)
    
    # Create agent and generate video
    agent = YouTubeVideoAgent()
    
    # Example usage - customize these!
    video_path = agent.generate_complete_video(
        theme="The Power of Kindness and Friendship",
        length="medium"
    )
    
    return video_path


if __name__ == "__main__":
    main()