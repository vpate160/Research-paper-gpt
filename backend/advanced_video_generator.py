#!/usr/bin/env python3
"""
Advanced Video Generator - Professional Animated Explainer Videos
Transforms structured video scripts into Kurzgesagt/Vox-style animated videos
"""

import os
import sys
import json
import re
import math
import subprocess
import tempfile
import shutil
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
from gtts import gTTS
import librosa
import google.generativeai as genai

@dataclass
class Scene:
    """Represents a single scene in the video"""
    visual_cue: str
    narration_text: str
    start_time: float = 0.0
    end_time: float = 0.0
    duration: float = 0.0

@dataclass
class AnimationFrame:
    """Represents a single animation frame with timing"""
    frame_number: int
    timestamp: float
    scene_index: int
    progress: float  # 0.0 to 1.0 progress within the scene

class KinematicVideoGenerator:
    """Professional animated video generator with kinetic typography and visual storytelling"""
    
    def __init__(self):
        # Video configuration
        self.width = 1920
        self.height = 1080
        self.fps = 30
        self.background_color = (20, 30, 60)  # Dark blue
        self.accent_color = (64, 158, 255)    # Glowing blue
        self.text_color = (255, 255, 255)     # White
        self.temp_dir = tempfile.mkdtemp()
        
        # Typography settings
        self.main_font_size = 72
        self.subtitle_font_size = 48
        self.caption_font_size = 36
        
        # Animation settings
        self.fade_frames = 15  # 0.5 seconds at 30fps
        self.slide_distance = 100  # pixels
        
        # Load fonts
        self._load_fonts()
        
        print(f"🎬 Kinematic Video Generator initialized")
        print(f"📁 Working directory: {self.temp_dir}")
    
    def _load_fonts(self):
        """Load system fonts for typography"""
        try:
            # Try to load modern system fonts
            font_paths = [
                "/System/Library/Fonts/Helvetica.ttc",
                "/System/Library/Fonts/Arial.ttf", 
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/Windows/Fonts/arial.ttf"
            ]
            
            self.main_font = None
            self.subtitle_font = None
            self.caption_font = None
            
            for font_path in font_paths:
                if os.path.exists(font_path):
                    try:
                        self.main_font = ImageFont.truetype(font_path, self.main_font_size)
                        self.subtitle_font = ImageFont.truetype(font_path, self.subtitle_font_size)
                        self.caption_font = ImageFont.truetype(font_path, self.caption_font_size)
                        print(f"✅ Loaded font: {font_path}")
                        break
                    except:
                        continue
            
            # Fallback to default font
            if not self.main_font:
                self.main_font = ImageFont.load_default()
                self.subtitle_font = ImageFont.load_default()
                self.caption_font = ImageFont.load_default()
                print("⚠️ Using default fonts")
                
        except Exception as e:
            print(f"⚠️ Font loading error: {e}")
            self.main_font = ImageFont.load_default()
            self.subtitle_font = ImageFont.load_default()
            self.caption_font = ImageFont.load_default()
    
    def parse_script(self, script_path: str) -> List[Scene]:
        """Parse the structured video script file"""
        print(f"📜 Parsing script: {script_path}")
        
        scenes = []
        current_scene = None
        
        with open(script_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Split by scenes and parse
        scene_blocks = re.split(r'\n(?=Scene \d+:)', content)
        
        for block in scene_blocks:
            if not block.strip():
                continue
                
            # Extract visual cue
            visual_match = re.search(r'Visual:\s*(.+?)(?=\nNarration:|\n\n|$)', block, re.DOTALL)
            # Extract narration
            narration_match = re.search(r'Narration:\s*(.+?)(?=\n\n|$)', block, re.DOTALL)
            
            if visual_match and narration_match:
                visual_cue = visual_match.group(1).strip()
                narration_text = narration_match.group(1).strip()
                
                scene = Scene(
                    visual_cue=visual_cue,
                    narration_text=narration_text
                )
                scenes.append(scene)
        
        print(f"✅ Parsed {len(scenes)} scenes")
        return scenes
    
    def generate_master_audio_and_timestamps(self, scenes: List[Scene]) -> Tuple[str, List[Dict]]:
        """Generate master audio file and precise timestamps for each sentence"""
        print("🎵 Generating master audio and timestamps...")
        
        # Combine all narration text
        full_text = " ".join([scene.narration_text for scene in scenes])
        print(f"📝 Full narration ({len(full_text)} characters)")
        
        # Generate TTS audio with natural pauses
        processed_text = self._enhance_speech_flow(full_text)
        tts = gTTS(text=processed_text, lang='en', slow=False, tld='com')
        
        # Save master audio
        audio_path = os.path.join(self.temp_dir, "master_audio.mp3")
        tts.save(audio_path)
        
        # Generate timestamps by analyzing audio and text
        timestamps = self._generate_precise_timestamps(audio_path, scenes)
        
        print(f"✅ Master audio generated: {audio_path}")
        print(f"✅ Generated {len(timestamps)} timestamp entries")
        
        return audio_path, timestamps
    
    def _enhance_speech_flow(self, text: str) -> str:
        """Add natural pauses to improve speech flow"""
        # Add pauses after sentences
        text = re.sub(r'\.(\s+)', r'... \1', text)
        # Add slight pauses after commas
        text = re.sub(r',(\s+)', r'.. \1', text)
        # Add emphasis pauses for important words
        text = re.sub(r'\b(however|therefore|importantly|significantly|remarkably)\b', 
                     r'... \1 ...', text, flags=re.IGNORECASE)
        return text
    
    def _generate_precise_timestamps(self, audio_path: str, scenes: List[Scene]) -> List[Dict]:
        """Generate precise timestamps for each scene based on audio analysis"""
        try:
            # Load audio for duration analysis
            y, sr = librosa.load(audio_path)
            total_duration = len(y) / sr
            
            # Split text into sentences for timing
            all_sentences = []
            scene_sentence_mapping = []
            
            for scene_idx, scene in enumerate(scenes):
                sentences = self._split_into_sentences(scene.narration_text)
                for sentence in sentences:
                    all_sentences.append(sentence)
                    scene_sentence_mapping.append(scene_idx)
            
            # Calculate timing based on sentence length and complexity
            sentence_weights = []
            for sentence in all_sentences:
                # Weight based on word count and complexity
                word_count = len(sentence.split())
                complexity_factor = 1.0
                
                # Longer sentences need more time
                if word_count > 15:
                    complexity_factor += 0.3
                # Technical terms need more time
                if re.search(r'\b(research|analysis|significant|demonstrated|methodology)\b', 
                           sentence, re.IGNORECASE):
                    complexity_factor += 0.2
                
                sentence_weights.append(word_count * complexity_factor)
            
            total_weight = sum(sentence_weights)
            
            # Generate timestamps
            timestamps = []
            current_time = 0.0
            
            for i, (sentence, scene_idx, weight) in enumerate(zip(all_sentences, scene_sentence_mapping, sentence_weights)):
                duration = (weight / total_weight) * total_duration
                duration = max(1.5, duration)  # Minimum 1.5 seconds per sentence
                
                timestamps.append({
                    'scene_index': scene_idx,
                    'sentence': sentence.strip(),
                    'start_time': current_time,
                    'end_time': current_time + duration,
                    'duration': duration
                })
                
                current_time += duration
            
            # Update scene timings
            scene_timings = {}
            for ts in timestamps:
                scene_idx = ts['scene_index']
                if scene_idx not in scene_timings:
                    scene_timings[scene_idx] = {'start': ts['start_time'], 'end': ts['end_time']}
                else:
                    scene_timings[scene_idx]['end'] = ts['end_time']
            
            for scene_idx, timing in scene_timings.items():
                scenes[scene_idx].start_time = timing['start']
                scenes[scene_idx].end_time = timing['end']
                scenes[scene_idx].duration = timing['end'] - timing['start']
            
            return timestamps
            
        except Exception as e:
            print(f"⚠️ Timestamp generation error: {e}")
            # Fallback: distribute time evenly
            duration_per_scene = 4.0  # 4 seconds per scene
            timestamps = []
            
            for i, scene in enumerate(scenes):
                start_time = i * duration_per_scene
                end_time = start_time + duration_per_scene
                scene.start_time = start_time
                scene.end_time = end_time
                scene.duration = duration_per_scene
                
                timestamps.append({
                    'scene_index': i,
                    'sentence': scene.narration_text,
                    'start_time': start_time,
                    'end_time': end_time,
                    'duration': duration_per_scene
                })
            
            return timestamps
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences for timing"""
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() + '.' for s in sentences if s.strip()]
    
    def animate_scenes_frame_by_frame(self, scenes: List[Scene], timestamps: List[Dict]) -> str:
        """Generate all animation frames for the video"""
        print("🎨 Generating animation frames...")
        
        # Calculate total frames needed
        total_duration = max(scene.end_time for scene in scenes)
        total_frames = int(total_duration * self.fps) + 30  # Add buffer frames
        
        print(f"📊 Total duration: {total_duration:.2f}s")
        print(f"🎞️ Total frames: {total_frames}")
        
        frames_dir = os.path.join(self.temp_dir, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        
        # Generate each frame
        for frame_num in range(total_frames):
            timestamp = frame_num / self.fps
            frame_path = os.path.join(frames_dir, f"frame_{frame_num:06d}.png")
            
            self._create_frame(frame_num, timestamp, scenes, timestamps, frame_path)
            
            # Progress indicator
            if frame_num % 100 == 0:
                progress = (frame_num / total_frames) * 100
                print(f"🎨 Frame generation progress: {progress:.1f}%")
        
        print("✅ All frames generated")
        return frames_dir
    
    def _create_frame(self, frame_num: int, timestamp: float, scenes: List[Scene], 
                     timestamps: List[Dict], output_path: str):
        """Create a single animation frame"""
        # Create base image
        img = Image.new('RGB', (self.width, self.height), self.background_color)
        draw = ImageDraw.Draw(img)
        
        # Add subtle background elements
        self._draw_background_elements(draw)
        
        # Find active scene and timestamp data
        active_scene = None
        active_timestamp = None
        scene_progress = 0.0
        
        for scene in scenes:
            if scene.start_time <= timestamp <= scene.end_time:
                active_scene = scene
                scene_progress = (timestamp - scene.start_time) / scene.duration
                break
        
        # Find active sentence
        for ts in timestamps:
            if ts['start_time'] <= timestamp <= ts['end_time']:
                active_timestamp = ts
                break
        
        if active_scene and active_timestamp:
            # Animate kinetic typography
            self._animate_kinetic_typography(draw, active_timestamp, timestamp, scene_progress)
            
            # Animate visual elements
            self._animate_visual_elements(draw, active_scene, scene_progress)
        
        # Save frame
        img.save(output_path, quality=95)
    
    def _draw_background_elements(self, draw: ImageDraw.Draw):
        """Draw subtle background design elements"""
        # Subtle accent lines
        line_y = 100
        draw.rectangle([0, line_y, self.width, line_y + 4], fill=self.accent_color)
        
        line_y = self.height - 100
        draw.rectangle([0, line_y, self.width, line_y + 4], fill=self.accent_color)
        
        # Corner accents
        corner_size = 60
        margin = 50
        
        # Top-left
        draw.rectangle([margin, margin, margin + corner_size, margin + 4], fill=self.accent_color)
        draw.rectangle([margin, margin, margin + 4, margin + corner_size], fill=self.accent_color)
        
        # Top-right
        draw.rectangle([self.width - margin - corner_size, margin, self.width - margin, margin + 4], fill=self.accent_color)
        draw.rectangle([self.width - margin - 4, margin, self.width - margin, margin + corner_size], fill=self.accent_color)
    
    def _animate_kinetic_typography(self, draw: ImageDraw.Draw, timestamp_data: Dict, 
                                  current_time: float, scene_progress: float):
        """Animate text with kinetic typography effects"""
        sentence = timestamp_data['sentence']
        start_time = timestamp_data['start_time']
        duration = timestamp_data['duration']
        
        # Calculate animation progress for this sentence
        sentence_progress = (current_time - start_time) / duration
        sentence_progress = max(0.0, min(1.0, sentence_progress))
        
        # Split sentence into words for word-by-word animation
        words = sentence.split()
        words_per_second = len(words) / duration
        
        # Calculate how many words should be visible
        visible_word_count = int(sentence_progress * len(words))
        visible_word_count = min(visible_word_count, len(words))
        
        # Text positioning
        text_area_height = 200
        text_y = (self.height - text_area_height) // 2
        
        # Animate each word
        current_x = 100
        line_y = text_y
        max_line_width = self.width - 200
        
        for i, word in enumerate(words[:visible_word_count]):
            # Calculate word appearance timing
            word_start_progress = i / len(words)
            word_progress = min(1.0, (sentence_progress - word_start_progress) * len(words))
            
            if word_progress <= 0:
                continue
            
            # Animation effects
            alpha = int(255 * self._ease_in_out(word_progress))
            
            # Slide up effect
            slide_offset = int(self.slide_distance * (1 - self._ease_in_out(word_progress)))
            word_y = line_y + slide_offset
            
            # Check if word fits on current line
            try:
                bbox = draw.textbbox((0, 0), word + " ", font=self.main_font)
                word_width = bbox[2] - bbox[0]
            except:
                word_width = len(word) * 30  # Fallback
            
            if current_x + word_width > max_line_width and i > 0:
                # Move to next line
                line_y += 90
                current_x = 100
                word_y = line_y + slide_offset
            
            # Create word image with alpha
            word_img = Image.new('RGBA', (int(word_width), 100), (0, 0, 0, 0))
            word_draw = ImageDraw.Draw(word_img)
            
            # Draw word with alpha
            text_color_alpha = (*self.text_color, alpha)
            try:
                word_draw.text((0, 0), word, fill=text_color_alpha, font=self.main_font)
            except:
                word_draw.text((0, 0), word, fill=self.text_color, font=self.main_font)
            
            # Composite word onto main image
            if hasattr(draw, '_image'):  # PIL ImageDraw compatibility
                base_img = draw._image
                if word_img.mode == 'RGBA':
                    base_img.paste(word_img, (int(current_x), int(word_y)), word_img)
                else:
                    base_img.paste(word_img, (int(current_x), int(word_y)))
            else:
                # Fallback: draw directly
                draw.text((current_x, word_y), word, fill=self.text_color, font=self.main_font)
            
            current_x += word_width
    
    def _animate_visual_elements(self, draw: ImageDraw.Draw, scene: Scene, progress: float):
        """Generate and animate visual elements based on scene cues"""
        visual_cue = scene.visual_cue.lower()
        
        # Visual element positioning
        visual_x = self.width - 400
        visual_y = 200
        visual_size = 200
        
        # Animation progress with easing
        anim_progress = self._ease_in_out(progress)
        
        # Scale and alpha based on progress
        scale = 0.3 + (0.7 * anim_progress)
        alpha = int(255 * anim_progress)
        
        # Determine visual type based on keywords
        if any(keyword in visual_cue for keyword in ['cell', 'biology', 'dna', 'molecular']):
            self._draw_biology_visual(draw, visual_x, visual_y, visual_size, scale, alpha)
        elif any(keyword in visual_cue for keyword in ['space', 'astronaut', 'rocket', 'planet']):
            self._draw_space_visual(draw, visual_x, visual_y, visual_size, scale, alpha)
        elif any(keyword in visual_cue for keyword in ['graph', 'chart', 'data', 'statistics']):
            self._draw_data_visual(draw, visual_x, visual_y, visual_size, scale, alpha)
        elif any(keyword in visual_cue for keyword in ['brain', 'neural', 'ai', 'intelligence']):
            self._draw_ai_visual(draw, visual_x, visual_y, visual_size, scale, alpha)
        else:
            self._draw_generic_visual(draw, visual_x, visual_y, visual_size, scale, alpha)
    
    def _draw_biology_visual(self, draw: ImageDraw.Draw, x: int, y: int, size: int, scale: float, alpha: int):
        """Draw biology-related visual elements"""
        center_x, center_y = x + size//2, y + size//2
        scaled_size = int(size * scale)
        
        # DNA helix representation
        color = (*self.accent_color, alpha) if alpha < 255 else self.accent_color
        
        # Draw simplified DNA structure
        for i in range(5):
            offset_y = i * 30
            # Base pairs
            draw.ellipse([center_x - 20, center_y + offset_y - 40, 
                         center_x + 20, center_y + offset_y], fill=color, width=3)
            draw.ellipse([center_x - 15, center_y + offset_y - 35, 
                         center_x + 15, center_y + offset_y - 5], outline=color, width=2)
    
    def _draw_space_visual(self, draw: ImageDraw.Draw, x: int, y: int, size: int, scale: float, alpha: int):
        """Draw space-related visual elements"""
        center_x, center_y = x + size//2, y + size//2
        color = (*self.accent_color, alpha) if alpha < 255 else self.accent_color
        
        # Stylized rocket
        rocket_points = [
            (center_x, center_y - 40),  # Top
            (center_x - 15, center_y + 10),  # Left bottom
            (center_x - 5, center_y + 20),   # Left fin
            (center_x + 5, center_y + 20),   # Right fin
            (center_x + 15, center_y + 10),  # Right bottom
        ]
        draw.polygon(rocket_points, fill=color, outline=color)
        
        # Stars
        for i in range(8):
            star_x = center_x + (i - 4) * 25
            star_y = center_y - 60 + (i % 3) * 20
            draw.ellipse([star_x - 2, star_y - 2, star_x + 2, star_y + 2], fill=color)
    
    def _draw_data_visual(self, draw: ImageDraw.Draw, x: int, y: int, size: int, scale: float, alpha: int):
        """Draw data visualization elements"""
        color = (*self.accent_color, alpha) if alpha < 255 else self.accent_color
        
        # Simple bar chart
        bar_width = 20
        bar_heights = [40, 70, 55, 85, 60]
        
        for i, height in enumerate(bar_heights):
            bar_x = x + 30 + i * (bar_width + 10)
            bar_y = y + size - height
            scaled_height = int(height * scale)
            
            draw.rectangle([bar_x, bar_y, bar_x + bar_width, bar_y + scaled_height], 
                         fill=color, outline=color)
    
    def _draw_ai_visual(self, draw: ImageDraw.Draw, x: int, y: int, size: int, scale: float, alpha: int):
        """Draw AI/brain-related visual elements"""
        center_x, center_y = x + size//2, y + size//2
        color = (*self.accent_color, alpha) if alpha < 255 else self.accent_color
        
        # Neural network nodes
        nodes = [
            (center_x - 40, center_y - 20),
            (center_x, center_y - 40),
            (center_x + 40, center_y - 20),
            (center_x - 20, center_y + 20),
            (center_x + 20, center_y + 20)
        ]
        
        # Draw connections
        for i, node1 in enumerate(nodes):
            for j, node2 in enumerate(nodes[i+1:], i+1):
                draw.line([node1, node2], fill=color, width=2)
        
        # Draw nodes
        for node_x, node_y in nodes:
            scaled_radius = int(8 * scale)
            draw.ellipse([node_x - scaled_radius, node_y - scaled_radius,
                         node_x + scaled_radius, node_y + scaled_radius], 
                        fill=color, outline=color)
    
    def _draw_generic_visual(self, draw: ImageDraw.Draw, x: int, y: int, size: int, scale: float, alpha: int):
        """Draw generic visual elements"""
        center_x, center_y = x + size//2, y + size//2
        color = (*self.accent_color, alpha) if alpha < 255 else self.accent_color
        
        # Simple geometric pattern
        scaled_radius = int(30 * scale)
        draw.ellipse([center_x - scaled_radius, center_y - scaled_radius,
                     center_x + scaled_radius, center_y + scaled_radius], 
                    outline=color, width=4)
        
        # Inner elements
        inner_radius = int(15 * scale)
        draw.ellipse([center_x - inner_radius, center_y - inner_radius,
                     center_x + inner_radius, center_y + inner_radius], 
                    fill=color)
    
    def _ease_in_out(self, t: float) -> float:
        """Smooth easing function for animations"""
        if t < 0.5:
            return 2 * t * t
        return -1 + (4 - 2 * t) * t
    
    def assemble_final_video(self, frames_dir: str, audio_path: str, output_path: str):
        """Assemble final video using FFmpeg"""
        print("🎞️ Assembling final video with FFmpeg...")
        
        # FFmpeg command to create video from image sequence and audio
        cmd = [
            'ffmpeg', '-y',  # Overwrite output file
            '-framerate', str(self.fps),  # Input framerate
            '-i', os.path.join(frames_dir, 'frame_%06d.png'),  # Input image sequence
            '-i', audio_path,  # Input audio file
            '-c:v', 'libx264',  # Video codec
            '-pix_fmt', 'yuv420p',  # Pixel format for compatibility
            '-c:a', 'aac',  # Audio codec
            '-shortest',  # End video when shortest stream ends
            '-preset', 'medium',  # Encoding speed vs compression
            '-crf', '18',  # High quality (lower = higher quality)
            '-movflags', '+faststart',  # Optimize for streaming
            output_path
        ]
        
        print(f"🔧 FFmpeg command: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                print("✅ Video assembly completed successfully!")
                
                # Get video info
                if os.path.exists(output_path):
                    file_size = os.path.getsize(output_path) / (1024 * 1024)  # MB
                    print(f"📊 Final video size: {file_size:.2f} MB")
                    print(f"📁 Output location: {output_path}")
                    
            else:
                print(f"❌ FFmpeg failed with return code: {result.returncode}")
                print(f"STDERR: {result.stderr}")
                raise Exception(f"FFmpeg assembly failed: {result.stderr}")
                
        except subprocess.TimeoutExpired:
            raise Exception("FFmpeg assembly timed out after 5 minutes")
        except Exception as e:
            print(f"❌ Video assembly error: {e}")
            raise e
    
    def cleanup(self):
        """Clean up temporary files"""
        print("🧹 Cleaning up temporary files...")
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
        print("✅ Cleanup completed")
    
    def generate_video(self, script_path: str, output_path: str = None) -> str:
        """Main method to generate complete animated video from script"""
        print("🎬 Starting Professional Video Generation")
        print("=" * 60)
        
        try:
            # Set default output path
            if not output_path:
                script_name = Path(script_path).stem
                output_path = f"{script_name}_explainer.mp4"
            
            # Step 1: Parse the script
            scenes = self.parse_script(script_path)
            
            # Step 2: Generate master audio and timestamps
            audio_path, timestamps = self.generate_master_audio_and_timestamps(scenes)
            
            # Step 3: Animate scenes frame by frame
            frames_dir = self.animate_scenes_frame_by_frame(scenes, timestamps)
            
            # Step 4: Assemble final video
            self.assemble_final_video(frames_dir, audio_path, output_path)
            
            print("=" * 60)
            print("🎉 VIDEO GENERATION COMPLETED SUCCESSFULLY!")
            print(f"📁 Final video: {output_path}")
            
            return output_path
            
        except Exception as e:
            print(f"❌ Video generation failed: {e}")
            import traceback
            traceback.print_exc()
            raise e

def main():
    """Command line interface"""
    if len(sys.argv) != 2:
        print("Usage: python advanced_video_generator.py <script_file.txt>")
        sys.exit(1)
    
    script_path = sys.argv[1]
    
    if not os.path.exists(script_path):
        print(f"❌ Script file not found: {script_path}")
        sys.exit(1)
    
    generator = KinematicVideoGenerator()
    
    try:
        output_path = generator.generate_video(script_path)
        print(f"\n🎊 SUCCESS! Video generated: {output_path}")
        
    except Exception as e:
        print(f"\n💥 FAILED: {e}")
        sys.exit(1)
        
    finally:
        generator.cleanup()

if __name__ == "__main__":
    main()
